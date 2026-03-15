"""Test resume CRUD endpoints."""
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


def test_list_resumes(auth_headers):
    """Test listing all resumes."""
    response = client.get(
        "/api/resumes",
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert isinstance(data["data"], list)


def test_create_resume(auth_headers):
    """Test creating a new resume."""
    response = client.post(
        "/api/resumes",
        json={"name": "Software Engineer Resume"},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    resume = data["data"]
    assert resume["name"] == "Software Engineer Resume"
    assert "id" in resume
    assert "selectedContent" in resume
    assert "createdAt" in resume
    return resume["id"]


def test_clone_resume(auth_headers):
    """Test cloning a resume."""
    # First create a resume
    create_response = client.post(
        "/api/resumes",
        json={"name": "Original Resume"},
        headers=auth_headers
    )
    original_id = create_response.json()["data"]["id"]
    
    # Clone it
    clone_response = client.post(
        f"/api/resumes/{original_id}/clone",
        json={"newName": "Cloned Resume"},
        headers=auth_headers
    )
    assert clone_response.status_code == 200
    data = clone_response.json()
    assert data["success"] is True
    cloned = data["data"]
    assert cloned["name"] == "Cloned Resume"
    assert cloned["id"] != original_id


def test_delete_resume(auth_headers):
    """Test deleting a resume."""
    # Create a resume
    create_response = client.post(
        "/api/resumes",
        json={"name": "To Delete"},
        headers=auth_headers
    )
    resume_id = create_response.json()["data"]["id"]
    
    # Delete it
    delete_response = client.delete(
        f"/api/resumes/{resume_id}",
        headers=auth_headers
    )
    assert delete_response.status_code == 200
    
    # Verify it's gone
    get_response = client.get(
        f"/api/resumes/{resume_id}",
        headers=auth_headers
    )
    assert get_response.status_code == 404
