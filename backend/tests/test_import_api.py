"""Import preview and commit API tests."""

import fitz


def _pdf_bytes():
    document = fitz.open()
    page = document.new_page()
    lines = [
        ("Jane Example", 20),
        ("jane@example.com | 602-555-0199", 10),
        ("EXPERIENCE", 14),
        ("Engineer", 11),
        ("Acme", 11),
        ("2022 - Present", 10),
        ("- Built APIs", 10),
    ]
    y = 50
    for text, size in lines:
        page.insert_text((50, y), text, fontsize=size)
        y += size + 7
    content = document.tobytes()
    document.close()
    return content


def test_import_preview_and_commit(client, auth_headers):
    preview_response = client.post(
        "/api/import/parse",
        headers=auth_headers,
        files={"file": ("resume.pdf", _pdf_bytes(), "application/pdf")},
    )
    assert preview_response.status_code == 200
    preview = preview_response.json()["data"]
    assert preview["content"]["personalInfo"]["email"] == "jane@example.com"
    assert preview["importId"]

    commit_response = client.post(
        "/api/import/commit",
        headers=auth_headers,
        json={
            "content": preview["content"],
            "duplicateDecisions": {},
            "personalFields": ["name", "email", "phone"],
        },
    )
    assert commit_response.status_code == 200
    library = commit_response.json()["data"]
    assert library["personalInfo"]["email"] == "jane@example.com"
    assert library["experiences"][0]["role"] == "Engineer"


def test_import_rejects_non_pdf(client, auth_headers):
    response = client.post(
        "/api/import/parse",
        headers=auth_headers,
        files={"file": ("resume.txt", b"not a pdf", "text/plain")},
    )
    assert response.status_code == 400
