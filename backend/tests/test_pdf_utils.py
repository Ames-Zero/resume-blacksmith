"""Test LaTeX escaping utility."""
from app.services.pdf import PdfService


def test_escape_latex_content():
    """Test LaTeX special character escaping."""
    service = PdfService()
    
    test_cases = [
        ("Hello & goodbye", "Hello \\& goodbye"),
        ("50% complete", "50\\% complete"),
        ("$100 spent", "\\$100 spent"),
        ("Job_title", "Job\\_title"),
        ("First~Last", "First\\textasciitilde Last"),
        ("10^th place", "10\\textasciicircum th place"),
        ("Normal text", "Normal text"),
        ("Multiple & symbols & here", "Multiple \\& symbols \\& here"),
    ]
    
    for input_text, expected in test_cases:
        result = service._escape_latex_content(input_text)
        assert result == expected, f"Failed for: {input_text}"
