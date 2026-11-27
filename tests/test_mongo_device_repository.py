from datetime import datetime, timezone

import mongomock
import pytest
from fastapi.testclient import TestClient

from app.db import mongo
from app.db.collections import ensure_indexes
from app.errors import DeviceAlreadyExistsError, DeviceNotFoundError
from app.main import create_app
from app.models import AlertResponse, DeviceCreate, DeviceResponse
from app.repositories.mongo_device_repository import MongoDeviceRepository
from app.services.device_service import DeviceService


@pytest.fixture
def mongo_database():
    client = mongomock.MongoClient(tz_aware=True)
    database = client["netpulse_test"]
    yield database
    client.close()


def make_device(device_id: str = "RTR-101") -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id,
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
    )


def test_mongo_client_is_reused_and_closed(monkeypatch):
    clients = []

    class FakeClient:
        def __init__(self):
            self.closed = False

        def __getitem__(self, name):
            return name

        def close(self):
            self.closed = True

    def make_client(uri, tz_aware):
        assert uri == "mongodb://test"
        assert tz_aware is True
        client = FakeClient()
        clients.append(client)
        return client

    monkeypatch.setattr(mongo, "_client", None)
    monkeypatch.setattr(mongo, "MONGODB_URI", "mongodb://test")
    monkeypatch.setattr(mongo, "MongoClient", make_client)

    first = mongo.get_mongo_client()
    assert mongo.get_mongo_client() is first
    assert mongo.get_db() == "netpulse_db"
    mongo.close_mongo_client()
    assert first.closed
    assert mongo._client is None
    assert mongo.get_mongo_client() is not first
    mongo.close_mongo_client()
    assert len(clients) == 2


def test_indexes_are_idempotent_and_enforce_unique_device_ids(mongo_database):
    ensure_indexes(mongo_database)
    ensure_indexes(mongo_database)

    assert "devices" in mongo_database.list_collection_names()
    assert "alerts" in mongo_database.list_collection_names()
    assert mongo_database.devices.index_information()["device_id_1"]["unique"]
    assert "device_id_1" in mongo_database.alerts.index_information()
    assert "timestamp_1" in mongo_database.alerts.index_information()


def test_mongo_repository_contract_and_legacy_location(mongo_database):
    ensure_indexes(mongo_database)
    repository = MongoDeviceRepository(mongo_database)
    service = DeviceService(repository)

    registered = service.register(make_device())
    assert registered.location is None
    assert "_id" not in registered.model_dump()
    assert "location" not in mongo_database.devices.find_one(
        {"device_id": "RTR-101"}
    )
    assert service.get("RTR-101").location is None
    assert len(service.list()) == 1

    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device())
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", "offline")

    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    alerts = service.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == "RTR-101"
    assert alerts[0].timestamp.utcoffset().total_seconds() == 0

    located_device = make_device("RTR-103").model_copy(
        update={"location": "North branch"}
    )
    service.register(located_device)
    assert service.get("RTR-103").location == "North branch"

    mongo_database.devices.insert_one(
        {
            "device_id": "RTR-102",
            "name": "Legacy Switch",
            "device_type": "switch",
            "ip_address": "192.168.10.2",
            "status": "online",
        }
    )
    legacy = service.get("RTR-102")
    assert legacy.location is None
    assert "_id" not in legacy.model_dump()
    assert repository.update_status("missing", "offline") is None


def test_duplicate_key_is_translated_by_repository(mongo_database):
    ensure_indexes(mongo_database)
    repository = MongoDeviceRepository(mongo_database)
    device = DeviceResponse(**make_device().model_dump())

    repository.add_device(device)

    with pytest.raises(DeviceAlreadyExistsError):
        repository.add_device(device)


def test_alert_repository_round_trip_is_utc(mongo_database):
    ensure_indexes(mongo_database)
    repository = MongoDeviceRepository(mongo_database)
    timestamp = datetime.now(timezone.utc)
    timestamp = timestamp.replace(microsecond=(timestamp.microsecond // 1000) * 1000)
    alert = AlertResponse(
        device_id="RTR-101",
        message="Device RTR-101 transitioned from online to offline.",
        timestamp=timestamp,
    )

    repository.save_alert(alert)

    stored = repository.list_alerts()
    assert stored == [alert]
    assert stored[0].timestamp.utcoffset().total_seconds() == 0


def test_mongodb_startup_initializes_indexes_and_serves_requests(monkeypatch):
    client = mongomock.MongoClient(tz_aware=True)
    database = client["netpulse_startup_test"]
    closed: list[bool] = []
    monkeypatch.setenv("NETPULSE_REPOSITORY", "mongodb")
    monkeypatch.setattr("app.main.get_mongo_db", lambda: database)
    monkeypatch.setattr("app.main.close_mongo_client", lambda: closed.append(True))

    for _ in range(2):
        with TestClient(create_app()) as api:
            assert api.get("/health").json() == {"status": "ok"}
            assert database.devices.index_information()["device_id_1"]["unique"]
            assert "device_id_1" in database.alerts.index_information()
            assert "timestamp_1" in database.alerts.index_information()

            if not api.get("/devices").json():
                payload = make_device().model_dump(mode="json")
                assert api.post("/devices", json=payload).status_code == 201
                for _ in range(2):
                    response = api.patch(
                        "/devices/RTR-101/status", json={"status": "offline"}
                    )
                    assert response.status_code == 200
                assert len(api.get("/alerts").json()) == 1
            else:
                assert len(api.get("/alerts").json()) == 1

    assert closed == [True, True]
    client.close()