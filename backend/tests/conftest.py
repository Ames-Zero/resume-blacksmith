"""Pytest configuration and fixtures."""

import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.db import get_db
from app.main import app


@pytest.fixture
def admin_password():
    return "test-password"


@pytest.fixture
def client(monkeypatch, admin_password):
    """Start the app with an isolated database and clean it up after the test."""
    database_name = f"test-resume-blacksmith-{uuid4().hex}"
    monkeypatch.setenv("ADMIN_PASSWORD", admin_password)
    monkeypatch.setenv(
        "MONGODB_URI", os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    )
    monkeypatch.setenv("MONGODB_DATABASE", database_name)
    get_settings.cache_clear()
    try:
        with TestClient(app) as test_client:
            try:
                yield test_client
            finally:
                get_db().client.drop_database(database_name)
    finally:
        get_settings.cache_clear()


@pytest.fixture
def auth_headers(client, admin_password):
    response = client.post("/api/auth/verify", json={"password": admin_password})
    token = response.json()["data"]["token"]
    return {"Authorization": f"Bearer {token}"}
