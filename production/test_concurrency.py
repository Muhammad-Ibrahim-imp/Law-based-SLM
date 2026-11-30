"""Exercise the production chat endpoint with private throwaway accounts and a temporary DB.

Run from the repository root: python -m production.test_concurrency --clients 5
Add --real to use the installed Laya and Ollama. The default uses a gated model double.
"""
import argparse
import json
import secrets
import tempfile
from collections import Counter
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from threading import Barrier, Event, Lock
from time import monotonic, time

from fastapi.testclient import TestClient

from .app import create_app
from .auth import SESSION_COOKIE
from .config import Settings
from .storage import Store


class GatedModel:
    def __init__(self, expected):
        self.remaining = expected
        self.lock = Lock()
        self.full = Event()
        self.release = Event()

    def answer(self, history, question, emit):
        with self.lock:
            self.remaining -= 1
            if self.remaining == 0:
                self.full.set()
        if not self.release.wait(30):
            raise RuntimeError("Test timed out waiting for concurrent admissions.")
        emit("chunk", {"profile": "general", "text": "Hello"})
        return "None", [{"profile": "general", "text": "Hello"}]


def run(directory, count, real, context, guest):
    origin = "https://sd1.test"
    settings = replace(Settings.from_env(), public_origin=origin, google_client_id="", google_client_secret="",
                       database=directory / "load.sqlite3", max_active=30, context_tokens=context)
    store = Store(settings.database)
    model = None if real else GatedModel(count)
    app = create_app(settings, store=store, models=model)
    barrier = Barrier(count)

    def make_chat(index):
        user = store.upsert_user(str(index), f"user{index}@example.test", f"Tester {index}")
        token = secrets.token_urlsafe(32)
        store.create_session(user["id"], sha256(token.encode()).hexdigest(), int(time()) + 3600)
        chat = store.create_conversation(user["id"], "Load test")
        return user["id"], chat["id"], token

    def ask(chat, synchronize=True):
        headers = {"Origin": origin}
        path = "/api/guest/messages"
        if not guest:
            user_id, chat_id, token = chat
            headers["Cookie"] = f"{SESSION_COOKIE}={token}"
            path = f"/api/conversations/{chat_id}/messages"
        if synchronize:
            barrier.wait(timeout=30)
        start = monotonic()
        result = client.post(path,
                             json={"question": "Say hello in five words."}, headers=headers)
        elapsed = monotonic() - start
        if result.status_code != 200:
            return f"HTTP {result.status_code}", elapsed
        frames = result.text.split("\n\n")
        done = [frame for frame in frames if frame.startswith("event: done\ndata: ")]
        if len(done) != 1 or not any(frame.startswith("event: chunk\n") for frame in frames):
            return "incomplete stream", elapsed
        payload = json.loads(done[0].split("data: ", 1)[1])
        if guest:
            return ("completed" if payload["conversation_id"] is None else "unexpected guest save"), elapsed
        messages = store.get_conversation(user_id, chat_id)["messages"]
        if payload["conversation_id"] != chat_id or len(messages) != 2 or messages[-1]["text"] != payload["reply"]:
            return "storage mismatch", elapsed
        return "saved", elapsed

    with TestClient(app, base_url=origin) as client:
        chats = [None if guest else make_chat(index) for index in range(count)]
        with ThreadPoolExecutor(max_workers=count) as pool:
            calls = [pool.submit(ask, chat) for chat in chats]
            if model:
                try:
                    if not model.full.wait(30):
                        raise RuntimeError("The requested jobs did not overlap.")
                    if count == settings.max_active:
                        status, _ = ask(None if guest else make_chat(count), synchronize=False)
                        if status != "HTTP 503":
                            raise RuntimeError(f"Expected 503 for an extra request, got {status}.")
                        print("Extra request while all 30 slots were occupied: HTTP 503")
                finally:
                    model.release.set()
            results = [call.result() for call in calls]
        counts = Counter(status for status, _ in results)
        print(dict(counts), f"Longest request: {max(t for _, t in results):.2f}s")
        return counts["completed" if guest else "saved"] == count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clients", type=int, choices=range(1, 31), default=5)
    parser.add_argument("--real", action="store_true")
    parser.add_argument("--context", type=int, choices=(4096, 8192, 16384, 32768), default=4096,
                        help="Qwen window for this test process only")
    parser.add_argument("--guest", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        passed = run(Path(directory), args.clients, args.real, args.context, args.guest)
    raise SystemExit(0 if passed else 1)
