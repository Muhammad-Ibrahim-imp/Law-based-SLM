"""Single-process HTTP inference service with shared conversation history."""

import argparse
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
from secrets import token_urlsafe
from threading import BoundedSemaphore, Lock
from time import perf_counter
from uuid import uuid4
from urllib.request import Request, urlopen


LOGGER = logging.getLogger(__name__)
PROFILE_IDS = {"Family Law": "family", "Criminal Law": "criminal", "General": "general"}
DEMO_PROMPTS = {
    "Family Law": "Explain family law concepts generally. Focus on the family law part of the question.",
    "Criminal Law": "Explain criminal law concepts generally. Focus on the criminal law part of the question.",
    "General": "Answer general questions plainly. For legal questions outside family or criminal law, explain the app's scope.",
}


def qwen_profiles(model_path, device):
    from transformers import AutoModelForImageTextToText, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForImageTextToText.from_pretrained(model_path, dtype="auto").to(device).eval()

    def profile(system_prompt):
        def answer(context):
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend({"role": role, "content": message} for role, message in context)
            inputs = tokenizer.apply_chat_template(
                messages, enable_thinking=False, add_generation_prompt=True,
                tokenize=True, return_dict=True, return_tensors="pt",
            ).to(device)
            output = model.generate(**inputs, max_new_tokens=128, do_sample=False)
            tokens = output[0, inputs["input_ids"].shape[1]:]
            return tokenizer.decode(tokens, skip_special_tokens=True).strip()

        return answer

    return {domain: profile(prompt) for domain, prompt in DEMO_PROMPTS.items()}


def ollama_profiles(model):
    def profile(system_prompt):
        def answer(context):
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend({"role": role, "content": message} for role, message in context)
            body = json.dumps({
                "model": model,
                "messages": messages,
                "stream": False,
                "think": False,
                "options": {"num_predict": 128, "temperature": 0},
            }).encode()
            request = Request(
                "http://127.0.0.1:11434/api/chat",
                data=body,
                headers={"Content-Type": "application/json"},
            )
            with urlopen(request, timeout=120) as response:
                return json.load(response)["message"]["content"].strip()

        return answer

    return {domain: profile(prompt) for domain, prompt in DEMO_PROMPTS.items()}



class ConversationService:
    def __init__(self, route, specialists, context_fits=None, max_in_flight=1):
        self.route = route
        self.context_fits = context_fits
        self.specialists = specialists
        self.sessions = OrderedDict()
        self.slots = BoundedSemaphore(max_in_flight)
        self.router_lock = Lock()
        self.session_lock = Lock()
        self.active_sessions = set()

    def ask(self, question, conversation_id=None):
        with self.session_lock:
            if conversation_id in self.active_sessions:
                return 409, {"error": "A turn is already running for this conversation"}
            if conversation_id is not None and conversation_id not in self.sessions:
                return 404, {"error": "Conversation unavailable"}
            if not self.slots.acquire(blocking=False):
                return 503, {"error": "Inference capacity is full"}
            conversation_id = conversation_id or token_urlsafe(32)
            history = self.sessions.get(conversation_id, ())
            self.active_sessions.add(conversation_id)
        try:
            return self._answer(question, conversation_id, history)
        finally:
            with self.session_lock:
                self.active_sessions.remove(conversation_id)
                self.slots.release()

    def _answer(self, question, conversation_id, history):
        context = (*history, ("user", question))
        if self.context_fits is not None:
            while not self.context_fits(context):
                if len(context) == 1:
                    return 422, {"error": "Question exceeds the router's token limit"}
                context = context[2:]
        request_id = uuid4().hex
        started = perf_counter()
        LOGGER.info("request=%s routing started", request_id)
        with self.router_lock:
            route = self.route(context)
        LOGGER.info("request=%s route=%s routing_ms=%.0f",
                    request_id, route, (perf_counter() - started) * 1000)
        domains = {
            "Family Law": ("Family Law",),
            "Criminal Law": ("Criminal Law",),
            "Both": ("Family Law", "Criminal Law"),
            "None": ("General",) if "General" in self.specialists else (),
        }[route]
        answers = {}
        profiles = []
        for domain in domains:
            started = perf_counter()
            profile_id = PROFILE_IDS[domain]
            try:
                answers[domain] = self.specialists[domain](context)
            except Exception:
                LOGGER.error("request=%s route=%s profile=%s status=failed", request_id, route, profile_id)
                return 500, {"error": "Inference failed", "request_id": request_id}
            profiles.append(profile_id)
            LOGGER.info("request=%s route=%s profile=%s latency_ms=%.0f",
                        request_id, route, profile_id, (perf_counter() - started) * 1000)
        reply = "\n".join(f"{domain}: {answer}" for domain, answer in answers.items())
        if not domains:
            reply = "This question is outside the supported legal domains."
        with self.session_lock:
            self.sessions[conversation_id] = (*context, ("assistant", reply))[-8:]
            self.sessions.move_to_end(conversation_id)
            if len(self.sessions) > 256:
                oldest = next(key for key in self.sessions if key not in self.active_sessions)
                del self.sessions[oldest]
        return 200, {
            "conversation_id": conversation_id,
            "route": route,
            "request_id": request_id,
            "profiles": profiles,
            "answers": answers,
            "reply": reply,
        }


