"""Test authentication endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_verify_password_success():
    """Test successful password verification."""
    response = client.post(
        "/api/auth/verify",
        json={"password": "changeme"}  # Default test password
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "token" in data["data"]


def test_verify_password_failure():
    """Test failed password verification."""
    response = client.post(
        "/api/auth/verify",
        json={"password": "wrongpassword"}
    )
    assert response.status_code == 401
    data = response.json()
    assert data["success"] is False


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
