"""Account sign-in and server-side sessions for the production API."""

import base64
import hashlib
import hmac
import re
import secrets
from contextlib import contextmanager
from threading import BoundedSemaphore
from time import time
from urllib.parse import urlencode

import requests
from argon2 import PasswordHasher, Type
from argon2.exceptions import HashingError, InvalidHashError, VerificationError
from fastapi import APIRouter, HTTPException, Request, Response
from anyio import CapacityLimiter, to_thread
from fastapi.responses import JSONResponse, RedirectResponse
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import id_token


SESSION_COOKIE = "sd1_session"
_LOGIN_COOKIE = "sd1_login"
_CALLBACK_PATH = "/auth/callback"
_LOGIN_SECONDS = 600
_GOOGLE_TIMEOUT = (3.05, 8)
_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
_TOKEN_URL = "https://oauth2.googleapis.com/token"
_TOKEN_FORMAT = re.compile(r"[A-Za-z0-9_-]{43}")
_USERNAME_FORMAT = re.compile(r"[A-Za-z0-9_]{3,32}")
_PRIVATE_HEADERS = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}
_PASSWORD_HASHER = PasswordHasher(type=Type.ID)
_PASSWORD_SLOTS = BoundedSemaphore(30)
_INVALID_SIGNIN = "Invalid username or password."


def _valid_opaque_token(value):
    return isinstance(value, str) and _TOKEN_FORMAT.fullmatch(value) is not None


def _token_hash(value):
    return hashlib.sha256(value.encode("ascii")).hexdigest()


def _session_hash(request):
    token = request.cookies.get(SESSION_COOKIE)
    return _token_hash(token) if _valid_opaque_token(token) else None


def current_user(request, store):
    """Look up the user for a valid, unexpired server-side session."""
    token_hash = _session_hash(request)
    return store.session_user(token_hash) if token_hash is not None else None


def require_same_origin(request, settings):
    """Protect browser mutations authenticated by a cookie from CSRF."""
    if request.headers.getlist("origin") != [settings.public_origin]:
        raise HTTPException(status_code=403, detail="Use the app's own origin.")


def clear_session_cookie(response):
    response.delete_cookie(SESSION_COOKIE, path="/", httponly=True, samesite="lax")


def _start_session(request, response, user, settings, store):
    session = secrets.token_urlsafe(32)
    store.create_session(
        user["id"], _token_hash(session), int(time()) + settings.session_seconds,
        replaces=_session_hash(request),
    )
    response.set_cookie(
        SESSION_COOKIE, session, max_age=settings.session_seconds,
        httponly=True, secure=settings.secure_cookies, samesite="lax", path="/",
    )
    return response


def _local_session(request, user, status_code, settings, store):
    public_user = {key: user[key] for key in ("id", "name", "email")}
    response = JSONResponse(public_user, status_code=status_code, headers=_PRIVATE_HEADERS)
    return _start_session(request, response, user, settings, store)


async def _credentials(request, settings, *, signup):
    require_same_origin(request, settings)
    media_types = request.headers.getlist("content-type")
    if len(media_types) != 1 or media_types[0].split(";", 1)[0].strip().lower() != "application/json":
        raise HTTPException(415, "Send application/json.")

    invalid = HTTPException(
        422 if signup else 401,
        "Use 3–32 ASCII letters, digits, or underscores for the username "
        "and 15–128 characters for the password." if signup else _INVALID_SIGNIN,
    )
    try:
        data = await request.json()
    except (ValueError, RecursionError):
        raise invalid from None
    if not isinstance(data, dict):
        raise invalid
    username, password = data.get("username"), data.get("password")
    if (
        not isinstance(username, str)
        or _USERNAME_FORMAT.fullmatch(username) is None
        or not isinstance(password, str)
        or not 15 <= len(password) <= 128
    ):
        raise invalid
    try:
        return username.lower(), password.encode("utf-8")
    except UnicodeError:
        raise invalid from None


@contextmanager
def _password_slot():
    if not _PASSWORD_SLOTS.acquire(blocking=False):
        raise HTTPException(
            503, "Sign-in is busy. Try again shortly.", headers={"Retry-After": "1"},
        )
    try:
        yield
    finally:
        _PASSWORD_SLOTS.release()


def _redirect(path):
    return RedirectResponse(path, status_code=303, headers=_PRIVATE_HEADERS)


class _CertificateRequest(GoogleRequest):
    def __call__(self, url, method="GET", **kwargs):
        kwargs["timeout"] = _GOOGLE_TIMEOUT
        kwargs["allow_redirects"] = False
        return super().__call__(url, method=method, **kwargs)


