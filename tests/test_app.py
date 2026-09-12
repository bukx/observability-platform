import os

from fastapi.testclient import TestClient

os.environ["OTEL_EXPORTER_ENABLED"] = "false"

from src.main import app  # noqa: E402


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_metrics_endpoint_exposes_prometheus_metrics():
    client.get("/health")

    response = client.get("/metrics")

    assert response.status_code == 200
    assert "http_requests_total" in response.text
    assert "http_request_duration_seconds_bucket" in response.text


def test_toggle_chaos_rejects_unknown_mode():
    response = client.post("/chaos/not-a-mode?enable=true")

    assert response.status_code == 400
    assert response.json()["detail"] == "Unknown mode: not-a-mode"
