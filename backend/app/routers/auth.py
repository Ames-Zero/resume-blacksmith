"""Single-user password authentication and bearer-token validation."""

from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
import logging
from threading import Lock
import time

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from jwt import InvalidTokenError

from app.config import Settings, get_settings
from app.models import ApiResponse, PasswordRequest


router = APIRouter(prefix="/api/auth", tags=["auth"])
password_hasher = PasswordHasher()
bearer_scheme = HTTPBearer(auto_error=False)
logger = logging.getLogger(__name__)

TOKEN_ALGORITHM = "HS256"
TOKEN_ISSUER = "resume-blacksmith"
TOKEN_SUBJECT = "admin"
LOGIN_LIMIT = 10
LOGIN_WINDOW_SECONDS = 60

_login_attempts: dict[str, deque[float]] = defaultdict(deque)
_attempts_lock = Lock()


def _check_login_rate_limit(client_ip: str) -> None:
    """Limit login attempts per process and client IP."""
    now = time.monotonic()
    with _attempts_lock:
        attempts = _login_attempts[client_ip]
        while attempts and now - attempts[0] >= LOGIN_WINDOW_SECONDS:
            attempts.popleft()
        if len(attempts) >= LOGIN_LIMIT:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many login attempts. Try again shortly.",
                headers={"Retry-After": str(LOGIN_WINDOW_SECONDS)},
            )
        attempts.append(now)


def _create_access_token(settings: Settings) -> str:
    """Create a signed access token for the configured lifetime."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": TOKEN_SUBJECT,
        "iss": TOKEN_ISSUER,
        "iat": now,
        "exp": now + timedelta(seconds=settings.auth_token_ttl_seconds),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=TOKEN_ALGORITHM)


def require_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    settings: Settings = Depends(get_settings),
) -> str:
    """Validate an application bearer token and return its subject."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.secret_key,
            algorithms=[TOKEN_ALGORITHM],
            issuer=TOKEN_ISSUER,
            options={"require": ["sub", "iss", "iat", "exp"]},
        )
    except InvalidTokenError:
        raise unauthorized

    if payload.get("sub") != TOKEN_SUBJECT:
        raise unauthorized
    return TOKEN_SUBJECT


@router.post("/login", response_model=ApiResponse)
async def login(
    req: PasswordRequest,
    request: Request,
    settings: Settings = Depends(get_settings),
):
    """Verify the configured password hash and issue an expiring token."""
    client_ip = request.client.host if request.client else "unknown"
    _check_login_rate_limit(client_ip)

    try:
        password_hasher.verify(settings.admin_password_hash, req.password)
    except (InvalidHashError, VerifyMismatchError):
        logger.warning("Failed password attempt from %s", client_ip)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = _create_access_token(settings)
    return ApiResponse(
        success=True,
        data={
            "accessToken": token,
            "tokenType": "Bearer",
            "expiresIn": settings.auth_token_ttl_seconds,
        },
    )


@router.get("/session", response_model=ApiResponse)
async def get_session(subject: str = Depends(require_auth)):
    """Confirm that the current bearer token is valid."""
    return ApiResponse(success=True, data={"authenticated": True, "subject": subject})
