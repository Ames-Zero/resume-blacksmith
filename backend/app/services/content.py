"""
MongoDB operations for content library
"""
# Motor async database type is dynamic, using object for type hint
from app.models import ContentLibraryModel
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ContentLibraryService:
    """Service for content library operations"""

    def __init__(self, db: object):
        self.collection = db["content_library"]

    def get_library(self) -> dict:
        """Fetch content library document"""
        doc = self.collection.find_one({})
        if not doc:
            # Return empty library if doesn't exist
            return self._default_library()
        return self._clean_response(doc)

    def update_library(self, library: ContentLibraryModel) -> dict:
        """Update entire content library"""
        doc = library.model_dump()
        doc['updatedAt'] = datetime.utcnow().isoformat()
        
        result = self.collection.update_one(
            {},
            {"$set": doc},
            upsert=True
        )
        
        logger.info(f"Updated content library: {result.modified_count} docs")
        return self.get_library()

    def _default_library(self) -> dict:
        """Return default empty library structure"""
        return {
            "personalInfo": {
                "name": "",
                "email": "",
                "phone": "",
                "location": ""
            },
            "education": [],
            "experiences": [],
            "projects": [],
            "skills": [],
            "customSections": []
        }

    def _clean_response(self, doc: dict) -> dict:
        """Remove MongoDB _id from response"""
        if "_id" in doc:
            del doc["_id"]
        return doc
