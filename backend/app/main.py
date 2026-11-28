"""
FastAPI application entry point
"""

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import get_settings
from app.db import connect_to_mongo, close_mongo_connection
from app.routers import auth, content, resumes, import_

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup/shutdown
    """
    # Startup
    settings = get_settings()
    if not settings.admin_password_hash:
        raise RuntimeError("ADMIN_PASSWORD_HASH must be configured")
    if len(settings.secret_key) < 32:
        raise RuntimeError("SECRET_KEY must be at least 32 characters")
    connect_to_mongo(settings.mongodb_uri, settings.mongodb_database)
    logger.info("Application startup complete")

    yield

    # Shutdown
    close_mongo_connection()
    logger.info("Application shutdown complete")


# Create FastAPI app
settings = get_settings()
app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
protected = [Depends(auth.require_auth)]
app.include_router(content.router, dependencies=protected)
app.include_router(resumes.router, dependencies=protected)
app.include_router(import_.router, dependencies=protected)


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Resume Blacksmith API is running",
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
