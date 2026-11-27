import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.repositories.device_repository import InMemoryDeviceRepository


@pytest.fixture
def client():
    app = create_app(InMemoryDeviceRepository())
    with TestClient(app) as test_client:
        yield test_client


def test_http_api_contract_and_offline_alert(client):
    device = {
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": "online",
    }

    assert client.get("/health").json() == {"status": "ok"}
    schema = client.get("/openapi.json").json()
    assert sum(len(methods) for methods in schema["paths"].values()) == 6

    assert client.post("/devices", json=device).status_code == 201
    assert client.post("/devices", json=device).status_code == 409
    assert len(client.get("/devices").json()) == 1
    assert client.get("/devices/RTR-101").status_code == 200
    assert client.get("/devices/missing").status_code == 404
    assert client.patch(
        "/devices/missing/status", json={"status": "offline"}
    ).status_code == 404

    for _ in range(2):
        response = client.patch(
            "/devices/RTR-101/status", json={"status": "offline"}
        )
        assert response.status_code == 200
        assert response.json()["status"] == "offline"

    alerts = client.get("/alerts").json()
    assert len(alerts) == 1
    assert alerts[0]["device_id"] == "RTR-101"

    assert client.post("/devices", json={**device, "ip_address": "::1"}).status_code == 422
    assert client.post("/devices", json={**device, "device_type": "firewall"}).status_code == 422
    assert client.patch(
        "/devices/RTR-101/status", json={"status": "unknown"}
    ).status_code == 422