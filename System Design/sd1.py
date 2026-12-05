import argparse
import json
import os
import re
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier, Lock
from time import perf_counter
from urllib.error import URLError
from urllib.request import Request, urlopen
from uuid import uuid4

from transformers import AutoTokenizer


VALID_ROUTES = {"Family Law", "Criminal Law", "Both", "None"}
CONTEXT_TOKENS = 4096
REPLY_TOKENS = 256
PROFILES = {
    "family": {"model_id": "qwen3.5:0.8b", "role_prompt": "Explain family law in plain language."},
    "criminal": {"model_id": "qwen3.5:0.8b", "role_prompt": "Explain criminal law in plain language."},
    "general": {"model_id": "qwen3.5:0.8b", "role_prompt": "Answer general qustions in plain language."}
}

def select_profiles(route):
    if route == "Family Law":
        return ["family"]
    if route == "Criminal Law":
        return ["criminal"]
    if route == "Both":
        return ["family","criminal"]
    if route == "None":
        return ["general"]
    raise ValueError(f"Unknown route: {route}")

DB_PATH = Path(__file__).with_name("sd1_conversations.sqlite3")
DB_BUSY_TIMEOUT = 5.0


class ConversationConflict(RuntimeError):
    """Another request saved a turn before this reply could be committed."""


