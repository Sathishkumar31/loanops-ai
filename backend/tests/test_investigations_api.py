
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import investigations as investigations_api

client = TestClient(app)


def test_resolve_exception_success(monkeypatch):
    exception_id = "f414455a-d637-523e-a466-216b9e0dd951"

    def fake_resolve_exception(exception_id, resolution):
        return {
            "exception_id": str(exception_id),
            "loan_id": "LOAN-API-TEST-001",
            "case_id": None,
            "status": "resolved",
            "resolution": resolution,
            "already_resolved": False,
        }

    monkeypatch.setattr(
        investigations_api,
        "resolve_exception",
        fake_resolve_exception,
    )

    response = client.post(
        f"/api/v1/exceptions/{exception_id}/resolve",
        json={"resolution": "Documents manually verified"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "resolved"
    assert response.json()["resolution"] == "Documents manually verified"


def test_resolve_exception_invalid_resolution():
    exception_id = "f414455a-d637-523e-a466-216b9e0dd951"

    response = client.post(
        f"/api/v1/exceptions/{exception_id}/resolve",
        json={"resolution": "No"},
    )

    assert response.status_code == 422


def test_resolve_unknown_exception_returns_404(monkeypatch):
    exception_id = "f414455a-d637-523e-a466-216b9e0dd951"

    monkeypatch.setattr(
        investigations_api,
        "resolve_exception",
        lambda exception_id, resolution: None,
    )

    response = client.post(
        f"/api/v1/exceptions/{exception_id}/resolve",
        json={"resolution": "No matching exception found"},
    )

    assert response.status_code == 404