def _google_identity(code, flow, settings):
    with requests.Session() as http:
        response = http.post(
            _TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": settings.google_redirect_uri,
                "code": code,
                "code_verifier": flow["verifier"],
            },
            timeout=_GOOGLE_TIMEOUT,
            allow_redirects=False,
        )
        if response.status_code != 200:
            raise ValueError("Google rejected the authorization code.")
        tokens = response.json()
        token = tokens.get("id_token") if isinstance(tokens, dict) else None
        if not isinstance(token, str) or not token or len(token) > 16384:
            raise ValueError("Google did not return a valid ID token.")
        claims = id_token.verify_oauth2_token(
            token, _CertificateRequest(session=http), audience=settings.google_client_id,
        )

    nonce = claims.get("nonce")
    if not _valid_opaque_token(nonce) or not hmac.compare_digest(nonce, flow["nonce"]):
        raise ValueError("Google ID token nonce did not match.")
    if claims.get("azp", settings.google_client_id) != settings.google_client_id:
        raise ValueError("Google ID token has a different authorized party.")

    subject = claims.get("sub")
    email = claims.get("email")
    if not isinstance(subject, str) or not re.fullmatch(r"[!-~]{1,255}", subject) or subject.startswith("local:"):
        raise ValueError("Google did not return an account ID.")
    if not isinstance(email, str) or not email.strip() or len(email) > 320 or claims.get("email_verified") is not True:
        raise ValueError("Google did not return a verified email.")
    name = claims.get("name")
    name = name.strip() if isinstance(name, str) else ""
    return subject, email, name[:200] or email


def create_auth_router(settings, store):
    router = APIRouter(prefix="/auth")
    hash_workers = CapacityLimiter(4)
    dummy_hash = _PASSWORD_HASHER.hash(secrets.token_urlsafe(32))

    def create_local_session(request, username, password):
        try:
            password_hash = _PASSWORD_HASHER.hash(password)
        except HashingError:
            raise HTTPException(503, "Account creation is temporarily unavailable.") from None
        user = store.create_local_user(username, password_hash)
        if user is None:
            raise HTTPException(409, "That username is already in use.")
        return _local_session(request, user, 201, settings, store)

    def authenticate_local_session(request, username, password):
        credentials = store.local_credentials(username)
        password_hash = credentials["password_hash"] if credentials is not None else dummy_hash
        try:
            verified = _PASSWORD_HASHER.verify(password_hash, password)
        except (InvalidHashError, VerificationError):
            verified = False
        if credentials is None or not verified:
            raise HTTPException(401, _INVALID_SIGNIN)
        return _local_session(request, credentials, 200, settings, store)

    @router.post("/signup", status_code=201)
    async def signup(request: Request):
        username, password = await _credentials(request, settings, signup=True)
        with _password_slot():
            return await to_thread.run_sync(create_local_session, request, username, password, limiter=hash_workers)

    @router.post("/signin")
    async def signin(request: Request):
        username, password = await _credentials(request, settings, signup=False)
        with _password_slot():
            return await to_thread.run_sync(authenticate_local_session, request, username, password, limiter=hash_workers)

    @router.get("/login")
    def login():
        if not settings.google_sign_in:
            raise HTTPException(status_code=503, detail="Google sign-in is not configured.")

        state = secrets.token_urlsafe(32)
        browser = secrets.token_urlsafe(32)
        nonce = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(48)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).decode("ascii").rstrip("=")
        store.create_login(
            _token_hash(state), _token_hash(browser), nonce, verifier, int(time()) + _LOGIN_SECONDS,
        )
        search = urlencode({
            "client_id": settings.google_client_id,
            "redirect_uri": settings.google_redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "prompt": "select_account",
            "state": state,
            "nonce": nonce,
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        })
        response = _redirect(f"{_AUTHORIZE_URL}?{search}")
        response.set_cookie(
            _LOGIN_COOKIE, browser, max_age=_LOGIN_SECONDS, httponly=True,
            secure=settings.secure_cookies, samesite="lax", path=_CALLBACK_PATH,
        )
        return response

    @router.get("/callback")
    def callback(request: Request):
        state_values = request.query_params.getlist("state")
        browser = request.cookies.get(_LOGIN_COOKIE)
        if (
            len(state_values) != 1
            or not _valid_opaque_token(state_values[0])
            or not _valid_opaque_token(browser)
        ):
            return _redirect("/chat?auth=failed")

        flow = store.consume_login(_token_hash(state_values[0]), _token_hash(browser))
        if flow is None:
            return _redirect("/chat?auth=failed")

        errors = request.query_params.getlist("error")
        response = _redirect("/chat?auth=cancelled" if errors == ["access_denied"] else "/chat?auth=failed")
        codes = request.query_params.getlist("code")
        if (
            settings.google_sign_in
            and not errors
            and len(codes) == 1
            and 0 < len(codes[0]) <= 4096
        ):
            try:
                identity = _google_identity(codes[0], flow, settings)
            except (GoogleAuthError, ValueError, requests.RequestException):
                pass
            else:
                user = store.upsert_user(*identity)
                response = _start_session(request, _redirect("/chat"), user, settings, store)
        response.delete_cookie(
            _LOGIN_COOKIE, path=_CALLBACK_PATH, httponly=True, secure=settings.secure_cookies,
            samesite="lax",
        )
        return response

    @router.post("/logout", status_code=204)
    def logout(request: Request):
        require_same_origin(request, settings)
        token_hash = _session_hash(request)
        if token_hash is not None:
            store.delete_session(token_hash)
        response = Response(status_code=204, headers=_PRIVATE_HEADERS)
        clear_session_cookie(response)
        return response

    return router
