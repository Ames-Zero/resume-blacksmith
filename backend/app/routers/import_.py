"""
Import router for parsing resume files
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
# Motor async database type is dynamic, using object for dependency hints
from app.db import get_db
from app.services import ImportService
from app.models import ApiResponse
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/import", tags=["import"])


@router.post("/parse")
async def parse_resume(
    file: UploadFile = File(...),
    db: object = Depends(get_db)
):
    """
    Parse uploaded resume file (PDF, LaTeX, or Word)
    Returns extracted structure for review and import
    """
    try:
        # Determine file type
        filename = file.filename or ""
        if filename.endswith(".pdf"):
            file_type = "pdf"
        elif filename.endswith(".tex"):
            file_type = "tex"
        elif filename.endswith(".docx"):
            file_type = "docx"
        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported file type. Use PDF, LaTeX (.tex), or Word (.docx)"
            )
        
        # Save file temporarily
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=Path(filename).suffix, delete=False) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        try:
            # Parse file
            service = ImportService()
            parsed = service.parse_file(tmp_path, file_type)
            
            return ApiResponse(
                success=True,
                data=parsed,
                message="Resume parsed successfully. Review and correct extracted content."
            )
        finally:
            # Clean up temp file
            Path(tmp_path).unlink(missing_ok=True)
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error parsing resume: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to parse resume file. Please check the file format."
        )
