"""
Import/parsing service for PDF and LaTeX files
"""
import logging
import fitz  # PyMuPDF
import pdfplumber
from pathlib import Path
import re

logger = logging.getLogger(__name__)


class ImportService:
    """Service for parsing and extracting resume content from files"""

    def parse_file(self, file_path: str, file_type: str) -> dict:
        """
        Parse resume file and extract structure
        
        Args:
            file_path: Path to uploaded file
            file_type: 'pdf', 'tex', or 'docx'
            
        Returns:
            Partially filled ContentLibrary structure
        """
        if file_type == "tex":
            return self._parse_latex(file_path)
        elif file_type == "pdf":
            return self._parse_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def _parse_latex(self, file_path: str) -> dict:
        """Parse LaTeX resume"""
        try:
            content = Path(file_path).read_text(encoding='utf-8')
            parsed = {
                "personalInfo": self._extract_latex_header(content),
                "education": self._extract_latex_section(content, "education"),
                "experiences": self._extract_latex_section(content, "experience|work"),
                "projects": self._extract_latex_section(content, "projects"),
                "skills": self._extract_latex_skills(content),
                "customSections": []
            }
            return parsed
        except Exception as e:
            logger.error(f"LaTeX parsing failed: {e}")
            raise

    def _parse_pdf(self, file_path: str) -> dict:
        """Parse PDF resume using heuristics"""
        try:
            text = ""
            with fitz.open(file_path) as pdf:
                for page in pdf:
                    text += page.get_text()
            
            # Use pdfplumber for more detailed extraction
            with pdfplumber.open(file_path) as pdf:
                tables = []
                for page in pdf.pages:
                    if page.tables:
                        tables.extend(page.tables)
            
            parsed = {
                "personalInfo": self._extract_pdf_header(text),
                "education": self._extract_pdf_section(text, r"education|Qualification"),
                "experiences": self._extract_pdf_section(text, r"experience|work|employment"),
                "projects": self._extract_pdf_section(text, r"projects?|portfolio"),
                "skills": self._extract_pdf_skills(text),
                "customSections": []
            }
            return parsed
        except Exception as e:
            logger.error(f"PDF parsing failed: {e}")
            raise

    def _extract_latex_header(self, content: str) -> dict:
        """Extract personal info from LaTeX content"""
        header = {
            "name": "",
            "email": "",
            "phone": "",
            "location": ""
        }
        
        # Try to find name from \textbf or title commands
        name_match = re.search(r'\\textbf\{([^}]+)\}', content)
        if name_match:
            header["name"] = name_match.group(1).strip()
        
        # Find email (often in braces)
        email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', content)
        if email_match:
            header["email"] = email_match.group(1)
        
        # Find phone (pattern matching)
        phone_match = re.search(r'[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}', content)
        if phone_match:
            header["phone"] = phone_match.group(0)
        
        return header

    def _extract_latex_section(self, content: str, section_name: str) -> list:
        """Extract section content from LaTeX"""
        # Simplified extraction - returns empty for now
        # Full implementation would parse \section, \subsection, \item commands
        return []

    def _extract_latex_skills(self, content: str) -> list:
        """Extract skills from LaTeX"""
        return []

    def _extract_pdf_header(self, text: str) -> dict:
        """Extract personal info from PDF text"""
        header = {
            "name": "",
            "email": "",
            "phone": "",
            "location": ""
        }
        
        lines = text.split("\n")
        # First non-empty line is often the name
        for line in lines[:5]:
            if line.strip() and len(line.strip()) < 100:
                header["name"] = line.strip()
                break
        
        # Find email
        email_match = re.search(r'([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', text)
        if email_match:
            header["email"] = email_match.group(1)
        
        # Find phone
        phone_match = re.search(r'[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}', text)
        if phone_match:
            header["phone"] = phone_match.group(0)
        
        return header

    def _extract_pdf_section(self, text: str, section_pattern: str) -> list:
        """Extract section from PDF using heuristics"""
        # Placeholder - returns empty
        # Would require more sophisticated parsing
        return []

    def _extract_pdf_skills(self, text: str) -> list:
        """Extract skills from PDF"""
        return []
