"""Test authentication endpoints."""


def test_verify_password_success(client, admin_password):
    """Test successful password verification."""
    response = client.post("/api/auth/verify", json={"password": admin_password})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "token" in data["data"]


def test_verify_password_failure(client):
    """Test failed password verification."""
    response = client.post("/api/auth/verify", json={"password": "wrongpassword"})
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is False


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
