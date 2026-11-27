from datetime import datetime, timezone
from typing import Any

from pymongo import ASCENDING
from pymongo.database import Database

from app.config import ALERTS_COLLECTION, DEVICES_COLLECTION
from app.models import AlertResponse, DeviceCreate, DeviceResponse


def ensure_indexes(db: Database) -> None:
    devices = db[DEVICES_COLLECTION]
    alerts = db[ALERTS_COLLECTION]
    devices.create_index(
        [("device_id", ASCENDING)], unique=True, name="device_id_1"
    )
    alerts.create_index([("device_id", ASCENDING)], name="device_id_1")
    alerts.create_index([("timestamp", ASCENDING)], name="timestamp_1")


def device_to_document(device: DeviceCreate | DeviceResponse) -> dict[str, Any]:
    return device.model_dump(mode="json", exclude_none=True)


def device_from_document(document: dict[str, Any]) -> DeviceResponse:
    return DeviceResponse(
        device_id=document["device_id"],
        name=document["name"],
        device_type=document["device_type"],
        ip_address=document["ip_address"],
        location=document.get("location"),
        status=document["status"],
    )


def alert_to_document(alert: AlertResponse) -> dict[str, Any]:
    return alert.model_dump()


def alert_from_document(document: dict[str, Any]) -> AlertResponse:
    timestamp = document["timestamp"]
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    else:
        timestamp = timestamp.astimezone(timezone.utc)
    return AlertResponse(
        device_id=document["device_id"],
        message=document["message"],
        timestamp=timestamp,
    )