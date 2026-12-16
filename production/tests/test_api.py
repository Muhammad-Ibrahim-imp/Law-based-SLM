"""Regression checks for ownership, sign-in state, and saved replies."""

import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

from production.app import create_app
from production.config import Settings

BASE = "https://chat.example.test"
ORIGIN = {"Origin": BASE}


class TestModels:
    def answer(self, history, question, emit):
        emit("chunk", {"profile": "general", "text": "Hello."})
        return "None", [{"profile": "general", "text": "Hello."}]


class CJIModels:
    def __init__(self, route="Criminal Law"):
        self.route = route

    def answer_legal(self, history, question, state, secondary_state, emit):
        from production.inference import LocalModels
        model = object.__new__(LocalModels)
        model.route = lambda *_: self.route
        return model.answer_legal(history, question, state, secondary_state, emit)


class AccountAndChatTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.database = Path(temporary.name) / "chats.sqlite3"
        settings = Settings(BASE, "test-id", "test-secret", self.database)
        self.models = TestModels()
        app = create_app(settings, models=self.models)
        self.alice = TestClient(app, base_url=BASE)
        self.alice.__enter__()
        self.addCleanup(self.alice.__exit__, None, None, None)
        self.bob = TestClient(app, base_url=BASE)
        self.addCleanup(self.bob.close)

    def test_installable_client(self):
        for page in ("/", "/chat"):
            self.assertIn("/static/laya.webmanifest", self.alice.get(page).text)
        manifest = self.alice.get("/static/laya.webmanifest").json()
        self.assertEqual(manifest["start_url"], "/chat")
        for icon in manifest["icons"]:
            self.assertEqual(self.alice.get("/static/" + icon["src"]).status_code, 200)
        self.assertIn("javascript", self.alice.get("/sw.js").headers["content-type"])
        self.assertEqual(self.alice.get("/static/offline.html").status_code, 200)

    def sign_in(self, client, subject):
        start = client.get("/auth/login", follow_redirects=False)
        self.assertEqual(start.status_code, 303)
        params = parse_qs(urlsplit(start.headers["location"]).query)
        self.assertEqual(params["code_challenge_method"], ["S256"])
        state = params["state"][0]
        identity = (subject, subject + "@example.test", subject)
        with patch("production.auth._google_identity", return_value=identity):
            result = client.get(
                "/auth/callback", params={"state": state, "code": "test-code"}, follow_redirects=False,
            )
        self.assertEqual(result.headers["location"], "/chat")
        cookie = next(value for value in result.headers.get_list("set-cookie")
                      if value.startswith("sd1_session="))
        for flag in ("httponly", "secure", "samesite=lax"):
            self.assertIn(flag, cookie.lower())
        return state

    def test_isolation_streaming_and_account_deletion(self):
        self.assertEqual(self.alice.get("/api/me").status_code, 401)
        self.sign_in(self.alice, "alice")
        self.sign_in(self.bob, "bob")
        self.assertEqual(self.alice.post("/api/conversations", json={}).status_code, 403)

        created = self.alice.post("/api/conversations", json={}, headers=ORIGIN)
        self.assertEqual(created.status_code, 201, created.text)
        path = "/api/conversations/" + created.json()["id"]
        self.assertEqual(self.bob.get(path).status_code, 404)
        self.assertEqual(self.bob.get("/api/conversations").json()["conversations"], [])
        self.assertEqual(self.bob.delete(path, headers=ORIGIN).status_code, 404)
        self.assertEqual(self.bob.post(path + "/messages", json={"question": "Hello"}, headers=ORIGIN).status_code, 404)

        result = self.alice.post(path + "/messages", json={"question": "Hello"}, headers=ORIGIN)
        self.assertEqual(result.status_code, 200, result.text)
        self.assertIn("event: chunk", result.text)
        self.assertIn("event: done", result.text)
        self.assertEqual([message["role"] for message in self.alice.get(path).json()["messages"]],
                         ["user", "assistant"])

        self.assertEqual(self.alice.delete("/api/account", headers=ORIGIN).status_code, 204)
        self.assertEqual(self.alice.get("/api/me").status_code, 401)
        self.sign_in(self.alice, "alice")
        self.assertEqual(self.alice.get(path).status_code, 404)

    def test_hybrid_retrieval_requires_explicit_pinned_snapshot_configuration(self):
        digest = "a" * 64
        for strategy in ("hybrid_rrf", "hybrid_rrf_guarded", "hybrid_rrf_calibrated"):
            with self.subTest(strategy=strategy):
                with self.assertRaisesRegex(ValueError, "requires LEGAL_HYBRID_FTS_INDEX"):
                    Settings(BASE, "", "", self.database, retrieval_strategy=strategy)
                settings = Settings(BASE, "", "", self.database,
                    qdrant_collection="candidate-" + digest[:12], retrieval_strategy=strategy,
                    hybrid_fts_index=Path("hybrid.sqlite"), hybrid_corpus_sha256=digest)
                self.assertEqual(settings.retrieval_strategy, strategy)
                with self.assertRaisesRegex(ValueError, "matching immutable corpus snapshot"):
                    Settings(BASE, "", "", self.database, qdrant_collection="legal_chunks",
                        retrieval_strategy=strategy, hybrid_fts_index=Path("hybrid.sqlite"),
                        hybrid_corpus_sha256=digest)
        self.assertEqual(Settings(BASE, "", "", self.database).retrieval_strategy, "layered")

    def test_login_state_cannot_be_replayed(self):
        state = self.sign_in(self.alice, "alice")
        with patch("production.auth._google_identity") as exchange:
            repeated = self.alice.get(
                "/auth/callback", params={"state": state, "code": "test-code"}, follow_redirects=False,
            )
        exchange.assert_not_called()
        self.assertEqual(repeated.headers["location"], "/chat?auth=failed")
        self.assertEqual(self.alice.post("/auth/logout", headers=ORIGIN).status_code, 204)
        self.assertEqual(self.alice.get("/api/me").status_code, 401)

    def test_host_body_and_content_type(self):
        self.assertEqual(self.alice.get("/", headers={"Host": "untrusted.test"}).status_code, 400)
        self.assertEqual(self.alice.post("/api/conversations", content="x").status_code, 415)
        self.assertEqual(self.alice.post("/api/conversations", json={"title": "x" * 25000}).status_code, 413)

    def test_home_and_chat_have_separate_entry_points(self):
        home = self.alice.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn('href="/chat"', home.text)
        self.assertIn("Try it out", home.text)
        self.assertNotIn('id="account-form"', home.text)

        chat = self.alice.get("/chat")
        self.assertEqual(chat.status_code, 200)
        self.assertIn('id="account-form"', chat.text)

        legacy_callback = self.alice.get("/?auth=failed", follow_redirects=False)
        self.assertEqual(legacy_callback.status_code, 303)
        self.assertEqual(legacy_callback.headers["location"], "/chat?auth=failed")

    def test_local_accounts_save_private_chats_and_can_sign_back_in(self):
        password = "a test passphrase for this account"
        credentials = {"username": "SavEd_Chat", "password": password}
        self.assertEqual(self.alice.post("/auth/signup", json=credentials).status_code, 403)
        signup = self.alice.post("/auth/signup", json=credentials, headers=ORIGIN)
        self.assertEqual(signup.status_code, 201, signup.text)
        self.assertEqual(signup.json()["name"], "saved_chat")
        self.assertIn("secure", signup.headers["set-cookie"].lower())
        with closing(sqlite3.connect(self.database)) as db:
            stored = db.execute("SELECT password_hash FROM local_credentials").fetchone()[0]
        self.assertNotIn(password, stored)
        self.assertTrue(stored.startswith("$argon2id$"))
        duplicate = self.bob.post("/auth/signup", json={**credentials, "username": "saved_chat"}, headers=ORIGIN)
        self.assertEqual(duplicate.status_code, 409)

        created = self.alice.post("/api/conversations", json={}, headers=ORIGIN)
        self.assertEqual(created.status_code, 201, created.text)
        path = "/api/conversations/" + created.json()["id"]
        result = self.alice.post(path + "/messages", json={"question": "Keep this reply."}, headers=ORIGIN)
        self.assertIn("event: done", result.text)
        self.sign_in(self.bob, "saved_chat")
        self.assertEqual(self.bob.get(path).status_code, 404)
        self.assertEqual(self.alice.post("/auth/logout", headers=ORIGIN).status_code, 204)

        bad = self.alice.post("/auth/signin", json={**credentials, "password": "an incorrect long passphrase"}, headers=ORIGIN)
        unknown = self.alice.post("/auth/signin", json={**credentials, "username": "other_user"}, headers=ORIGIN)
        self.assertEqual(bad.status_code, 401)
        self.assertEqual(unknown.json(), bad.json())
        self.assertEqual(self.alice.post("/auth/signin", json=credentials, headers=ORIGIN).status_code, 200)
        self.assertEqual(self.alice.get(path).json()["messages"][0]["text"], "Keep this reply.")
        self.assertEqual(self.alice.delete("/api/account", headers=ORIGIN).status_code, 204)
        with closing(sqlite3.connect(self.database)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM local_credentials").fetchone()[0], 0)

    def test_guest_uses_supplied_history_without_storing_it(self):
        path = "/api/guest/messages"
        data = {"question": "What did I say?", "history": [
            {"role": "user", "text": "This is a guest-only turn."},
            {"role": "assistant", "text": "Understood."},
        ]}
        self.assertEqual(self.alice.post(path, json=data).status_code, 403)
        self.assertEqual(self.alice.post(path, json={**data, "state": "CA"}, headers=ORIGIN).status_code, 422)
        for history in ([data["history"][0]], [{"role": "system", "text": "x"}], [
            {"role": "user", "text": "é" * 4200}, {"role": "assistant", "text": "ok"},
        ]):
            self.assertEqual(self.alice.post(path, json={**data, "history": history}, headers=ORIGIN).status_code, 422)

        with patch.object(self.models, "answer", wraps=self.models.answer) as answer:
            result = self.alice.post(path, json=data, headers=ORIGIN)
        self.assertEqual(result.status_code, 200, result.text)
        self.assertIn("event: chunk", result.text)
        done = result.text.split("event: done\ndata: ")[1].splitlines()[0]
        self.assertIsNone(json.loads(done)["conversation_id"])
        self.assertNotIn("set-cookie", result.headers)
        self.assertEqual(answer.call_args.args[0], (("user", "This is a guest-only turn."), ("assistant", "Understood.")))
        self.assertEqual(self.alice.get("/api/conversations").status_code, 401)
        with closing(sqlite3.connect(self.database)) as db:
            for table in ("users", "local_credentials", "sessions", "conversations", "messages"):
                self.assertEqual(db.execute(f"SELECT count(*) FROM {table}").fetchone()[0], 0, table)

    def test_chat_defaults_to_new_york_and_rejects_alternate_states(self):
        self.sign_in(self.alice, "state-user")
        created = self.alice.post("/api/conversations", json={}, headers=ORIGIN)
        self.assertEqual(created.status_code, 201, created.text)
        path = "/api/conversations/" + created.json()["id"]
        chat = self.alice.get(path).json()
        self.assertEqual((chat["state"], chat["secondary_state"]), ("NY", None))
        bad = self.alice.put(path + "/jurisdiction", json={"state": "ZZ"}, headers=ORIGIN)
        self.assertEqual(bad.status_code, 422)
        same = self.alice.put(path + "/jurisdiction", json={"state": "NY", "secondary_state": "CA"}, headers=ORIGIN)
        self.assertEqual(same.status_code, 422)
        update = self.alice.put(path + "/jurisdiction", json={"state": "WA", "secondary_state": None}, headers=ORIGIN)
        self.assertEqual(update.status_code, 422)
        self.assertEqual(self.alice.get(path).json()["state"], "NY")

    def test_guest_sse_returns_cji_navigation_without_streaming_answer_text(self):
        settings = Settings(BASE, "test-id", "test-secret", self.database.with_name("cji.sqlite3"))
        with TestClient(create_app(settings, models=CJIModels()), base_url=BASE) as client:
            response = client.post("/api/guest/messages", json={
                "question": "Provide jury-charge contents for a minor theft accusation.",
            }, headers=ORIGIN)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertNotIn("event: chunk", response.text)
        self.assertIn("event: done", response.text)
        self.assertIn("nycourts.gov", response.text)
        self.assertIn("no instruction bodies", response.text)

    def test_google_is_optional(self):
        self.assertTrue(self.alice.get("/api/features").json()["google_sign_in"])
        settings = Settings(BASE, "", "", self.database.with_name("without_google.sqlite3"))
        with TestClient(create_app(settings, models=self.models), base_url=BASE) as client:
            self.assertFalse(client.get("/api/features").json()["google_sign_in"])
            self.assertEqual(client.get("/auth/login", follow_redirects=False).status_code, 503)
            response = client.post("/auth/signup", json={"username": "local_only", "password": "example passphrase"}, headers=ORIGIN)
            self.assertEqual(response.status_code, 201, response.text)

    def test_password_endpoints_share_a_rate_limit(self):
        for index in range(10):
            path = "/auth/signin" if index % 2 == 0 else "/auth/signup"
            result = self.alice.post(path, json={}, headers=ORIGIN)
            self.assertIn(result.status_code, (401, 422))
        result = self.alice.post("/auth/signin", json={}, headers=ORIGIN)
        self.assertEqual(result.status_code, 429)
        self.assertEqual(result.headers["retry-after"], "60")
        self.assertEqual(self.alice.get("/api/features").status_code, 200)
