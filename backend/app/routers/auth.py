"""Single-user password authentication with expiring bearer tokens."""

from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError

from app.config import Settings, get_settings
from app.models import ApiResponse, PasswordRequest


router = APIRouter(prefix="/api/auth", tags=["auth"])
bearer = HTTPBearer(auto_error=False)
password_hasher = PasswordHasher()


def _token(settings: Settings) -> tuple[str, int]:
    expires_in = 8 * 60 * 60
    payload = {
        "sub": "admin",
        "exp": datetime.now(timezone.utc) + timedelta(seconds=expires_in),
    }
    return jwt.encode(payload, settings.secret_key, algorithm="HS256"), expires_in


def require_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    settings: Settings = Depends(get_settings),
) -> str:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.secret_key,
            algorithms=["HS256"],
        )
        if payload.get("sub") != "admin":
            raise InvalidTokenError()
        return "admin"
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session",
        )


@router.post("/login")
async def login(req: PasswordRequest, settings: Settings = Depends(get_settings)):
    try:
        password_hasher.verify(settings.admin_password_hash, req.password)
    except (VerifyMismatchError, InvalidHashError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid password",
        )
    token, expires_in = _token(settings)
    return ApiResponse(
        success=True,
        data={
            "accessToken": token,
            "tokenType": "bearer",
            "expiresIn": expires_in,
        },
    )


@router.get("/session")
async def session(_: str = Depends(require_auth)):
    return ApiResponse(success=True, data={"authenticated": True})
