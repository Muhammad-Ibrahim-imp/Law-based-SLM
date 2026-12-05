"""Account, session and chat storage for the single-host deployment."""

import sqlite3
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from pathlib import Path
from time import monotonic, time
from uuid import uuid4


BUSY_TIMEOUT = 5.0
MAX_CHATS = 500
MAX_MESSAGES = 1000
DEFAULT_CHAT_TITLE = "New chat"
_LOCAL_SUB_PREFIX = "local:"

_MIGRATIONS = (
    (
        """CREATE TABLE users (
            id TEXT PRIMARY KEY,
            google_sub TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL,
            name TEXT NOT NULL
        )""",
        """CREATE TABLE sessions (
            token_hash TEXT PRIMARY KEY,
            user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            expires_at INTEGER NOT NULL
        )""",
        "CREATE INDEX sessions_by_user ON sessions(user_id)",
        "CREATE INDEX sessions_by_expiry ON sessions(expires_at)",
        """CREATE TABLE pending_logins (
            state_hash TEXT PRIMARY KEY,
            browser_hash TEXT NOT NULL,
            nonce TEXT NOT NULL,
            verifier TEXT NOT NULL,
            expires_at INTEGER NOT NULL
        )""",
        "CREATE INDEX logins_by_expiry ON pending_logins(expires_at)",
        """CREATE TABLE conversations (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            revision INTEGER NOT NULL DEFAULT 0
        )""",
        "CREATE INDEX conversations_by_user ON conversations(user_id, updated_at DESC, id DESC)",
        """CREATE TABLE messages (
            conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
            position INTEGER NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
            text TEXT NOT NULL,
            PRIMARY KEY (conversation_id, position)
        )""",
    ),
    (
        """CREATE TABLE local_credentials (
            username TEXT PRIMARY KEY CHECK (username = lower(username)),
            user_id TEXT NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
            password_hash TEXT NOT NULL CHECK (substr(password_hash, 1, 10) = '$argon2id$')
        )""",
    ),
    (
        "ALTER TABLE conversations ADD COLUMN state TEXT",
        "ALTER TABLE conversations ADD COLUMN secondary_state TEXT",
    ),
)


class StorageLimit(RuntimeError):
    """An account or conversation has reached its storage limit."""


def _timestamp():
    return datetime.now(UTC).isoformat(timespec="microseconds")


