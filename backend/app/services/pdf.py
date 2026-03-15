"""
PDF generation service using LaTeX
"""
import os
import subprocess
import tempfile
from pathlib import Path
import logging
from jinja2 import Environment, FileSystemLoader, TemplateNotFound

logger = logging.getLogger(__name__)


class PdfService:
    """Service for PDF generation via LaTeX"""

    def __init__(self, template_dir: str = "./templates", timeout: int = 30):
        self.template_dir = template_dir
        self.timeout = timeout
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def generate_pdf(self, resume_id: str, resume_data: dict, content_library: dict) -> bytes:
        """
        Generate PDF from resume config and content library
        
        Args:
            resume_id: Resume configuration ID
            resume_data: Resume config with selectedContent
            content_library: Full content library
            
        Returns:
            PDF as bytes
        """
        try:
            # Merge library content with selections
            merged_content = self._merge_content(resume_data, content_library)
            
            # Render LaTeX from template
            latex_content = self._render_template(merged_content)
            
            # Compile to PDF
            pdf_bytes = self._compile_pdf(latex_content)
            
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"PDF generation failed: {e}")
            raise

    def _merge_content(self, resume_data: dict, content_library: dict) -> dict:
        """
        Merge content library with resume selections
        Returns only selected content in chosen order
        """
        selected = resume_data.get("selectedContent", {})
        merged = {
            "personalInfo": content_library.get("personalInfo", {}),
            "education": [],
            "experiences": [],
            "projects": [],
            "skills": [],
            "customSections": []
        }

        # Education
        edu_ids = set(selected.get("educationIds", []))
        merged["education"] = [
            e for e in content_library.get("education", [])
            if e["id"] in edu_ids
        ]

        # Experiences
        exp_map = {e["id"]: e for e in selected.get("experienceIds", [])}
        for exp in content_library.get("experiences", []):
            if exp["id"] in exp_map:
                selected_bullets = exp_map[exp["id"]].get("bulletIds", [])
                filtered_bullets = [b for b in exp.get("bullets", []) if b["id"] in selected_bullets]
                exp_copy = exp.copy()
                exp_copy["bullets"] = filtered_bullets
                merged["experiences"].append(exp_copy)

        # Projects
        proj_map = {p["id"]: p for p in selected.get("projectIds", [])}
        for proj in content_library.get("projects", []):
            if proj["id"] in proj_map:
                selected_bullets = proj_map[proj["id"]].get("bulletIds", [])
                filtered_bullets = [b for b in proj.get("bullets", []) if b["id"] in selected_bullets]
                proj_copy = proj.copy()
                proj_copy["bullets"] = filtered_bullets
                merged["projects"].append(proj_copy)

        # Skills
        skill_map = {s["categoryId"]: s for s in selected.get("skillIds", [])}
        for cat in content_library.get("skills", []):
            if cat["id"] in skill_map:
                selected_skill_ids = skill_map[cat["id"]].get("skillIds", [])
                filtered_skills = [s for s in cat.get("skills", []) if s["id"] in selected_skill_ids]
                cat_copy = cat.copy()
                cat_copy["skills"] = filtered_skills
                merged["skills"].append(cat_copy)

        # Custom Sections
        custom_map = {c["id"]: c for c in selected.get("customSectionIds", [])}
        for sec in content_library.get("customSections", []):
            if sec["id"] in custom_map:
                selected_bullets = custom_map[sec["id"]].get("bulletIds", [])
                filtered_bullets = [b for b in sec.get("bullets", []) if b["id"] in selected_bullets]
                sec_copy = sec.copy()
                sec_copy["bullets"] = filtered_bullets
                merged["customSections"].append(sec_copy)

        return merged

    def _render_template(self, content: dict) -> str:
        """Render Jinja2 template with content"""
        try:
            template = self.env.get_template("resume.tex.j2")
            # Escape LaTeX special chars before rendering
            content = self._escape_latex_content(content)
            latex = template.render(**content)
            return latex
        except TemplateNotFound:
            logger.error("Template resume.tex.j2 not found")
            raise

    def _compile_pdf(self, latex_content: str) -> bytes:
        """Compile LaTeX to PDF using pdflatex"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tex_file = Path(tmpdir) / "resume.tex"
            pdf_file = Path(tmpdir) / "resume.pdf"
            
            # Write LaTeX content
            tex_file.write_text(latex_content)
            
            try:
                # Run pdflatex
                result = subprocess.run(
                    [
                        "pdflatex",
                        "-interaction=nonstopmode",
                        "-output-directory",
                        tmpdir,
                        str(tex_file)
                    ],
                    timeout=self.timeout,
                    capture_output=True,
                    text=True
                )
                
                if result.returncode != 0:
                    # Try to extract useful error from log
                    error_msg = self._parse_latex_error(result.stdout)
                    raise RuntimeError(f"LaTeX compilation failed: {error_msg}")
                
                # Read generated PDF
                if not pdf_file.exists():
                    raise RuntimeError("PDF file was not generated")
                
                return pdf_file.read_bytes()
                
            except subprocess.TimeoutExpired:
                raise RuntimeError(f"LaTeX compilation timed out after {self.timeout}s")

    def _escape_latex_content(self, content: dict) -> dict:
        """Recursively escape LaTeX special characters in all string fields"""
        if isinstance(content, dict):
            return {k: self._escape_latex_content(v) for k, v in content.items()}
        elif isinstance(content, list):
            return [self._escape_latex_content(item) for item in content]
        elif isinstance(content, str):
            return self._escape_latex_string(content)
        return content

    def _escape_latex_string(self, text: str) -> str:
        """Escape LaTeX special characters"""
        replacements = [
            ("\\", "\\textbackslash{}"),
            ("{", "\\{"),
            ("}", "\\}"),
            ("&", "\\&"),
            ("%", "\\%"),
            ("$", "\\$"),
            ("#", "\\#"),
            ("_", "\\_"),
            ("~", "\\textasciitilde{}"),
            ("^", "\\textasciicircum{}")
        ]
        for char, escaped in replacements:
            text = text.replace(char, escaped)
        return text

    def _parse_latex_error(self, latex_log: str) -> str:
        """Extract useful error message from LaTeX log"""
        lines = latex_log.split("\n")
        for i, line in enumerate(lines):
            if "Error" in line or "error" in line:
                return line.strip()
        return "Unknown LaTeX error"
