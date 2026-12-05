"""HTTP application for saved and guest legal chat."""

import asyncio
import json
import logging
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path
from queue import Empty
from time import monotonic
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, StreamingResponse
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.staticfiles import StaticFiles

from .auth import clear_session_cookie, create_auth_router, current_user, require_same_origin
from .config import Settings
from .http_guard import HTTPGuard
from .inference import LocalModels
from .jobs import AdmissionError, ReplyPool
from .storage import DEFAULT_CHAT_TITLE, StorageLimit, Store

STATIC = Path(__file__).with_name("static")
LOG = logging.getLogger(__name__)
MAX_GUEST_HISTORY_BYTES = 8192
STATES = {"AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"}


def validate_jurisdiction(state, secondary_state=None):
    if state not in STATES:
        raise HTTPException(422, "Choose a valid U.S. state.")
    if secondary_state is not None and (secondary_state not in STATES or secondary_state == state):
        raise HTTPException(422, "Choose a different valid secondary state.")


class NewChat(BaseModel):
    title: str | None = Field(default=None, max_length=100)
    state: str | None = Field(default=None, min_length=2, max_length=2)
    secondary_state: str | None = Field(default=None, min_length=2, max_length=2)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=8000)


class GuestMessage(BaseModel):
    role: Literal["user", "assistant"]
    text: str = Field(min_length=1, max_length=8000)


class GuestQuestion(Question):
    state: str = Field(min_length=2, max_length=2)
    secondary_state: str | None = Field(default=None, min_length=2, max_length=2)
    history: list[GuestMessage] = Field(default_factory=list, max_length=12)


def clean_question(question):
    question = question.strip()
    if not question:
        raise HTTPException(422, "Enter a question.")
    try:
        question.encode("utf-8")
    except UnicodeError:
        raise HTTPException(422, "Enter valid Unicode text.") from None
    return question