class Store:
    def __init__(self, path: Path):
        self.path = Path(path)

    @contextmanager
    def _connect(self):
        with closing(sqlite3.connect(self.path, timeout=BUSY_TIMEOUT)) as db, db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys = ON")
            yield db

    def initialize(self):
        if sqlite3.sqlite_version_info < (3, 35, 0):
            raise RuntimeError("The production database requires SQLite 3.35 or later.")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            if db.execute("PRAGMA journal_mode = WAL").fetchone()[0] != "wal":
                raise RuntimeError("The production database requires SQLite WAL on local storage.")
            # Keep schema changes and their version bump in the same transaction.
            db.execute("BEGIN IMMEDIATE")
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version > len(_MIGRATIONS):
                raise RuntimeError("This database uses a newer production schema.")
            for new_version, statements in enumerate(_MIGRATIONS[version:], start=version + 1):
                for statement in statements:
                    db.execute(statement)
                db.execute(f"PRAGMA user_version = {new_version}")

    def upsert_user(self, google_sub, email, name):
        if google_sub.startswith(_LOCAL_SUB_PREFIX):
            raise ValueError("Google subject uses a reserved prefix.")
        with self._connect() as db:
            row = db.execute(
                """INSERT INTO users (id, google_sub, email, name) VALUES (?, ?, ?, ?)
                   ON CONFLICT(google_sub) DO UPDATE
                   SET email = excluded.email, name = excluded.name
                   RETURNING id, email, name""",
                (uuid4().hex, google_sub, email, name),
            ).fetchone()
            return dict(row)

    def create_local_user(self, username, password_hash):
        username = username.lower()
        user_id = uuid4().hex
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute(
                "SELECT 1 FROM local_credentials WHERE username = ?", (username,)
            ).fetchone() is not None:
                return None
            db.execute(
                "INSERT INTO users (id, google_sub, email, name) VALUES (?, ?, ?, ?)",
                (user_id, _LOCAL_SUB_PREFIX + user_id, "", username),
            )
            db.execute(
                "INSERT INTO local_credentials (username, user_id, password_hash) VALUES (?, ?, ?)",
                (username, user_id, password_hash),
            )
            return {"id": user_id, "email": "", "name": username}

    def local_credentials(self, username):
        with self._connect() as db:
            row = db.execute(
                """SELECT users.id, users.email, users.name, local_credentials.password_hash
                   FROM local_credentials JOIN users ON users.id = local_credentials.user_id
                   WHERE local_credentials.username = ?""",
                (username.lower(),),
            ).fetchone()
            return dict(row) if row is not None else None

    def create_session(self, user_id, token_hash, expires_at):
        with self._connect() as db:
            db.execute("DELETE FROM sessions WHERE expires_at <= ?", (int(time()),))
            db.execute(
                "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                (token_hash, user_id, expires_at),
            )

    def session_user(self, token_hash):
        with self._connect() as db:
            row = db.execute(
                """SELECT users.id, users.email, users.name FROM sessions
                   JOIN users ON users.id = sessions.user_id
                   WHERE sessions.token_hash = ? AND sessions.expires_at > ?""",
                (token_hash, int(time())),
            ).fetchone()
            return dict(row) if row is not None else None

    def delete_session(self, token_hash):
        with self._connect() as db:
            db.execute("DELETE FROM sessions WHERE token_hash = ?", (token_hash,))

    def create_login(self, state_hash, browser_hash, nonce, verifier, expires_at):
        with self._connect() as db:
            db.execute("DELETE FROM pending_logins WHERE expires_at <= ?", (int(time()),))
            db.execute(
                """INSERT INTO pending_logins (state_hash, browser_hash, nonce, verifier, expires_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (state_hash, browser_hash, nonce, verifier, expires_at),
            )

    def consume_login(self, state_hash, browser_hash):
        with self._connect() as db:
            row = db.execute(
                """DELETE FROM pending_logins
                   WHERE state_hash = ? AND browser_hash = ? AND expires_at > ?
                   RETURNING nonce, verifier""",
                (state_hash, browser_hash, int(time())),
            ).fetchone()
            return dict(row) if row is not None else None

    def list_conversations(self, user_id):
        with self._connect() as db:
            return [
                dict(row)
                for row in db.execute(
                    """SELECT id, title, updated_at, state, secondary_state FROM conversations
                       WHERE user_id = ? ORDER BY updated_at DESC, id DESC""",
                    (user_id,),
                )
            ]

    def create_conversation(self, user_id, title, state=None, secondary_state=None):
        with self._connect() as db:
            row = db.execute(
                """INSERT INTO conversations (id, user_id, title, updated_at, state, secondary_state)
                   SELECT ?, ?, ?, ?, ?, ?
                   WHERE (SELECT count(*) FROM conversations WHERE user_id = ?) < ?
                   RETURNING id, title, updated_at, state, secondary_state""",
                (uuid4().hex, user_id, title, _timestamp(), state, secondary_state, user_id, MAX_CHATS),
            ).fetchone()
            if row is None:
                raise StorageLimit(f"An account can have up to {MAX_CHATS} chats.")
            return dict(row)

    def get_conversation(self, user_id, conversation_id):
        with self._connect() as db:
            # Read the revision and messages from the same database snapshot.
            db.execute("BEGIN")
            row = db.execute(
                """SELECT id, title, updated_at, revision, state, secondary_state FROM conversations
                   WHERE id = ? AND user_id = ?""",
                (conversation_id, user_id),
            ).fetchone()
            if row is None:
                return None
            messages = [
                dict(message)
                for message in db.execute(
                    """SELECT role, text FROM messages
                       WHERE conversation_id = ? ORDER BY position""",
                    (conversation_id,),
                )
            ]
            return {**dict(row), "messages": messages}

    def set_conversation_state(self, user_id, conversation_id, state, secondary_state=None):
        with self._connect() as db:
            return db.execute(
                "UPDATE conversations SET state = ?, secondary_state = ? WHERE id = ? AND user_id = ?",
                (state, secondary_state, conversation_id, user_id),
            ).rowcount == 1

    def delete_conversation(self, user_id, conversation_id):
        with self._connect() as db:
            result = db.execute(
                "DELETE FROM conversations WHERE id = ? AND user_id = ?",
                (conversation_id, user_id),
            )
            return result.rowcount == 1

    def append_turn(self, user_id, conversation_id, expected_revision, question, answer):
        compact_question = " ".join(question.split())
        title = compact_question
        if len(title) > 72:
            title = title[:71].rstrip() + "…"
        with self._connect() as db:
            row = db.execute(
                """UPDATE conversations
                   SET revision = revision + 1,
                       updated_at = ?,
                       title = CASE
                           WHEN revision = 0 AND title = ? AND ? != '' THEN ?
                           ELSE title
                       END
                   WHERE id = ? AND user_id = ? AND revision = ?
                   RETURNING revision""",
                (_timestamp(), DEFAULT_CHAT_TITLE, title, title,
                 conversation_id, user_id, expected_revision),
            ).fetchone()
            if row is None:
                return False
            last_position = 2 * row["revision"]
            if last_position > MAX_MESSAGES:
                raise StorageLimit(f"A chat can have up to {MAX_MESSAGES} messages.")
            db.executemany(
                "INSERT INTO messages (conversation_id, position, role, text) VALUES (?, ?, ?, ?)",
                (
                    (conversation_id, last_position - 1, "user", question),
                    (conversation_id, last_position, "assistant", answer),
                ),
            )
            return True

    def delete_user(self, user_id):
        with self._connect() as db:
            db.execute("DELETE FROM users WHERE id = ?", (user_id,))

    def backup(self, destination: Path):
        destination = Path(destination)
        # Reserve a new file so an existing database or backup cannot be overwritten.
        with destination.open("xb"):
            pass
        deadline = monotonic() + 60

        def check_deadline(_status, _remaining, _total):
            if monotonic() > deadline:
                raise TimeoutError("The database backup did not finish within 60 seconds.")

        try:
            with self._connect() as source, closing(sqlite3.connect(destination)) as copy:
                source.backup(copy, pages=128, progress=check_deadline)
        except BaseException:
            destination.unlink(missing_ok=True)
            raise
