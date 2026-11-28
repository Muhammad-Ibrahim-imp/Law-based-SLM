"""Laya routing and streaming generation, independent of accounts and HTTP."""

import json
import sys
from concurrent.futures import Future, TimeoutError
from queue import Empty, Full, Queue
from threading import Thread
from time import monotonic
from urllib.error import URLError
from urllib.request import Request, urlopen

ROLE_PROMPTS = {
    "family": "Explain family law in plain English.",
    "criminal": "Explain criminal law in plain English.",
    "general": "Answer general questions in plain English.",
}
ROUTES = {
    "Family Law": ("family",),
    "Criminal Law": ("criminal",),
    "Both": ("family", "criminal"),
    "None": ("general",),
}
SHARED_PROMPT = (
    "Give general information. Laws vary by place. Ask for a jurisdiction when it matters. "
    "State uncertainty and do not invent sources, citations, or facts. "
    "Do not claim to be a lawyer or to have checked external sources."
)
OUTPUT_TOKENS = 256


class InferenceError(RuntimeError):
    """The model pipeline could not complete this request."""


class RoutingBatcher:
    """Collect independent states and return each caller's own classification."""

    def __init__(self, classify, capacity):
        self.classify = classify
        self.queue = Queue(maxsize=capacity)
        self.worker = Thread(target=self._run, name="laya-routing", daemon=True)
        self.worker.start()

    def submit(self, state):
        result = Future()
        try:
            self.queue.put_nowait((state, result))
        except Full:
            raise InferenceError("Routing is busy. Try again shortly.") from None
        try:
            return result.result(timeout=120)
        except TimeoutError:
            result.cancel()
            raise InferenceError("Routing took too long. Try again.") from None

    def _run(self):
        while (first := self.queue.get()) is not None:
            batch = [first]
            deadline = monotonic() + .02
            stopping = False
            while len(batch) < 30:
                try:
                    entry = self.queue.get(timeout=max(0, deadline - monotonic()))
                except Empty:
                    break
                if entry is None:
                    stopping = True
                    break
                batch.append(entry)
            ready = [(state, result) for state, result in batch if result.set_running_or_notify_cancel()]
            if ready:
                try:
                    labels = self.classify([state for state, _ in ready])
                    if len(labels) != len(ready):
                        raise ValueError("Laya returned the wrong number of labels.")
                except Exception:
                    for _, result in ready:
                        result.set_exception(InferenceError("Could not route the question. Try again."))
                else:
                    for (_, result), label in zip(ready, labels):
                        result.set_result(label)
            if stopping:
                return

    def close(self):
        self.queue.put(None)
        self.worker.join()


class LocalModels:
    def __init__(self, settings):
        runtime = settings.artifacts / "laya_routing/c-20261115-finalist-02/runtime/3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
        sys.path.insert(0, str(runtime))
        import torch
        from transformers import AutoTokenizer
        from laya.train import encode_state
        from scripts.run_laya_router import Router

        torch.set_num_threads(2)
        router = Router(settings.checkpoint, "cpu", low_memory=True)
        encoder_limit = router.model.encoder.config.max_position_embeddings
        length = min(settings.routing_tokens, encoder_limit)
        router.lengths = (length, router.lengths[1])
        self.routing_room = length - router.head_size
        self.encode_route = lambda text, limit: encode_state(router.tokenizer, text, limit)
        self.tokenizer = AutoTokenizer.from_pretrained(settings.artifacts / "qwen-demo")
        self.router = RoutingBatcher(router.route_states, settings.max_active)
        self.context_tokens = settings.context_tokens
        self.origin = settings.ollama_origin
        self.model_id = settings.model_id

    def messages(self, profile, context):
        return [{"role": "system", "content": f"{ROLE_PROMPTS[profile]} {SHARED_PROMPT}"}] + [
            {"role": role, "content": text} for role, text in context
        ]

    def fits(self, context, profiles):
        for profile in profiles:
            encoded = self.tokenizer.apply_chat_template(
                self.messages(profile, context), tokenize=True, return_dict=True,
                add_generation_prompt=True, enable_thinking=False,
            )
            if len(encoded["input_ids"]) > self.context_tokens - OUTPUT_TOKENS - 64:
                return False
        return True

    def answer(self, history, question, emit):
        latest = ("user", question)
        try:
            route = self.router.submit(self.routing_state(history, question))
            profiles = ROUTES[route]
            context = (latest,)
            if not self.fits(context, profiles):
                raise InferenceError("Your question is too long for the model. Shorten it and try again.")
            total = len(history) // 2
            low, high = 0, min(1, total)
            while high and self.fits((*history[-2 * high:], latest), profiles):
                context = (*history[-2 * high:], latest)
                low = high
                if high == total:
                    break
                high = min(2 * high, total)
            while low + 1 < high:
                turns = (low + high + 1) // 2
                candidate = (*history[-2 * turns:], latest)
                if self.fits(candidate, profiles):
                    context = candidate
                    low = turns
                else:
                    high = turns
        except (ValueError, KeyError, RuntimeError) as error:
            if isinstance(error, InferenceError):
                raise
            raise InferenceError("The question could not be routed. Please try again.") from error

        sections = []
        for profile in profiles:
            text = self.generate(profile, context, emit)
            sections.append({"profile": profile, "text": text})
        return route, sections

    def routing_state(self, history, question):
        latest = self.encode_route(f"user: {question}", self.routing_room + 1)
        if len(latest) > self.routing_room:
            # Encode the end independently so the decisive final words survive truncation.
            tail = self.encode_route(question, len(question.encode("utf-8")) + 1)
            half = self.routing_room // 2
            return latest[:half] + tail[-(self.routing_room - half):]
        prior = []
        remaining = self.routing_room - len(latest)
        for index in range(len(history) - 2, -1, -2):
            pair = history[index:index + 2]
            encoded = self.encode_route("".join(f"{role}: {text}\n" for role, text in pair), remaining + 1)
            if len(encoded) > remaining:
                break
            prior.append(encoded)
            remaining -= len(encoded)
        return [token for turn in reversed(prior) for token in turn] + latest

    def close(self):
        self.router.close()

    def generate(self, profile, context, emit):
        payload = json.dumps({
            "model": self.model_id,
            "messages": self.messages(profile, context),
            "stream": True,
            "think": False,
            "options": {"num_ctx": self.context_tokens, "num_predict": OUTPUT_TOKENS},
        }).encode()
        request = Request(
            self.origin + "/api/chat", data=payload,
            headers={"Content-Type": "application/json"}, method="POST",
        )
        chunks = []
        try:
            with urlopen(request, timeout=120) as response:
                for line in response:
                    if not line.strip():
                        continue
                    event = json.loads(line)
                    if event.get("error"):
                        break
                    text = event.get("message", {}).get("content", "")
                    if text:
                        chunks.append(text)
                        emit("chunk", {"profile": profile, "text": text})
                    if event.get("done") and chunks:
                        reply = "".join(chunks).strip()
                        if reply:
                            return reply
        except (URLError, OSError, ValueError, AttributeError, TypeError) as error:
            raise InferenceError("The generation service could not complete the reply.") from error
        raise InferenceError("The generation service returned an incomplete reply.")
