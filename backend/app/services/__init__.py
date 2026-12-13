"""Resume import and parsing services."""

from __future__ import annotations

import re
from uuid import uuid4

import fitz


SECTION_ALIASES = {
    "experience": "experiences",
    "work experience": "experiences",
    "professional experience": "experiences",
    "employment": "experiences",
    "education": "education",
    "academic background": "education",
    "projects": "projects",
    "project experience": "projects",
    "skills": "skills",
    "technical skills": "skills",
    "core competencies": "skills",
}
DATE_RE = re.compile(
    r"(?P<start>(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d{4}|\d{4})"
    r"\s*(?:[-–—]|to)\s*"
    r"(?P<end>present|current|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?\s+\d{4}|\d{4})",
    re.IGNORECASE,
)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}")
URL_RE = re.compile(
    r"(?:https?://)?(?:www\.)?(?:linkedin\.com/in/|github\.com/|[\w-]+\.[A-Za-z]{2,})\S*",
    re.I,
)
BULLET_RE = re.compile(r"^\s*(?:[•●▪◦‣*-]|\d+[.)])\s*(.+)$")


def _id() -> str:
    return str(uuid4())


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip(" \t|,")


class ImportService:
    """Extract editable content-library data from text-based PDF resumes."""

    def parse_file(self, file_path: str, file_type: str) -> dict:
        if file_type != "pdf":
            raise ValueError("Version one supports PDF files only")
        return self._parse_pdf(file_path)

    def _parse_pdf(self, file_path: str) -> dict:
        document = fitz.open(file_path)
        try:
            if document.needs_pass:
                raise ValueError("Password-protected PDFs are not supported")
            if document.page_count > 20:
                raise ValueError("PDFs may contain at most 20 pages")
            lines: list[dict] = []
            for page_index, page in enumerate(document):
                for block in page.get_text("dict").get("blocks", []):
                    for line in block.get("lines", []):
                        spans = line.get("spans", [])
                        text = _clean("".join(span.get("text", "") for span in spans))
                        if text:
                            lines.append(
                                {
                                    "text": text,
                                    "size": max(
                                        (span.get("size", 0) for span in spans),
                                        default=0,
                                    ),
                                    "bold": any(
                                        "bold" in span.get("font", "").lower()
                                        for span in spans
                                    ),
                                    "page": page_index,
                                }
                            )
        finally:
            document.close()
        if len(" ".join(line["text"] for line in lines)) < 80:
            raise ValueError("No readable text was found; scanned PDFs require OCR")

        sections, unknown = self._partition(lines)
        personal = self._personal_info(lines, sections)
        education = self._education(sections.get("education", []))
        experiences = self._experiences(sections.get("experiences", []))
        projects = self._projects(sections.get("projects", []))
        skills = self._skills(sections.get("skills", []))
        custom = self._custom_sections(unknown)
        warnings = []
        if not experiences:
            warnings.append("No experience entries were confidently detected.")
        if not education:
            warnings.append("No education entries were confidently detected.")
        if not personal["email"] and not personal["phone"]:
            warnings.append("Contact details could not be detected.")
        content = {
            "personalInfo": personal,
            "education": education,
            "experiences": experiences,
            "projects": projects,
            "skills": skills,
            "customSections": custom,
        }
        return {
            "content": content,
            "warnings": warnings,
            "confidence": {
                "personalInfo": "high" if personal["email"] else "medium",
                "education": "high" if education else "low",
                "experiences": "high" if experiences else "low",
                "projects": "high" if projects else "low",
                "skills": "high" if skills else "low",
            },
        }

    def _partition(
        self, lines: list[dict]
    ) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
        sections: dict[str, list[str]] = {}
        unknown: dict[str, list[str]] = {}
        current = None
        custom_title = None
        median_size = sorted(line["size"] for line in lines)[len(lines) // 2]
        for line in lines:
            text = line["text"]
            normalized = re.sub(r"[^a-z ]", "", text.lower()).strip()
            known = SECTION_ALIASES.get(normalized)
            if known:
                current, custom_title = known, None
                sections.setdefault(current, [])
                continue
            looks_heading = (
                len(text) <= 40
                and not DATE_RE.search(text)
                and (line["size"] >= median_size * 1.3 or text.isupper())
                and len(text.split()) <= 5
            )
            if looks_heading and current is not None:
                current, custom_title = None, text.title()
                unknown.setdefault(custom_title, [])
                continue
            if current:
                sections[current].append(text)
            elif custom_title:
                unknown[custom_title].append(text)
        return sections, unknown

    def _personal_info(self, lines: list[dict], sections: dict[str, list[str]]) -> dict:
        section_text = {text for values in sections.values() for text in values}
        header_lines = [line for line in lines if line["text"] not in section_text][:12]
        text = " | ".join(line["text"] for line in header_lines)
        email, phone, urls = (
            EMAIL_RE.search(text),
            PHONE_RE.search(text),
            URL_RE.findall(text),
        )
        candidates = [
            line
            for line in header_lines
            if not EMAIL_RE.search(line["text"])
            and not PHONE_RE.search(line["text"])
            and not URL_RE.search(line["text"])
            and 1 < len(line["text"].split()) <= 5
        ]
        name = max(candidates, key=lambda item: item["size"], default={"text": ""})[
            "text"
        ]
        result = {
            "name": name,
            "email": email.group(0) if email else "",
            "phone": phone.group(0) if phone else "",
            "location": "",
        }
        linkedin = next((url for url in urls if "linkedin.com" in url.lower()), None)
        website = next((url for url in urls if "linkedin.com" not in url.lower()), None)
        if linkedin:
            result["linkedin"] = linkedin
        if website:
            result["website"] = website
        return result

    def _groups(self, lines: list[str]) -> list[list[str]]:
        groups, current = [], []
        for line in lines:
            begins_after_bullets = (
                current
                and any(DATE_RE.search(item) for item in current)
                and any(BULLET_RE.match(item) for item in current)
                and not DATE_RE.search(line)
                and not BULLET_RE.match(line)
            )
            if begins_after_bullets or (
                DATE_RE.search(line)
                and current
                and any(DATE_RE.search(item) for item in current)
            ):
                groups.append(current)
                current = []
            current.append(line)
        if current:
            groups.append(current)
        return groups

    def _dates(self, lines: list[str]) -> tuple[str, str]:
        match = next(
            (DATE_RE.search(line) for line in lines if DATE_RE.search(line)), None
        )
        return (match.group("start"), match.group("end")) if match else ("", "")

    def _bullets(self, lines: list[str]) -> list[dict]:
        bullets = []
        for line in lines:
            match = BULLET_RE.match(line)
            if match:
                bullets.append(
                    {"id": _id(), "text": _clean(match.group(1)), "order": len(bullets)}
                )
        return bullets

    def _labels(self, lines: list[str]) -> list[str]:
        return [
            line
            for line in lines
            if not DATE_RE.search(line) and not BULLET_RE.match(line)
        ]

    def _experiences(self, lines: list[str]) -> list[dict]:
        entries = []
        for group in self._groups(lines):
            labels, bullets = self._labels(group), self._bullets(group)
            start, end = self._dates(group)
            if labels or bullets:
                entries.append(
                    {
                        "id": _id(),
                        "company": labels[1] if len(labels) > 1 else "",
                        "role": labels[0] if labels else "",
                        "employmentType": "full-time",
                        "location": labels[2] if len(labels) > 2 else "",
                        "startDate": start,
                        "endDate": end,
                        "bullets": bullets,
                    }
                )
        return entries

    def _education(self, lines: list[str]) -> list[dict]:
        entries = []
        for group in self._groups(lines):
            labels = self._labels(group)
            start, end = self._dates(group)
            if labels:
                entries.append(
                    {
                        "id": _id(),
                        "institution": labels[0],
                        "degree": labels[1] if len(labels) > 1 else "",
                        "location": labels[2] if len(labels) > 2 else "",
                        "startDate": start,
                        "endDate": end,
                        "coursework": "",
                    }
                )
        return entries

    def _projects(self, lines: list[str]) -> list[dict]:
        entries = []
        for group in self._groups(lines):
            labels = self._labels(group)
            if labels:
                entries.append(
                    {
                        "id": _id(),
                        "name": labels[0],
                        "subtitle": labels[1] if len(labels) > 1 else "",
                        "bullets": self._bullets(group),
                    }
                )
        return entries

    def _skills(self, lines: list[str]) -> list[dict]:
        categories = []
        for line in lines:
            name, values = line.split(":", 1) if ":" in line else ("Skills", line)
            skills = [
                _clean(value) for value in re.split(r"[,|•]", values) if _clean(value)
            ]
            if skills:
                categories.append(
                    {
                        "id": _id(),
                        "name": _clean(name),
                        "skills": [
                            {"id": _id(), "name": value, "order": index}
                            for index, value in enumerate(skills)
                        ],
                    }
                )
        return categories

    def _custom_sections(self, sections: dict[str, list[str]]) -> list[dict]:
        result = []
        for title, lines in sections.items():
            bullets = self._bullets(lines)
            if bullets:
                result.append({"id": _id(), "title": title, "bullets": bullets})
        return result
