"""
Import router for parsing resume files
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends

# Motor async database type is dynamic, using object for dependency hints
from app.db import get_db
from app.services import ImportService
from app.config import get_settings
from app.models import ApiResponse, ImportCommitRequest
from app.services.content import ContentLibraryService
from pathlib import Path
from uuid import uuid4
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/import", tags=["import"])


@router.post("/parse")
async def parse_resume(file: UploadFile = File(...), db: object = Depends(get_db)):
    """
    Parse a text-based PDF and return an editable import preview.
    Returns extracted structure for review and import
    """
    try:
        filename = file.filename or ""
        if not filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Version one accepts PDF files only.",
            )

        # Save file temporarily
        import tempfile

        settings = get_settings()
        content = await file.read(settings.max_upload_size + 1)
        if len(content) > settings.max_upload_size:
            raise HTTPException(
                status_code=413, detail="PDF exceeds the 5 MB upload limit."
            )
        if not content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400, detail="The uploaded file is not a valid PDF."
            )

        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(content)
            tmp_path = tmp.name

        try:
            # Parse file
            service = ImportService()
            parsed = service.parse_file(tmp_path, "pdf")
            content_service = ContentLibraryService(db)
            parsed["duplicates"] = content_service.find_duplicates(parsed["content"])
            parsed["importId"] = str(uuid4())

            return ApiResponse(
                success=True,
                data=parsed,
                message="Resume parsed successfully. Review and correct extracted content.",
            )
        finally:
            # Clean up temp file
            Path(tmp_path).unlink(missing_ok=True)

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"Error parsing resume: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to parse resume file. Please check the file format.",
        )


@router.post("/commit")
async def commit_import(request: ImportCommitRequest, db: object = Depends(get_db)):
    """Atomically merge a reviewed import into the content library."""
    try:
        service = ContentLibraryService(db)
        updated = service.merge_import(
            request.content,
            request.duplicateDecisions,
            request.personalFields,
        )
        return ApiResponse(
            success=True,
            data=updated,
            message="Imported content was added to the content library.",
        )
    except Exception as e:
        logger.error(f"Error committing resume import: {e}")
        raise HTTPException(
            status_code=500, detail="Failed to import reviewed content."
        )
