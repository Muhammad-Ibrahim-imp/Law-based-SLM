"""Small request limits and response headers for the public HTTP boundary."""

from collections import deque
from threading import Lock
from time import monotonic

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse

MAX_BODY_BYTES = 5 * 1024 * 1024
SMALL_BODY_BYTES = 24 * 1024
RATE_PER_MINUTE = {"password": 30, "auth": 90, "api": 180}


class HTTPGuard:
    def __init__(self, app, *, tls):
        self.app = app
        self.tls = tls
        self.lock = Lock()
        self.attempts = {}

    def check_rate(self, address, group):
        now = monotonic()
        key = (address, group)
        with self.lock:
            if key not in self.attempts and len(self.attempts) >= 4096:
                self.attempts = {
                    bucket: entries for bucket, entries in self.attempts.items()
                    if entries[-1] > now - 60
                }
                if len(self.attempts) >= 4096:
                    return False
            entries = self.attempts.setdefault(key, deque())
            while entries and entries[0] <= now - 60:
                entries.popleft()
            if len(entries) >= RATE_PER_MINUTE[group]:
                return False
            entries.append(now)
            return True

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def secure_send(message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["Content-Security-Policy"] = (
                    "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
                )
                headers["X-Content-Type-Options"] = "nosniff"
                headers["Referrer-Policy"] = "no-referrer"
                headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
                headers["Cache-Control"] = "no-store"
                if self.tls:
                    headers["Strict-Transport-Security"] = "max-age=31536000"
            await send(message)

        async def reject(status, message):
            headers = {"Retry-After": "60"} if status == 429 else None
            response = JSONResponse({"detail": message}, status_code=status, headers=headers)
            await response(scope, receive, secure_send)

        method = scope["method"]
        path = scope["path"]
        group = None
        if path in {"/auth/signup", "/auth/signin"}:
            group = "password"
        elif path.startswith("/auth/"):
            group = "auth"
        elif path.startswith("/api/"):
            group = "api"
        if group is not None:
            address = (scope.get("client") or ("unknown",))[0]
            if not self.check_rate(address, group):
                await reject(429, "Too many requests. Try again in a minute.")
                return
        if method in {"POST", "PUT", "PATCH"}:
            content_types = Headers(scope=scope)
            if path.startswith("/api/") and content_types.get("content-type", "").split(";")[0].lower() != "application/json":
                await reject(415, "Send application/json.")
                return
            limit = MAX_BODY_BYTES if path.endswith("/messages") else SMALL_BODY_BYTES
            body = bytearray()
            while True:
                message = await receive()
                if message["type"] == "http.disconnect":
                    return
                body.extend(message.get("body", b""))
                if len(body) > limit:
                    await reject(413, "Request body is too large.")
                    return
                if not message.get("more_body", False):
                    break
            original_receive = receive
            sent = False

            async def receive():
                nonlocal sent
                if not sent:
                    sent = True
                    return {"type": "http.request", "body": bytes(body), "more_body": False}
                return await original_receive()

        await self.app(scope, receive, secure_send)
