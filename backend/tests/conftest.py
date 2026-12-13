"""Pytest configuration and fixtures."""

import os
from uuid import uuid4

import pytest
from argon2 import PasswordHasher
from fastapi.testclient import TestClient

from app.config import get_settings
from app.db import drop_database
from app.main import app
from app.routers.auth import _login_attempts


@pytest.fixture
def admin_password():
    return "test-password"


@pytest.fixture
def client(monkeypatch, admin_password):
    """Start the app with an isolated database and clean it up after the test."""
    database_name = f"test-resume-blacksmith-{uuid4().hex}"
    database_name = f"test-rb-{uuid4().hex[:20]}"
    monkeypatch.setenv("ADMIN_PASSWORD_HASH", PasswordHasher().hash(admin_password))
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-that-is-at-least-32-characters")
    monkeypatch.setenv(
        "MONGODB_URI", os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    )
    monkeypatch.setenv("MONGODB_DATABASE", database_name)
    get_settings.cache_clear()
    _login_attempts.clear()
    try:
        with TestClient(app) as test_client:
            try:
                yield test_client
            finally:
                drop_database(database_name)
    finally:
        get_settings.cache_clear()


@pytest.fixture
def auth_client(monkeypatch, admin_password):
    """Create a client for endpoints that do not require a live database."""
    monkeypatch.setenv("ADMIN_PASSWORD_HASH", PasswordHasher().hash(admin_password))
    monkeypatch.setenv("SECRET_KEY", "test-secret-key-that-is-at-least-32-characters")
    get_settings.cache_clear()
    _login_attempts.clear()
    try:
        # Not entering the TestClient context intentionally skips the database lifespan.
        yield TestClient(app)
    finally:
        get_settings.cache_clear()


@pytest.fixture
def auth_headers(client, admin_password):
    response = client.post("/api/auth/login", json={"password": admin_password})
    token = response.json()["data"]["accessToken"]
    return {"Authorization": f"Bearer {token}"}
