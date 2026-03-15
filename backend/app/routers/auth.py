"""
Authentication router
"""
from fastapi import APIRouter, HTTPException, Depends
from app.models import PasswordRequest, ApiResponse
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/verify")
async def verify_password(
    req: PasswordRequest,
    settings = Depends(get_settings)
):
    """
    Verify password and return auth token
    """
    if req.password != settings.admin_password:
        logger.warning("Failed password attempt")
        return ApiResponse(
            success=False,
            error="Invalid password"
        )
    
    # Return token (the password itself in sessionStorage)
    return ApiResponse(
        success=True,
        data={"token": req.password}
    )
