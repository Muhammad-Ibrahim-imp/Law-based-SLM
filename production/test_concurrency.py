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
from math import ceil
from pathlib import Path
from threading import Barrier, Event, Lock
from time import monotonic, time

from fastapi.testclient import TestClient

from .app import create_app
from .auth import SESSION_COOKIE
from .config import MAX_ACTIVE_REPLIES, Settings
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


def p95(samples):
    ordered = sorted(samples)
    return ordered[ceil(0.95 * len(ordered)) - 1]


def run(directory, settings, count, real, guest, rounds, questions):
    origin = "https://sd1.test"
    settings = replace(settings, public_origin=origin, google_client_id="", google_client_secret="",
                       database=directory / "load.sqlite3")
    store = Store(settings.database)
    model = None if real else GatedModel(count)
    app = create_app(settings, store=store, models=model)
    barrier = Barrier(count)
    first_chunk_at = {}

    async def timed_app(scope, receive, send):
        if scope["type"] != "http":
            return await app(scope, receive, send)
        request_id = dict(scope["headers"]).get(b"x-sd1-benchmark-id")
        if request_id:
            # Model distinct visitors so later bursts keep each client's usual rate limits.
            client_number = int(request_id.split(b"-")[1]) + 1
            scope = {**scope, "client": (f"192.0.2.{client_number}", 50000)}

        async def timed_send(message):
            # TestClient buffers the response. Measure when the app emits text.
            if request_id and message.get("body", b"").startswith(b"event: chunk\n"):
                first_chunk_at.setdefault(request_id, monotonic())
            await send(message)

        await app(scope, receive, timed_send)

    def make_chat(index):
        user = store.upsert_user(str(index), f"user{index}@example.test", f"Tester {index}")
        token = secrets.token_urlsafe(32)
        store.create_session(user["id"], sha256(token.encode()).hexdigest(), int(time()) + 3600)
        chat = store.create_conversation(user["id"], "Load test")
        return user["id"], chat["id"], token

    def ask(index, round_index, chat, synchronize=True):
        request_id = f"{round_index}-{index}"
        headers = {"Origin": origin, "X-SD1-Benchmark-Id": request_id}
        path = "/api/guest/messages"
        question = questions[(index + round_index) % len(questions)]
        history = chat if guest else None
        if not guest:
            user_id, chat_id, token = chat
            headers["Cookie"] = f"{SESSION_COOKIE}={token}"
            path = f"/api/conversations/{chat_id}/messages"
        if synchronize:
            barrier.wait(timeout=30)
        start = monotonic()
        body = {"question": question}
        if guest:
            body["history"] = history
        result = client.post(path, json=body, headers=headers)
        elapsed = monotonic() - start
        first = first_chunk_at.pop(request_id.encode("ascii"), None)
        first = None if first is None else first - start
        if result.status_code != 200:
            return f"HTTP {result.status_code}", elapsed, first
        frames = result.text.split("\n\n")
        done = [frame for frame in frames if frame.startswith("event: done\ndata: ")]
        errors = [frame for frame in frames if frame.startswith("event: error\ndata: ")]
        if errors:
            message = json.loads(errors[0].split("data: ", 1)[1])["message"]
            return f"stream error: {message}", elapsed, first
        if len(done) != 1 or first is None:
            return "incomplete stream", elapsed, first
        payload = json.loads(done[0].split("data: ", 1)[1])
        if guest:
            if payload["conversation_id"] is not None:
                return "unexpected guest save", elapsed, first
            history.extend(({"role": "user", "text": question},
                            {"role": "assistant", "text": payload["reply"]}))
            return "completed", elapsed, first
        messages = store.get_conversation(user_id, chat_id)["messages"]
        if (payload["conversation_id"] != chat_id or len(messages) != 2 * (round_index + 1)
                or messages[-1]["text"] != payload["reply"]):
            return "storage mismatch", elapsed, first
        return "saved", elapsed, first

    print(f"{count} clients, capacity {settings.max_active}, context {settings.context_tokens}, {rounds} rounds")
    with TestClient(timed_app, base_url=origin) as client:
        chats = [[] if guest else make_chat(index) for index in range(count)]
        with ThreadPoolExecutor(max_workers=count) as pool:
            for round_index in range(rounds):
                calls = [pool.submit(ask, index, round_index, chat) for index, chat in enumerate(chats)]
                if model:
                    try:
                        if not model.full.wait(30):
                            raise RuntimeError("The requested jobs did not overlap.")
                        if count == settings.max_active:
                            extra = [] if guest else make_chat(count)
                            status, _, _ = ask(count, round_index, extra, synchronize=False)
                            if status != "HTTP 503":
                                raise RuntimeError(f"Expected 503 for an extra request, got {status}.")
                            print(f"Extra request while all {count} slots were occupied: HTTP 503")
                    finally:
                        model.release.set()
                results = [call.result() for call in calls]
                counts = Counter(status for status, _, _ in results)
                print(f"Round {round_index + 1}: {dict(counts)}", flush=True)
                success = "completed" if guest else "saved"
                if counts[success]:
                    finished = [elapsed for status, elapsed, _ in results if status == success]
                    first = [seconds for status, _, seconds in results if status == success]
                    print(f"  First text p95: {p95(first):.2f}s | "
                          f"Completion p95: {p95(finished):.2f}s | Longest: {max(finished):.2f}s",
                          flush=True)
                if counts[success] != count:
                    return False
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clients", type=int, default=5)
    parser.add_argument("--real", action="store_true")
    parser.add_argument("--context", type=int, help="Override the configured Qwen window for this test only")
    parser.add_argument("--guest", action="store_true")
    parser.add_argument("--rounds", type=int, default=1, help="Run repeated real-model bursts on the same chats")
    parser.add_argument("--question", action="append", help="Representative question; repeat to mix prompts")
    args = parser.parse_args()
    settings = Settings.from_env()
    if not 1 <= args.clients <= settings.max_active:
        parser.error(f"--clients must be 1 to {settings.max_active}; set SD1_MAX_ACTIVE up to {MAX_ACTIVE_REPLIES}.")
    if args.context is not None:
        if not 4096 <= args.context <= 262144:
            parser.error("--context must be 4096 to 262144 tokens.")
        settings = replace(settings, context_tokens=args.context)
    # Guest requests accept at most 100 complete turns of history.
    if not 1 <= args.rounds <= 100 or (args.rounds != 1 and not args.real):
        parser.error("--rounds must be 1 to 100 and can exceed 1 only with --real.")
    questions = args.question or [
        "Explain how a rainbow forms in five sentences.",
        "Explain what child custody and visitation mean in five sentences.",
        "Explain the difference between a misdemeanor and a felony in five sentences.",
    ]
    with tempfile.TemporaryDirectory() as directory:
        passed = run(Path(directory), settings, args.clients, args.real, args.guest, args.rounds, questions)
    raise SystemExit(0 if passed else 1)
