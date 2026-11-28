"""Regression checks for ownership, sign-in state, and saved replies."""

import hashlib
import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

from production.app import create_app
from production.auth import _google_identity
from production.config import Settings, google_client_secret_from_env

BASE = "https://chat.example.test"
ORIGIN = {"Origin": BASE}


class TestModels:
    def answer(self, history, question, emit):
        emit("chunk", {"profile": "general", "text": "Hello."})
        return "None", [{"profile": "general", "text": "Hello."}]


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

    def test_google_cancel_consumes_the_flow_without_exchanging_a_code(self):
        login = self.alice.get("/auth/login", follow_redirects=False)
        params = parse_qs(urlsplit(login.headers["location"]).query)
        self.assertEqual(params["redirect_uri"], [BASE + "/auth/callback"])
        self.assertEqual(params["scope"], ["openid email profile"])
        self.assertEqual(params["prompt"], ["select_account"])
        state = params["state"][0]
        with patch("production.auth._google_identity") as exchange:
            remote = self.bob.get("/auth/callback", params={"state": state, "code": "unused"}, follow_redirects=False)
            self.assertEqual(remote.headers["location"], "/chat?auth=failed")
            cancelled = self.alice.get("/auth/callback", params={"state": state, "error": "access_denied"}, follow_redirects=False)
            self.assertEqual(cancelled.headers["location"], "/chat?auth=cancelled")
            self.assertEqual(self.alice.get("/api/me").status_code, 401)
            exchange.assert_not_called()
        with closing(sqlite3.connect(self.database)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM pending_logins").fetchone()[0], 0)

    def test_google_login_keeps_local_account_separate_and_rotates_the_session(self):
        signup = self.alice.post("/auth/signup", headers=ORIGIN,
                                 json={"username": "alice", "password": "example passphrase"})
        self.assertEqual(signup.status_code, 201)
        old_token = self.alice.cookies["sd1_session"]
        self.sign_in(self.alice, "alice")
        user = self.alice.get("/api/me").json()
        self.assertNotEqual(user["id"], signup.json()["id"])
        self.assertNotEqual(self.alice.cookies["sd1_session"], old_token)
        self.assertEqual(self.bob.get("/api/me", headers={"Cookie": f"sd1_session={old_token}"}).status_code, 401)
        with closing(sqlite3.connect(self.database)) as db:
            expected = hashlib.sha256(self.alice.cookies["sd1_session"].encode("ascii")).hexdigest()
            self.assertEqual(db.execute("SELECT token_hash FROM sessions").fetchall(), [(expected,)])
        self.sign_in(self.alice, "alice")
        self.assertEqual(self.alice.get("/api/me").json()["id"], user["id"])

    def test_google_secret_can_be_loaded_from_a_private_file(self):
        secret_path = self.database.parent / "oauth.secret"
        secret_path.write_text("test-secret\n", encoding="utf-8")
        with patch.dict(os.environ, {"SD1_GOOGLE_CLIENT_SECRET_FILE": str(secret_path),
                                     "SD1_GOOGLE_CLIENT_SECRET": ""}):
            self.assertEqual(google_client_secret_from_env(), "test-secret")
        with patch.dict(os.environ, {"SD1_GOOGLE_CLIENT_SECRET_FILE": str(secret_path),
                                     "SD1_GOOGLE_CLIENT_SECRET": "other-secret"}):
            with self.assertRaises(ValueError):
                google_client_secret_from_env()

    def test_google_exchange_passes_audience_and_rejects_invalid_claims(self):
        nonce = "a" * 43
        settings = Settings(BASE, "test-id", "test-secret", self.database)
        claims = {"nonce": nonce, "sub": "1234", "email": "alice@example.test",
                  "email_verified": True, "name": "Alice"}
        with patch("production.auth.requests.Session") as session, \
                patch("production.auth.id_token.verify_oauth2_token") as verify:
            exchange = session.return_value.__enter__.return_value.post
            exchange.return_value.status_code = 200
            exchange.return_value.json.return_value = {"id_token": "test-token"}
            verify.return_value = claims
            flow = {"nonce": nonce, "verifier": "test-verifier"}
            self.assertEqual(_google_identity("code", flow, settings), ("1234", "alice@example.test", "Alice"))
            self.assertEqual(verify.call_args.kwargs["audience"], "test-id")
            self.assertEqual(exchange.call_args.kwargs["data"]["code_verifier"], "test-verifier")
            for changes in ({"nonce": "b" * 43}, {"email_verified": False},
                            {"azp": "another-client"}, {"sub": "local:reserved"}):
                with self.subTest(changes=changes), self.assertRaises(ValueError):
                    verify.return_value = claims | changes
                    _google_identity("code", flow, settings)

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
        for history in ([data["history"][0]], [{"role": "system", "text": "x"}], [
            {"role": "user", "text": "é" * 262144}, {"role": "assistant", "text": "too many bytes"},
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

    def test_google_is_optional(self):
        self.assertTrue(self.alice.get("/api/features").json()["google_sign_in"])
        settings = Settings(BASE, "", "", self.database.with_name("without_google.sqlite3"))
        with TestClient(create_app(settings, models=self.models), base_url=BASE) as client:
            self.assertFalse(client.get("/api/features").json()["google_sign_in"])
            self.assertEqual(client.get("/auth/login", follow_redirects=False).status_code, 503)
            response = client.post("/auth/signup", json={"username": "local_only", "password": "example passphrase"}, headers=ORIGIN)
            self.assertEqual(response.status_code, 201, response.text)

    def test_password_endpoints_share_a_rate_limit(self):
        for index in range(30):
            path = "/auth/signin" if index % 2 == 0 else "/auth/signup"
            result = self.alice.post(path, json={}, headers=ORIGIN)
            self.assertIn(result.status_code, (401, 422))
        result = self.alice.post("/auth/signin", json={}, headers=ORIGIN)
        self.assertEqual(result.status_code, 429)
        self.assertEqual(result.headers["retry-after"], "60")
        self.assertEqual(self.alice.get("/api/features").status_code, 200)
