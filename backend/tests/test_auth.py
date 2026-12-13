"""Test authentication endpoints and protected routes."""

from datetime import datetime, timedelta, timezone

import jwt

from app.config import get_settings


def test_verify_password_success(auth_client, admin_password):
    """A correct password returns an expiring bearer token."""
    response = auth_client.post("/api/auth/login", json={"password": admin_password})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["tokenType"] == "Bearer"
    assert data["data"]["expiresIn"] == 28800
    assert data["data"]["accessToken"]

def test_verify_password_success(client, admin_password):
    """Test successful password verification."""
    response = client.post("/api/auth/login", json={"password": admin_password})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "accessToken" in data["data"]

def test_verify_password_failure(auth_client):
    response = auth_client.post("/api/auth/login", json={"password": "wrongpassword"})
    assert response.status_code == 401


def test_session_accepts_valid_token(auth_client, admin_password):
    login = auth_client.post("/api/auth/login", json={"password": admin_password})
    token = login.json()["data"]["accessToken"]
    response = auth_client.get(
        "/api/auth/session", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["data"]["authenticated"] is True


def test_protected_endpoint_requires_token(auth_client):
    response = auth_client.get("/api/resumes")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_protected_endpoint_rejects_tampered_token(auth_client, admin_password):
    login = auth_client.post("/api/auth/login", json={"password": admin_password})
    token = login.json()["data"]["accessToken"]
    response = auth_client.get(
        "/api/resumes", headers={"Authorization": f"Bearer {token}tampered"}
    )
    assert response.status_code == 401


def test_protected_endpoint_rejects_expired_token(auth_client):
    settings = get_settings()
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": "admin",
            "iss": "resume-blacksmith",
            "iat": now - timedelta(hours=2),
            "exp": now - timedelta(hours=1),
        },
        settings.secret_key,
        algorithm="HS256",
    )
    response = auth_client.get(
        "/api/resumes", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 401


def test_login_rate_limit(auth_client):
    for _ in range(10):
        response = auth_client.post(
            "/api/auth/login", json={"password": "wrongpassword"}
        )
        assert response.status_code == 401
    response = auth_client.post("/api/auth/login", json={"password": "wrongpassword"})
    assert response.status_code == 429
    assert response.headers["retry-after"] == "60"
def test_verify_password_failure(client):
    """Test failed password verification."""
    response = client.post("/api/auth/login", json={"password": "wrongpassword"})
    assert response.status_code == 401


def test_health_check(auth_client):
    """Test health check endpoint."""
    response = auth_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
