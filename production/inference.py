"""Laya routing and streaming generation, independent of accounts and HTTP."""

import json
import sys
from urllib.error import URLError
from urllib.request import Request, urlopen

from .config import ROOT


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
CONTEXT_TOKENS = 4096
OUTPUT_TOKENS = 256


class InferenceError(RuntimeError):
    """The model pipeline could not complete this request."""


class LocalModels:
    def __init__(self, settings):
        sys.path.insert(0, str(ROOT / "System Design"))
        from sd1 import load_laya_router, tokenizer

        self.route = load_laya_router(settings.checkpoint)
        self.tokenizer = tokenizer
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
            if len(encoded["input_ids"]) > CONTEXT_TOKENS - OUTPUT_TOKENS - 64:
                return False
        return True

    def answer(self, history, question, emit):
        latest = ("user", question)
        try:
            route = self.route((*history, latest))
            profiles = ROUTES[route]
            context = (latest,)
            if not self.fits(context, profiles):
                raise InferenceError("Your question is too long for the model. Shorten it and try again.")
            for index in range(len(history) - 2, -1, -2):
                candidate = (*history[index:index + 2], *context)
                if not self.fits(candidate, profiles):
                    break
                context = candidate
        except (ValueError, KeyError, RuntimeError) as error:
            if isinstance(error, InferenceError):
                raise
            raise InferenceError("The question could not be routed. Please try again.") from error

        sections = []
        for profile in profiles:
            text = self.generate(profile, context, emit)
            sections.append({"profile": profile, "text": text})
        return route, sections

    def generate(self, profile, context, emit):
        payload = json.dumps({
            "model": self.model_id,
            "messages": self.messages(profile, context),
            "stream": True,
            "think": False,
            "options": {"num_ctx": CONTEXT_TOKENS, "num_predict": OUTPUT_TOKENS},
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
