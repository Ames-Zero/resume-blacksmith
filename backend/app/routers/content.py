"""
Content Library router
"""
from fastapi import APIRouter, HTTPException, Depends
# Motor async database type is dynamic, using object for dependency hints
from app.db import get_db
from app.services.content import ContentLibraryService
from app.models import ContentLibraryModel, ApiResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/content-library", tags=["content"])


@router.get("")
async def get_content_library(db: object = Depends(get_db)):
    """
    Fetch the entire content library
    """
    try:
        service = ContentLibraryService(db)
        library = service.get_library()
        return ApiResponse(success=True, data=library)
    except Exception as e:
        logger.error(f"Error fetching content library: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch content library")


@router.put("")
async def update_content_library(
    library: ContentLibraryModel,
    db: object = Depends(get_db)
):
    """
    Update the entire content library
    """
    try:
        service = ContentLibraryService(db)
        updated = service.update_library(library)
        return ApiResponse(success=True, data=updated)
    except Exception as e:
        logger.error(f"Error updating content library: {e}")
        raise HTTPException(status_code=500, detail="Failed to update content library")
