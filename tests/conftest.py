"""
pytest configuration and shared fixtures for multi-cloud DevOps POC tests.
"""

import sys
import pytest
from pathlib import Path

# Ensure app and database modules are importable
repo_root = Path(__file__).parent.parent
sys.path.insert(0, str(repo_root))

from app.crm_api.main import app as flask_app


@pytest.fixture
def client():
    """Flask test client."""
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c


@pytest.fixture(autouse=True)
def reset_stores():
    """Reset in-memory data stores between tests."""
    from app.crm_api import main as m
    m._contacts.clear()
    m._campaigns.clear()
    yield
    m._contacts.clear()
    m._campaigns.clear()


@pytest.fixture
def sample_contact():
    return {
        "email": "test@example.com",
        "first_name": "Test",
        "last_name": "User",
        "company": "Digital Marketing Co",
        "source": "email",
    }


@pytest.fixture
def sample_campaign():
    return {
        "name": "Spring Email Campaign",
        "type": "email",
        "budget": 5000.0,
    }