def init_database():
    with closing(sqlite3.connect(DB_PATH, timeout=DB_BUSY_TIMEOUT)) as db, db:
        db.execute("PRAGMA journal_mode = WAL").fetchone()
        db.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                history_json TEXT NOT NULL
            )
        """)


def _load_history_snapshot(conversation_id):
    with closing(sqlite3.connect(DB_PATH, timeout=DB_BUSY_TIMEOUT)) as db:
        row = db.execute(
            "SELECT history_json FROM conversations WHERE id = ?",
            (conversation_id,),
        ).fetchone()

    if row is None:
        raise ValueError("Unknown conversation ID.")

    history_json = row[0]
    history = tuple((role, text) for role, text in json.loads(history_json))
    return history, history_json


def load_history(conversation_id):
    history, _ = _load_history_snapshot(conversation_id)
    return history


def save_history(conversation_id, history, *, previous_history_json):
    history_json = json.dumps(history)
    with closing(sqlite3.connect(DB_PATH, timeout=DB_BUSY_TIMEOUT)) as db, db:
        if previous_history_json is None:
            result = db.execute(
                """INSERT INTO conversations (id, history_json) VALUES (?, ?)
                   ON CONFLICT(id) DO NOTHING""",
                (conversation_id, history_json),
            )
        else:
            # Compare and update in one statement so a second process cannot
            # overwrite a turn committed during generation.
            result = db.execute(
                """UPDATE conversations SET history_json = ?
                   WHERE id = ? AND history_json = ?""",
                (history_json, conversation_id, previous_history_json),
            )
        if result.rowcount != 1:
            raise ConversationConflict("The conversation changed. Send the message again.")

def build_context(history, question, *, fits):
    context = (*history, ("user", question))

    while not fits(context):
        if len(context) == 1:
            raise ValueError("The latest question exceeds the context budget.")
        context = context[2:]

    return context

def answer_request(question, conversation_id=None, *, router, generator, show_progress=True):
    question = question.strip()
    if not question:
        raise ValueError("Question cannot be empty.")

    if conversation_id is None:
        conversation_id = uuid4().hex
        history = ()
        previous_history_json = None
    else:
        history, previous_history_json = _load_history_snapshot(conversation_id)

    # Qwen profiles share a snapshot. Laya can select relevant older turns.
    context = build_context(history, question, fits=fits_qwen_context)
    route = router((*history, ("user", question)))
    if route not in VALID_ROUTES:
        raise ValueError(f"Unknown route: {route!r}")

    sections = []
    if show_progress:
        context_tokens = max(
            count_input_tokens(PROFILES[name], context) for name in select_profiles(route)
        )
        print(
            f"Stored messages: {len(history)} | Messages sent to models: {len(context)}"
            f" | Estimated input tokens: {context_tokens}"
        )
        print(f"Route: {route}")

    for profile_name in select_profiles(route):
        if show_progress:
            print(f"\n{profile_name}: ", end="", flush=True)
        text = generator(PROFILES[profile_name], context)
        sections.append({"profile": profile_name, "text": text})

    reply = "\n\n".join(
        f"{section['profile']}: {section['text']}" for section in sections
    )

    # Save the turn after all selected profiles have answered.
    full_history = (*history, ("user", question), ("assistant", reply))
    save_history(conversation_id, full_history, previous_history_json=previous_history_json)

    return {
        "conversation_id": conversation_id,
        "route": route,
        "sections": sections,
        "reply": reply,
    }


def ollama_generator(profile, context, *, display=True, on_chunk=None):
    messages = make_messages(profile, context)

    payload = {
        "model": profile["model_id"],
        "messages": messages,
        "stream": True,
        "think": False,
        "options": {
            "num_ctx": CONTEXT_TOKENS,
            "num_predict": REPLY_TOKENS,
        },
    }

    ollama_port = int(os.environ.get("SD1_OLLAMA_PORT", "11434"))
    request = Request(
        f"http://127.0.0.1:{ollama_port}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    chunks = []

    with urlopen(request, timeout=120) as response:
        for line in response:
            if not line.strip():
                continue

            event = json.loads(line)

            if event.get("error"):
                raise ValueError(f"Ollama error: {event['error']}")

            text = event.get("message", {}).get("content", "")
            if text:
                chunks.append(text)
                if on_chunk is not None:
                    on_chunk(text)
                elif display:
                    print(text, end="", flush=True)

            if event.get("done"):
                if display and on_chunk is None:
                    print()
                return "".join(chunks).strip()

    raise ValueError("Ollama closed the stream before completing the reply.")

project_dir = Path(__file__).resolve().parent.parent
tokenizer = AutoTokenizer.from_pretrained(project_dir / "results" / "qwen-demo")


def make_messages(profile, context):
    return [{"role": "system", "content": profile["role_prompt"]}] + [
        {"role": role, "content": text} for role, text in context
    ]


def count_input_tokens(profile, context):
    encoded = tokenizer.apply_chat_template(
        make_messages(profile, context),
        tokenize=True,
        add_generation_prompt=True,
        enable_thinking=False,
        return_dict=True,
    )
    return len(encoded["input_ids"])


def fits_qwen_context(context):
    # Allow some room for differences between the two chat templates.
    input_budget = CONTEXT_TOKENS - REPLY_TOKENS - 64
    return all(count_input_tokens(profile, context) <= input_budget for profile in PROFILES.values())


_ROUTING_STOP_WORDS = set(
    "a an and are as at about be by can could did do does for from had has have how "
    "explain i in is it me my of on or please should simply tell than that the their them there "
    "they this those to us was were what when where which who why will with would you your".split()
)


def build_routing_prompt(history, question, fits):
    latest = f"user: {question}"
    if not history or not fits(latest):
        return latest

    def topic_words(text):
        return set(re.findall(r"[^\W_]{2,}", text.casefold())) - _ROUTING_STOP_WORDS

    query_words = topic_words(question)
    turns = list(zip(history[::2], history[1::2]))
    ranked = sorted(
        enumerate(turns),
        key=lambda item: (
            len(query_words & topic_words(" ".join(text for _, text in item[1]))),
            item[0],
        ),
        reverse=True,
    )
    selected = {}
    prompt = latest
    for index, turn in ranked:
        for messages in (turn, turn[:1]):
            text = "\n".join(f"{role}: {message}" for role, message in messages)
            candidate = {**selected, index: text}
            ordered = [candidate[key] for key in sorted(candidate)]
            attempt = "\n".join([*ordered, latest])
            if fits(attempt):
                selected = candidate
                prompt = attempt
                break
    return prompt


def load_laya_router(checkpoint):
    run = project_dir / "results/laya_routing/c-20261115-finalist-02"
    runtime = run / "runtime/3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
    sys.path[:0] = [str(runtime), str(project_dir)]

    import torch
    from laya.train import encode_state
    from scripts.run_laya_router import Router, decisions

    torch.set_num_threads(2)
    model = Router(checkpoint, "cpu", low_memory=True)
    lock = Lock()

    def route(context):
        with lock:
            limit = model.lengths[0]
            prompt = build_routing_prompt(
                context[:-1], context[-1][1],
                lambda text: len(encode_state(model.tokenizer, text, limit + 1)) <= limit,
            )
            return decisions(model.logits([prompt]) / model.temperature)[0]["route"]

    return route

def main(router):
    conversation_id = (
    input("Conversation ID to resume (Enter for new): ").strip() or None
    )

    while True:
        question = input("\nYou (/new or /quit): ").strip()

        if question == "/quit":
            break
        if question == "/new":
            conversation_id = None
            print("Next message starts a new conversation.")
            continue
        if not question:
            continue

        try:
            result = answer_request(
                question,
                conversation_id,
                router=router,
                generator=ollama_generator,
            )
        except (ValueError, ConversationConflict, URLError, TimeoutError, sqlite3.Error) as error:
            print(f"Could not complete the turn: {error}")
            continue

        conversation_id = result["conversation_id"]
        print(f"Conversation ID: {conversation_id}")


def simulate_requests(client_count, router):
    start_together = Barrier(client_count)

    def generate_quietly(profile, context):
        return ollama_generator(profile, context, display=False)

    def send_request(client_number):
        start_together.wait()
        started = perf_counter()
        try:
            result = answer_request(
                "List three things to bring to a meeting. Keep it brief.",
                router=router,
                generator=generate_quietly,
                show_progress=False,
            )
        except (ValueError, ConversationConflict, URLError, TimeoutError, sqlite3.Error) as error:
            return False, f"Client {client_number}: failed after {perf_counter() - started:.2f}s ({error})"
        elapsed = perf_counter() - started
        return True, f"Client {client_number}: {elapsed:.2f}s | {result['route']} | {result['conversation_id']}"

    with ThreadPoolExecutor(max_workers=client_count) as pool:
        results = list(pool.map(send_request, range(1, client_count + 1)))

    for success, summary in results:
        print(summary)
    completed = sum(success for success, _ in results)
    print(f"Completed {completed}/{client_count} requests.")
    return completed == client_count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--list-conversations", action="store_true")
    modes.add_argument("--simulate", type=int, choices=range(1, 11), metavar="CLIENTS")
    parser.add_argument("--laya-checkpoint", type=Path, default=project_dir /
                        "results/laya_routing/c-20261115-finalist-02/final/final-inference")
    args = parser.parse_args()

    init_database()
    if args.list_conversations:
        with closing(sqlite3.connect(DB_PATH)) as db:
            for conversation_id, history_json in db.execute(
                "SELECT id, history_json FROM conversations ORDER BY id"
            ):
                messages = json.loads(history_json)
                print(f"{conversation_id}: {len(messages)} messages")
    else:
        router = load_laya_router(args.laya_checkpoint)
        if args.simulate is not None:
            if not simulate_requests(args.simulate, router):
                raise SystemExit(1)
        else:
            main(router)
