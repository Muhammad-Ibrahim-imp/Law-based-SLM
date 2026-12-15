"""Verify burst handling with small, isolated test fixtures."""

import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from unittest.mock import patch

from fastapi.testclient import TestClient

from production.app import create_app
from production.config import Settings
from production.inference import LocalModels, RoutingBatcher
from production.storage import Store


class CapacityTests(unittest.TestCase):
    def test_126_simultaneous_replies_save_complete_turns(self):
        count = 126
        with tempfile.TemporaryDirectory() as directory:
            store = Store(Path(directory) / "concurrent.sqlite3")
            store.initialize()
            user = store.upsert_user("test-user", "tester@example.test", "Tester")
            chats = [store.create_conversation(user["id"], f"Chat {i}")["id"] for i in range(count)]
            start = Barrier(count)

            def save(index):
                start.wait(timeout=30)
                return store.append_turn(user["id"], chats[index], 0, f"Question {index}", "Answer")

            # No SQLite waiting: concurrent app writers must be serialized before connecting.
            with patch("production.storage.BUSY_TIMEOUT", 0), ThreadPoolExecutor(max_workers=count) as pool:
                self.assertEqual(list(pool.map(save, range(count))), [True] * count)
            for index, chat_id in enumerate(chats):
                chat = store.get_conversation(user["id"], chat_id)
                self.assertEqual(chat["revision"], 1)
                self.assertEqual(chat["messages"], [
                    {"role": "user", "text": f"Question {index}"},
                    {"role": "assistant", "text": "Answer"},
                ])

    def test_default_capacity_and_context(self):
        with patch.dict("os.environ", {}, clear=True):
            settings = Settings.from_env()
            self.assertEqual(settings.max_active, 6)
            self.assertEqual(settings.model_id, "qwen3.5:2b")
            self.assertEqual(settings.family_model_id, "dpo-c-750-rft-4-500:latest")
            self.assertEqual(settings.criminal_model_id, "dpo-a-250-rft-4-500:latest")
            self.assertEqual(settings.laya_threads, 6)
            self.assertEqual(settings.context_tokens, 4096)

    def test_reply_capacity_can_be_calibrated_above_and_below_the_default(self):
        with patch.dict("os.environ", {"SD1_MAX_ACTIVE": "64"}, clear=True):
            self.assertEqual(Settings.from_env().max_active, 64)
        with patch.dict("os.environ", {"SD1_MAX_ACTIVE": "1"}, clear=True):
            self.assertEqual(Settings.from_env().per_user_active, 1)
        with patch.dict("os.environ", {"SD1_MAX_ACTIVE": "129"}, clear=True):
            with self.assertRaisesRegex(ValueError, "SD1_MAX_ACTIVE"):
                Settings.from_env()

    def test_thirty_password_requests_per_burst(self):
        with tempfile.TemporaryDirectory() as directory:
            origin = "https://capacity.test"
            settings = Settings(origin, "", "", Path(directory) / "accounts.sqlite3")
            for action, expected in (("signup", 201), ("signin", 200)):
                # A fresh limiter for the second burst, using the same saved accounts.
                with TestClient(create_app(settings, models=object()), base_url=origin) as client:
                    start = Barrier(30)

                    def attempt(index):
                        start.wait(timeout=15)
                        return client.post(
                            f"/auth/{action}", headers={"Origin": origin},
                            json={"username": f"tester_{index}", "password": "temporary test password"},
                        ).status_code

                    with ThreadPoolExecutor(max_workers=30) as pool:
                        self.assertEqual(list(pool.map(attempt, range(30))), [expected] * 30)

    def test_router_keeps_126_results_in_order(self):
        count = 126
        seen = []

        def classify(states):
            seen.extend(states)
            return [str(state[0]) for state in states]

        batcher = RoutingBatcher(classify, count)
        try:
            start = Barrier(count)

            def route(index):
                start.wait(timeout=15)
                return batcher.submit([index])

            with ThreadPoolExecutor(max_workers=count) as pool:
                self.assertEqual(list(pool.map(route, range(count))), [str(i) for i in range(count)])
            self.assertEqual(sorted(seen), [[i] for i in range(count)])
        finally:
            batcher.close()

    def test_routing_keeps_end_of_long_question(self):
        models = LocalModels.__new__(LocalModels)
        models.routing_room = 12
        models.encode_route = lambda text, limit: list(text)[:limit]
        result = models.routing_state("A" * 40 + "ENDING")
        self.assertEqual(len(result), 12)
        self.assertEqual(result[-6:], list("ENDING"))

    def test_routing_state_uses_only_current_question(self):
        models = LocalModels.__new__(LocalModels)
        models.routing_room = 32
        models.encode_route = lambda text, limit: text.split()
        self.assertEqual(models.routing_state("new question"), ["user:", "new", "question"])

    def test_larger_guest_history_and_question_reach_the_model(self):
        class GuestModel:
            def answer(self, history, question, emit):
                self.observed = len(history), len(question)
                return "None", [{"profile": "general", "text": "OK"}]

        with tempfile.TemporaryDirectory() as directory:
            origin = "https://capacity.test"
            settings = Settings(origin, "", "", Path(directory) / "accounts.sqlite3")
            model = GuestModel()
            history = [{"role": role, "text": "x" * 1500} for _ in range(20) for role in ("user", "assistant")]
            with TestClient(create_app(settings, models=model), base_url=origin) as client:
                response = client.post("/api/guest/messages", headers={"Origin": origin},
                                       json={"history": history, "question": "x" * 12000})
            self.assertIn("event: done", response.text)
            self.assertEqual(model.observed, (40, 12000))
