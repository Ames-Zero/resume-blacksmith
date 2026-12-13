"""Unit tests for local PDF resume parsing."""

import fitz
import pytest

from app.services import ImportService


def _make_pdf(path, lines):
    document = fitz.open()
    page = document.new_page()
    y = 50
    for text, size in lines:
        page.insert_text((50, y), text, fontsize=size)
        y += size + 7
    document.save(path)
    document.close()


def test_parse_pdf_extracts_structured_content(tmp_path):
    path = tmp_path / "resume.pdf"
    _make_pdf(
        path,
        [
            ("Jane Example", 20),
            ("jane@example.com | 602-555-0199", 10),
            ("EXPERIENCE", 14),
            ("Software Engineer", 11),
            ("Acme Corp", 11),
            ("Jan 2022 - Present", 10),
            ("- Built reliable APIs", 10),
            ("EDUCATION", 14),
            ("Arizona State University", 11),
            ("B.S. Computer Science", 11),
            ("2018 - 2022", 10),
            ("SKILLS", 14),
            ("Languages: Python, TypeScript", 10),
        ],
    )

    result = ImportService().parse_file(str(path), "pdf")

    assert result["content"]["personalInfo"]["email"] == "jane@example.com"
    assert result["content"]["experiences"][0]["role"] == "Software Engineer"
    assert (
        result["content"]["experiences"][0]["bullets"][0]["text"]
        == "Built reliable APIs"
    )
    assert (
        result["content"]["education"][0]["institution"] == "Arizona State University"
    )
    assert result["content"]["skills"][0]["skills"][0]["name"] == "Python"


def test_parse_pdf_rejects_image_only_document(tmp_path):
    path = tmp_path / "scan.pdf"
    document = fitz.open()
    document.new_page()
    document.save(path)
    document.close()

    with pytest.raises(ValueError, match="No readable text"):
        ImportService().parse_file(str(path), "pdf")
