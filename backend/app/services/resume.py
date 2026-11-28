"""
MongoDB operations for resume configurations
"""

# Motor async database type is dynamic, using object for type hint
from datetime import datetime
from uuid import uuid4
import logging

logger = logging.getLogger(__name__)


class ResumeConfigService:
    """Service for resume configuration operations"""

    def __init__(self, db: object):
        self.collection = db["resume_configs"]

    def get_all_resumes(self) -> list:
        """Fetch all resume configurations"""
        docs = list(self.collection.find({}))
        return [self._clean_response(doc) for doc in docs]

    def get_resume(self, resume_id: str) -> dict:
        """Fetch specific resume by ID"""
        doc = self.collection.find_one({"id": resume_id})
        if not doc:
            return None
        return self._clean_response(doc)

    def create_resume(self, name: str, library_content: dict = None) -> dict:
        """Create new resume configuration"""
        resume_id = str(uuid4())
        now = datetime.utcnow().isoformat()

        # Default selected content (all content selected)
        selected_content = {
            "educationIds": [
                edu["id"]
                for edu in (
                    library_content.get("education", []) if library_content else []
                )
            ],
            "experienceIds": [
                {
                    "id": exp["id"],
                    "bulletIds": [b["id"] for b in exp.get("bullets", [])],
                }
                for exp in (
                    library_content.get("experiences", []) if library_content else []
                )
            ],
            "projectIds": [
                {
                    "id": proj["id"],
                    "bulletIds": [b["id"] for b in proj.get("bullets", [])],
                }
                for proj in (
                    library_content.get("projects", []) if library_content else []
                )
            ],
            "skillIds": [
                {
                    "categoryId": cat["id"],
                    "skillIds": [s["id"] for s in cat.get("skills", [])],
                }
                for cat in (
                    library_content.get("skills", []) if library_content else []
                )
            ],
            "customSectionIds": [
                {
                    "id": sec["id"],
                    "bulletIds": [b["id"] for b in sec.get("bullets", [])],
                }
                for sec in (
                    library_content.get("customSections", []) if library_content else []
                )
            ],
        }

        doc = {
            "id": resume_id,
            "name": name,
            "selectedContent": selected_content,
            "sectionOrder": [
                "education",
                "skills",
                "experiences",
                "projects",
                "custom_sections",
            ],
            "createdAt": now,
            "updatedAt": now,
        }

        self.collection.insert_one(doc)
        logger.info(f"Created resume: {resume_id}")
        return self._clean_response(doc)

    def update_resume(self, resume_id: str, update_data: dict) -> dict:
        """Update resume configuration"""
        update_data["updatedAt"] = datetime.utcnow().isoformat()

        result = self.collection.update_one({"id": resume_id}, {"$set": update_data})

        if result.matched_count == 0:
            return None

        logger.info(f"Updated resume: {resume_id}")
        return self.get_resume(resume_id)

    def clone_resume(self, resume_id: str, new_name: str) -> dict:
        """Clone existing resume to new configuration"""
        original = self.get_resume(resume_id)
        if not original:
            return None

        new_id = str(uuid4())
        now = datetime.utcnow().isoformat()

        cloned = {
            "id": new_id,
            "name": new_name,
            "selectedContent": original["selectedContent"],
            "sectionOrder": original["sectionOrder"],
            "createdAt": now,
            "updatedAt": now,
        }

        self.collection.insert_one(cloned)
        logger.info(f"Cloned resume {resume_id} to {new_id}")
        return self._clean_response(cloned)

    def delete_resume(self, resume_id: str) -> bool:
        """Delete resume configuration"""
        result = self.collection.delete_one({"id": resume_id})
        if result.deleted_count > 0:
            logger.info(f"Deleted resume: {resume_id}")
            return True
        return False

    def _clean_response(self, doc: dict) -> dict:
        """Remove MongoDB _id from response"""
        if "_id" in doc:
            del doc["_id"]
        return doc
