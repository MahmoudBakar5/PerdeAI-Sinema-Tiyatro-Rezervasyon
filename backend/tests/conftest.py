import os

os.environ.setdefault("PERDEAI_PBKDF2_ITERATIONS", "1000")  # testler hızlı çalışsın
os.environ.setdefault("PERDEAI_SECRET_KEY", "test-anahtari")

import pytest
from fastapi.testclient import TestClient

from app.core.database import DatabaseManager
from app.main import app


@pytest.fixture()
def client(tmp_path):
    """Her test kendi geçici veritabanını kullanır."""
    DatabaseManager.reset_instance()
    DatabaseManager(tmp_path / "test.db")
    with TestClient(app) as test_client:
        yield test_client
    DatabaseManager.reset_instance()


def login(client: TestClient, username: str, password: str) -> dict[str, str]:
    response = client.post("/api/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['token']}"}


@pytest.fixture()
def demo(client):
    return login(client, "demo", "123456")


@pytest.fixture()
def admin(client):
    return login(client, "admin", "a12345")
