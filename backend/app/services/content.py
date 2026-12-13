"""
MongoDB operations for content library
"""

# Motor async database type is dynamic, using object for type hint
from app.models import ContentLibraryModel
from datetime import datetime
from copy import deepcopy
from uuid import uuid4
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
        doc["updatedAt"] = datetime.utcnow().isoformat()

        result = self.collection.update_one({}, {"$set": doc}, upsert=True)

        logger.info(f"Updated content library: {result.modified_count} docs")
        return self.get_library()

    def merge_import(
        self,
        imported: ContentLibraryModel,
        duplicate_decisions: dict[str, str],
        personal_fields: list[str],
    ) -> dict:
        """Merge reviewed imported content without overwriting unrelated data."""
        existing = self.get_library()
        incoming = imported.model_dump()

        for field in personal_fields:
            value = incoming["personalInfo"].get(field)
            if value is not None:
                existing["personalInfo"][field] = value

        for section in (
            "education",
            "experiences",
            "projects",
            "skills",
            "customSections",
        ):
            current = existing[section]
            for item in incoming[section]:
                match_index = self._find_duplicate_index(section, item, current)
                action = duplicate_decisions.get(
                    item["id"], "keep" if match_index is None else "skip"
                )
                if match_index is not None and action == "skip":
                    continue
                prepared = self._assign_ids(section, deepcopy(item))
                if match_index is not None and action == "replace":
                    prepared["id"] = current[match_index]["id"]
                    current[match_index] = prepared
                else:
                    current.append(prepared)

        doc = deepcopy(existing)
        doc["updatedAt"] = datetime.utcnow().isoformat()
        self.collection.update_one({}, {"$set": doc}, upsert=True)
        return self.get_library()

    def find_duplicates(self, imported: dict) -> list[dict]:
        existing = self.get_library()
        duplicates = []
        for section in (
            "education",
            "experiences",
            "projects",
            "skills",
            "customSections",
        ):
            for item in imported.get(section, []):
                index = self._find_duplicate_index(section, item, existing[section])
                if index is not None:
                    match = existing[section][index]
                    duplicates.append(
                        {
                            "section": section,
                            "importedId": item["id"],
                            "existingId": match["id"],
                            "importedLabel": self._label(section, item),
                            "existingLabel": self._label(section, match),
                        }
                    )
        return duplicates

    @staticmethod
    def _normalized(value: str | None) -> str:
        return " ".join((value or "").lower().split())

    def _find_duplicate_index(self, section: str, item: dict, existing: list[dict]):
        def same(candidate: dict) -> bool:
            if section == "experiences":
                company = self._normalized(item.get("company"))
                role = self._normalized(item.get("role"))
                dates = {item.get("startDate"), item.get("endDate")} - {"", None}
                candidate_dates = {
                    candidate.get("startDate"),
                    candidate.get("endDate"),
                } - {"", None}
                return (
                    bool(company and role and dates)
                    and company == self._normalized(candidate.get("company"))
                    and role == self._normalized(candidate.get("role"))
                    and bool(dates & candidate_dates)
                )
            if section == "education":
                institution = self._normalized(item.get("institution"))
                degree = self._normalized(item.get("degree"))
                return (
                    bool(institution and degree)
                    and institution == self._normalized(candidate.get("institution"))
                    and degree == self._normalized(candidate.get("degree"))
                )
            key = "name" if section in ("projects", "skills") else "title"
            return bool(self._normalized(item.get(key))) and self._normalized(
                item.get(key)
            ) == self._normalized(candidate.get(key))

        return next(
            (index for index, candidate in enumerate(existing) if same(candidate)), None
        )

    @staticmethod
    def _label(section: str, item: dict) -> str:
        if section == "experiences":
            return f"{item.get('role', '')} at {item.get('company', '')}".strip()
        if section == "education":
            return f"{item.get('degree', '')} — {item.get('institution', '')}".strip()
        return item.get("name") or item.get("title") or "Untitled"

    @staticmethod
    def _assign_ids(section: str, item: dict) -> dict:
        item["id"] = str(uuid4())
        child_key = "skills" if section == "skills" else "bullets"
        for index, child in enumerate(item.get(child_key, [])):
            child["id"] = str(uuid4())
            child["order"] = index
        return item

    def _default_library(self) -> dict:
        """Return default empty library structure"""
        return {
            "personalInfo": {"name": "", "email": "", "phone": "", "location": ""},
            "education": [],
            "experiences": [],
            "projects": [],
            "skills": [],
            "customSections": [],
        }

    def _clean_response(self, doc: dict) -> dict:
        """Remove MongoDB _id from response"""
        if "_id" in doc:
            del doc["_id"]
        return doc
