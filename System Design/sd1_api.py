import argparse
import errno
import json
import logging
import socket
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from time import perf_counter
from urllib.error import URLError

DEFAULT_MAX_ACTIVE = 30


def generate_quietly(profile, context):
    from sd1 import ollama_generator

    return ollama_generator(profile, context, display=False)


class ChatServer(ThreadingHTTPServer):
    allow_reuse_port = False
    request_queue_size = 100

    def __init__(self, address, router, max_active=DEFAULT_MAX_ACTIVE):
        super().__init__(address, ChatHandler)
        self.router = router
        self.max_active = max_active
        self.admission_lock = Lock()
        self.active_requests = 0
        self.active_conversations = set()

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.allow_reuse_address = False
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def admit(self, conversation_id):
        with self.admission_lock:
            if conversation_id in self.active_conversations:
                return 409, "This conversation already has an active turn."
            if self.active_requests >= self.max_active:
                return 503, "All request slots are occupied."
            self.active_requests += 1
            if conversation_id is not None:
                self.active_conversations.add(conversation_id)
            return None

    def release(self, conversation_id):
        with self.admission_lock:
            self.active_requests -= 1
            self.active_conversations.discard(conversation_id)


class ChatHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_json(404, {"error": "Unknown endpoint."})
            return
        body = Path(__file__).with_name("sd1_chat.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        streaming = self.path == "/v1/ask/stream"
        read_history = self.path == "/v1/conversations/read"
        if self.path != "/v1/ask" and not streaming and not read_history:
            self.send_json(404, {"error": "Unknown endpoint."})
            return

        from sd1 import PROFILES, ConversationConflict, answer_request, load_history, ollama_generator

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 64 * 1024:
                raise ValueError("Request body must be between 1 byte and 64 KB.")

            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Send a JSON object.")

            conversation_id = data.get("conversation_id")
            if conversation_id is not None and (
                not isinstance(conversation_id, str) or not conversation_id.strip()
            ):
                raise ValueError("Conversation ID must be nonempty text.")

            if read_history:
                if conversation_id is None:
                    raise ValueError("Provide a conversation ID.")
                messages = load_history(conversation_id)
                self.send_json(200, {
                    "messages": [{"role": role, "text": text} for role, text in messages],
                })
                return

            question = data.get("question")
            if not isinstance(question, str) or not question.strip():
                raise ValueError("Question must be nonempty text.")
        except ValueError as error:
            self.send_json(400, {"error": str(error)})
            return
        except sqlite3.OperationalError:
            self.send_json(503, {"error": "Conversation storage is temporarily unavailable."})
            return

        rejection = self.server.admit(conversation_id)
        if rejection is not None:
            status, message = rejection
            self.send_json(status, {"error": message})
            return

        stream_started = False

        def send_event(name, data):
            nonlocal stream_started
            if not stream_started:
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "close")
                self.end_headers()
                self.close_connection = True
                stream_started = True
            self.wfile.write(f"event: {name}\ndata: {json.dumps(data)}\n\n".encode("utf-8"))
            self.wfile.flush()

        def generate_stream(profile, context):
            name = next(name for name, config in PROFILES.items() if config is profile)
            started_at = perf_counter()
            first_chunk = True

            def forward_chunk(text):
                nonlocal first_chunk
                if first_chunk:
                    logging.getLogger(__name__).info(
                        "Ollama first text=%.0f ms profile=%s",
                        (perf_counter() - started_at) * 1000, name,
                    )
                    first_chunk = False
                send_event("chunk", {"profile": name, "text": text})

            return ollama_generator(
                profile, context, display=False,
                on_chunk=forward_chunk,
            )

        try:
            payload = answer_request(
                question,
                conversation_id,
                router=self.server.router,
                generator=generate_stream if streaming else generate_quietly,
                show_progress=False,
            )
            status = 200
        except ValueError as error:
            status, payload = 400, {"error": str(error)}
        except ConversationConflict as error:
            status, payload = 409, {"error": str(error)}
        except (URLError, TimeoutError):
            status, payload = 502, {"error": "Ollama did not return a reply."}
        except sqlite3.OperationalError as error:
            self.log_error("SQLite load or save failed: %s", error)
            status, payload = 503, {"error": "Conversation storage is temporarily unavailable."}
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return
        finally:
            self.server.release(conversation_id)

        try:
            if streaming and (stream_started or status == 200):
                send_event("done" if status == 200 else "error", payload)
            else:
                self.send_json(status, payload)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--max-active", type=int, choices=range(1, DEFAULT_MAX_ACTIVE + 1),
        default=DEFAULT_MAX_ACTIVE, metavar="CLIENTS",
    )
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(threadName)s %(message)s")
    project_dir = Path(__file__).resolve().parent.parent
    checkpoint = (
        project_dir
        / "results/laya_routing/c-20261115-finalist-02/final/final-inference"
    )

    try:
        server = ChatServer(("127.0.0.1", args.port), None, args.max_active)
    except OSError as error:
        if error.errno == errno.EADDRINUSE or getattr(error, "winerror", None) in (10013, 10048):
            raise SystemExit(
                f"Cannot listen on port {args.port}. Stop the server using that port or choose another with --port."
            ) from None
        raise

    with server:
        try:
            from sd1 import init_database, load_laya_router

            init_database()
            print("Loading Laya...", flush=True)
            server.router = load_laya_router(checkpoint)
        except (ImportError, OSError, RuntimeError) as error:
            cause = error
            while cause is not None:
                if getattr(cause, "winerror", None) == 1455:
                    raise SystemExit(
                        "Windows ran out of memory while loading Laya (error 1455). "
                        "Close other model processes or increase the Windows paging file, then retry."
                    ) from None
                cause = cause.__cause__ or cause.__context__
            raise

        print(
            f"Listening on http://127.0.0.1:{server.server_port} "
            f"({server.max_active} active requests)",
            flush=True,
        )
        server.serve_forever()


if __name__ == "__main__":
    main()
