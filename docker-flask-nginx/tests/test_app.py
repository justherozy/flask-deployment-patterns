import importlib

import pytest


@pytest.fixture()
def client(monkeypatch):
    """A test client for the app, with APP_ENV set before the app is imported."""
    monkeypatch.setenv("APP_ENV", "test")
    import app as app_module

    importlib.reload(app_module)  # APP_ENV is read once, at import time
    app_module.app.config.update(TESTING=True)
    return app_module.app.test_client()


def test_home_returns_greeting_and_environment(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Hello from my Docker container!" in response.data
    assert b"Environment:test" in response.data


def test_health_returns_healthy_json(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_unknown_route_returns_404(client):
    assert client.get("/does-not-exist").status_code == 404
