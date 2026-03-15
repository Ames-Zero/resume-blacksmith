"""
Resume Configuration router
"""
from fastapi import APIRouter, HTTPException, Depends
# Motor async database type is dynamic, using object for dependency hints
from app.db import get_db
from app.services.resume import ResumeConfigService
from app.services.content import ContentLibraryService
from app.services.pdf import PdfService
from app.models import (
    CreateResumeRequest,
    CloneResumeRequest,
    UpdateResumeRequest,
    ApiResponse,
)
from fastapi.responses import FileResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


@router.get("")
async def get_all_resumes(db: object = Depends(get_db)):
    """
    Fetch all resume configurations
    """
    try:
        service = ResumeConfigService(db)
        resumes = service.get_all_resumes()
        return ApiResponse(success=True, data=resumes)
    except Exception as e:
        logger.error(f"Error fetching resumes: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch resumes")


@router.get("/{resume_id}")
async def get_resume(resume_id: str, db: object = Depends(get_db)):
    """
    Fetch specific resume configuration
    """
    try:
        service = ResumeConfigService(db)
        resume = service.get_resume(resume_id)
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        return ApiResponse(success=True, data=resume)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching resume {resume_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch resume")


@router.post("")
async def create_resume(
    req: CreateResumeRequest,
    db: object = Depends(get_db)
):
    """
    Create new resume configuration
    """
    try:
        # Get current library to pre-select all content
        lib_service = ContentLibraryService(db)
        library = lib_service.get_library()
        
        service = ResumeConfigService(db)
        resume = service.create_resume(req.name, library)
        return ApiResponse(success=True, data=resume, message="Resume created successfully")
    except Exception as e:
        logger.error(f"Error creating resume: {e}")
        raise HTTPException(status_code=500, detail="Failed to create resume")


@router.put("/{resume_id}")
async def update_resume(
    resume_id: str,
    req: UpdateResumeRequest,
    db: object = Depends(get_db)
):
    """
    Update resume configuration
    """
    try:
        update_data = req.model_dump(exclude_unset=True)
        service = ResumeConfigService(db)
        resume = service.update_resume(resume_id, update_data)
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        return ApiResponse(success=True, data=resume)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating resume {resume_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update resume")


@router.post("/{resume_id}/clone")
async def clone_resume(
    resume_id: str,
    req: CloneResumeRequest,
    db: object = Depends(get_db)
):
    """
    Clone existing resume to create new version
    """
    try:
        service = ResumeConfigService(db)
        resume = service.clone_resume(resume_id, req.newName)
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        return ApiResponse(success=True, data=resume, message="Resume cloned successfully")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cloning resume {resume_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to clone resume")


@router.delete("/{resume_id}")
async def delete_resume(resume_id: str, db: object = Depends(get_db)):
    """
    Delete resume configuration
    """
    try:
        service = ResumeConfigService(db)
        success = service.delete_resume(resume_id)
        if not success:
            raise HTTPException(status_code=404, detail="Resume not found")
        return ApiResponse(success=True, message="Resume deleted successfully")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting resume {resume_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete resume")


@router.get("/{resume_id}/generate-pdf")
async def generate_pdf(resume_id: str, db: object = Depends(get_db)):
    """
    Generate PDF from resume configuration
    Returns PDF file as binary
    """
    try:
        # Get resume config and library
        resume_service = ResumeConfigService(db)
        resume = resume_service.get_resume(resume_id)
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        lib_service = ContentLibraryService(db)
        library = lib_service.get_library()
        
        # Generate PDF
        pdf_service = PdfService()
        pdf_bytes = pdf_service.generate_pdf(resume_id, resume, library)
        
        return FileResponse(
            path=None,
            filename=f"{resume.get('name', 'resume')}.pdf",
            media_type="application/pdf",
            content=pdf_bytes
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating PDF for resume {resume_id}: {e}")
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")