def guest_history(messages):
    expected = ("user", "assistant") * (len(messages) // 2)
    if tuple(item.role for item in messages) != expected or any(not item.text.strip() for item in messages):
        raise HTTPException(422, "Guest history must contain complete turns in order.")
    try:
        size = sum(len(item.text.encode("utf-8")) for item in messages)
    except UnicodeError:
        raise HTTPException(422, "Guest history must contain valid Unicode text.") from None
    if size > MAX_GUEST_HISTORY_BYTES:
        raise HTTPException(422, "Guest history is too large. Start a new guest chat.")
    return tuple((item.role, item.text) for item in messages)


def stream_reply(submit, *args):
    try:
        job = submit(*args)
    except AdmissionError as error:
        headers = {"Retry-After": "3"} if error.status in {429, 503} else None
        raise HTTPException(error.status, str(error), headers=headers) from None

    async def events():
        next_heartbeat = monotonic() + 15
        try:
            yield ": connected\n\n"
            while True:
                try:
                    name, payload = job.events.get_nowait()
                except Empty:
                    if job.finished.is_set():
                        if job.events.empty():
                            break
                        continue
                    if monotonic() >= next_heartbeat:
                        yield ": waiting\n\n"
                        next_heartbeat = monotonic() + 15
                    await asyncio.sleep(0.03)
                    continue
                yield f"event: {name}\ndata: {json.dumps(payload)}\n\n"
                if name in {"done", "error"}:
                    break
        finally:
            job.cancelled.set()

    return StreamingResponse(
        events(), media_type="text/event-stream",
        headers={"X-Accel-Buffering": "no", "Cache-Control": "no-store"},
    )


def create_app(settings=None, *, store=None, models=None):
    settings = settings or Settings.from_env()
    store = store or Store(settings.database)

    @asynccontextmanager
    async def lifespan(app):
        await asyncio.to_thread(store.initialize)
        engine = models if models is not None else await asyncio.to_thread(LocalModels, settings)
        app.state.replies = ReplyPool(settings, store, engine)
        try:
            yield
        finally:
            await asyncio.to_thread(app.state.replies.close)

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=[urlsplit(settings.public_origin).hostname], www_redirect=False,
    )
    app.add_middleware(HTTPGuard, tls=settings.secure_cookies)
    app.include_router(create_auth_router(settings, store))

    def signed_in(request: Request):
        user = current_user(request, store)
        if user is None:
            raise HTTPException(401, "Sign in to access your saved chats.")
        return user

    def edit_user(request: Request, user=Depends(signed_in)):
        require_same_origin(request, settings)
        return user

    def owned_conversation(user_id, conversation_id):
        result = store.get_conversation(user_id, conversation_id.hex)
        if result is None:
            raise HTTPException(404, "Chat not found.")
        return result

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, error):
        return JSONResponse({"detail": "The request contains missing or invalid fields."}, status_code=422)

    @app.exception_handler(sqlite3.Error)
    async def storage_error(request, error):
        LOG.error("Storage operation failed (%s).", type(error).__name__)
        return JSONResponse({"detail": "Chat storage is temporarily unavailable."}, status_code=503)

    @app.exception_handler(StorageLimit)
    async def storage_limit(request, error):
        return JSONResponse({"detail": str(error)}, status_code=409)

    @app.get("/")
    def home(auth: str | None = None):
        if auth == "failed":
            return RedirectResponse("/chat?auth=failed", status_code=303)
        return FileResponse(STATIC / "home.html")

    @app.get("/chat")
    def chat_page():
        return FileResponse(STATIC / "index.html")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/me")
    def me(user=Depends(signed_in)):
        return user

    @app.get("/api/features")
    def features():
        return {"google_sign_in": settings.google_sign_in}

    @app.get("/api/coverage/{state}")
    def coverage(state: str):
        validate_jurisdiction(state.upper())
        report = settings.coverage_report
        try:
            data = json.loads(report.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {"state": state.upper(), "layers": [], "available": False}
        rows = [row for row in data.get("states", []) if row.get("state") == state.upper()]
        return {"state": state.upper(), "layers": rows, "available": bool(rows)}

    @app.post("/api/guest/messages")
    def guest_message(data: GuestQuestion, request: Request):
        require_same_origin(request, settings)
        question = clean_question(data.question)
        history = guest_history(data.history)
        validate_jurisdiction(data.state, data.secondary_state)
        address = request.client.host if request.client else "unknown"
        return stream_reply(app.state.replies.submit_guest, address, history, question,
                            data.state, data.secondary_state)

    @app.get("/api/conversations")
    def list_chats(user=Depends(signed_in)):
        return {"conversations": store.list_conversations(user["id"])}

    @app.post("/api/conversations", status_code=201)
    def new_chat(data: NewChat, user=Depends(edit_user)):
        if data.state is not None:
            validate_jurisdiction(data.state, data.secondary_state)
        elif data.secondary_state is not None:
            raise HTTPException(422, "Choose the primary state before adding a secondary state.")
        title = (data.title or "").strip() or DEFAULT_CHAT_TITLE
        try:
            title.encode("utf-8")
        except UnicodeError:
            raise HTTPException(422, "Enter a title with valid Unicode text.") from None
        return store.create_conversation(user["id"], title, data.state, data.secondary_state)

    @app.put("/api/conversations/{conversation_id}/jurisdiction")
    def set_jurisdiction(conversation_id: UUID, data: NewChat, user=Depends(edit_user)):
        owned_conversation(user["id"], conversation_id)
        if data.state is None:
            raise HTTPException(422, "Choose the state where the case was filed.")
        validate_jurisdiction(data.state, data.secondary_state)
        store.set_conversation_state(user["id"], conversation_id.hex, data.state, data.secondary_state)
        return {"state": data.state, "secondary_state": data.secondary_state}

    @app.get("/api/conversations/{conversation_id}")
    def get_chat(conversation_id: UUID, user=Depends(signed_in)):
        chat = owned_conversation(user["id"], conversation_id)
        return {key: value for key, value in chat.items() if key != "revision"}

    @app.delete("/api/conversations/{conversation_id}", status_code=204)
    def delete_chat(conversation_id: UUID, user=Depends(edit_user)):
        if not store.delete_conversation(user["id"], conversation_id.hex):
            raise HTTPException(404, "Chat not found.")
        return Response(status_code=204)

    @app.delete("/api/account", status_code=204)
    def delete_account(user=Depends(edit_user)):
        store.delete_user(user["id"])
        response = Response(status_code=204)
        clear_session_cookie(response)
        return response

    @app.post("/api/conversations/{conversation_id}/messages")
    def message(conversation_id: UUID, data: Question, user=Depends(edit_user)):
        question = clean_question(data.question)
        conversation = owned_conversation(user["id"], conversation_id)
        return stream_reply(app.state.replies.submit, user["id"], conversation, question)

    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app