def render_context(context):
    return "\n".join(f"{role}: {message}" for role, message in context)


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(5)
        super().setup()

    def send_json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/v1/ask":
            self.send_json(404, {"error": "Unknown endpoint"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16384:
                self.send_json(400, {"error": "Invalid body length"})
                return
            data = json.loads(self.rfile.read(length))
            question = data["question"]
            conversation_id = data.get("conversation_id")
            if not isinstance(question, str) or not 0 < len(question.strip()) <= 2000:
                raise ValueError
            if conversation_id is not None and (
                not isinstance(conversation_id, str) or len(conversation_id) != 43
            ):
                raise ValueError
        except (ValueError, KeyError, TypeError):
            self.send_json(400, {"error": "Invalid question or conversation ID"})
            return
        try:
            status, payload = self.server.service.ask(question.strip(), conversation_id)
        except Exception:
            self.send_json(500, {"error": "Inference failed"})
            return
        self.send_json(status, payload)

    def log_message(self, format, *args):
        # Request lines can contain user-supplied query strings.
        pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--router", required=True)
    parser.add_argument("--family", nargs=2, metavar=("CONFIG", "CHECKPOINT"))
    parser.add_argument("--criminal", nargs=2, metavar=("CONFIG", "CHECKPOINT"))
    parser.add_argument("--demo-qwen", metavar="MODEL", help="Qwen3.5-0.8B model ID or local directory")
    parser.add_argument("--ollama-model", metavar="MODEL", help="Model installed in local Ollama")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.demo_qwen or args.ollama_model:
        if (args.demo_qwen and args.ollama_model) or args.family or args.criminal:
            parser.error("choose one backend: --ollama-model, --demo-qwen, or both specialist checkpoints")
    elif not (args.family and args.criminal):
        parser.error("provide --ollama-model, --demo-qwen, or both specialist checkpoints")
    logging.basicConfig(level=logging.INFO)

    import torch

    from laya.train import encode_state

    from common.interfaces import GenerationConfig
    from generation.load import load_trained_model
    from scripts.chat import _continue
    from scripts.run_laya_router import Router, decisions
    from tokenizer import load_smollm2_tokenizer

    device = torch.device(args.device)
    if device.type == "cpu":
        torch.set_num_threads(2)
    router = Router(args.router, device)

    def route(context):
        scores = router.logits([render_context(context)]) / router.temperature
        return decisions(scores)[0]["route"]

    def specialist(paths):
        model = load_trained_model(*paths, device)

        def answer(context):
            prompt = render_context(context) + "\nassistant:"
            tokens = tokenizer.encode(prompt, add_special_tokens=True)
            _, reply = _continue(model, tokenizer, tokens, generation, None, device)
            return reply.strip()

        return answer

    if args.ollama_model:
        specialists = ollama_profiles(args.ollama_model)
    elif args.demo_qwen:
        specialists = qwen_profiles(args.demo_qwen, device)
    else:
        tokenizer = load_smollm2_tokenizer()
        generation = GenerationConfig(max_new_tokens=128, temperature=0.0)
        specialists = {
            "Family Law": specialist(args.family),
            "Criminal Law": specialist(args.criminal),
        }
    def context_fits(context):
        limit = router.lengths[0]
        return len(encode_state(router.tokenizer, render_context(context), limit + 1)) <= limit

    service = ConversationService(
        route, specialists, context_fits, max_in_flight=5 if args.ollama_model else 1,
    )
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.service = service
        print(f"Listening on http://127.0.0.1:{args.port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
