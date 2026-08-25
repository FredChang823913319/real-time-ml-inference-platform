import pytest
from fastapi.testclient import TestClient

from app.main import app, get_settings


@pytest.fixture(autouse=True)
def clear_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in [
        "APP_ENV",
        "LOG_LEVEL",
        "SERVICE_NAME",
        "SERVICE_VERSION",
        "VLLM_BASE_URL",
        "REDIS_URL",
        "UPSTREAM_TIMEOUT_SECONDS",
    ]:
        monkeypatch.delenv(key, raising=False)


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


def test_health_live(client: TestClient) -> None:
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_ready(client: TestClient) -> None:
    response = client.get("/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_version_uses_configuration(client: TestClient) -> None:
    response = client.get("/version")
    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == get_settings().service_name
    assert payload["version"] == get_settings().service_version


def test_request_id_generated_when_absent(client: TestClient) -> None:
    response = client.get("/health/live")
    assert response.status_code == 200
    assert "x-request-id" in response.headers
    assert response.headers["x-request-id"].strip()


def test_request_id_propagates_when_valid(client: TestClient) -> None:
    response = client.get("/health/live", headers={"X-Request-ID": "req-123"})
    assert response.status_code == 200
    assert response.headers["x-request-id"] == "req-123"


def test_request_id_rejected_and_replaced(client: TestClient) -> None:
    response = client.get("/health/live", headers={"X-Request-ID": "bad id"})
    assert response.status_code == 200
    assert response.headers["x-request-id"] != "bad id"


def test_validation_error_uses_standard_error_shape(client: TestClient) -> None:
    response = client.get("/health/live?x=1")
    assert response.status_code == 200

    response = client.get("/health/live", params={"limit": "abc"})
    assert response.status_code == 422
    payload = response.json()
    assert payload["error"] == {
        "code": "validation_error",
        "message": "Request validation failed",
        "request_id": payload["error"]["request_id"],
    }


def test_config_defaults_and_env_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("SERVICE_NAME", "demo-service")
    monkeypatch.setenv("SERVICE_VERSION", "9.9.9")
    monkeypatch.setenv("VLLM_BASE_URL", "http://vllm:8000")
    monkeypatch.setenv("REDIS_URL", "redis://redis:6379")
    monkeypatch.setenv("UPSTREAM_TIMEOUT_SECONDS", "42")

    settings = get_settings()
    assert settings.app_env == "production"
    assert settings.log_level == "DEBUG"
    assert settings.service_name == "demo-service"
    assert settings.service_version == "9.9.9"
    assert settings.vllm_base_url == "http://vllm:8000"
    assert settings.redis_url == "redis://redis:6379"
    assert settings.upstream_timeout_seconds == 42


def test_config_typed_values_parse(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("UPSTREAM_TIMEOUT_SECONDS", "7")
    settings = get_settings()
    assert settings.upstream_timeout_seconds == 7
