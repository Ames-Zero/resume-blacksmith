"""Pytest configuration and fixtures."""
import os
import pytest
from app.config import settings


@pytest.fixture(scope="session", autouse=True)
def setup_test_env():
    """Setup test environment before running tests."""
    os.environ["ADMIN_PASSWORD"] = "changeme"
    os.environ["MONGODB_URI"] = "mongodb://localhost:27017/test-resume-blacksmith"
    os.environ["SECRET_KEY"] = "test-secret-key"
    yield
