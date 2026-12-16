"""Ollama chat adapter shared by direct and source-grounded responses."""

import json
from urllib.request import Request

CONTEXT_TOKENS = 4096
OUTPUT_TOKENS = 512


def payload(model, messages):
    return json.dumps({
        "model": model,
        "messages": messages,
        "stream": True,
        "think": False,
        "options": {"num_ctx": CONTEXT_TOKENS, "num_predict": OUTPUT_TOKENS},
    }).encode()


def stream(origin, body, opener):
    request = Request(origin + "/api/chat", data=body,
                      headers={"Content-Type": "application/json"}, method="POST")
    with opener(request, timeout=120) as response:
        for line in response:
            if not line.strip():
                continue
            event = json.loads(line)
            if event.get("error"):
                return
            yield event.get("message", {}).get("content", ""), event.get("done"), event.get("done_reason")
            if event.get("done"):
                return
