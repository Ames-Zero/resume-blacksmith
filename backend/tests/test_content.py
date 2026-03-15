"""Test content library endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


@pytest.fixture
def auth_headers():
    """Get authentication headers for tests."""
    response = client.post(
        "/api/auth/verify",
        json={"password": "changeme"}
    )
    token = response.json()["data"]["token"]
    return {"Authorization": f"Bearer {token}"}


def test_get_content_library_empty(auth_headers):
    """Test fetching empty content library."""
    response = client.get(
        "/api/content-library",
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    library = data["data"]
    assert "personalInfo" in library
    assert "education" in library
    assert "experiences" in library
    assert "projects" in library
    assert "skills" in library
    assert "customSections" in library


def test_update_content_library(auth_headers):
    """Test updating content library."""
    update_data = {
        "personalInfo": {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "555-1234",
            "location": "San Francisco, CA"
        },
        "education": [],
        "experiences": [],
        "projects": [],
        "skills": [],
        "customSections": []
    }
    
    response = client.put(
        "/api/content-library",
        json=update_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    
    # Verify update
    get_response = client.get(
        "/api/content-library",
        headers=auth_headers
    )
    get_data = get_response.json()
    assert get_data["data"]["personalInfo"]["name"] == "John Doe"
