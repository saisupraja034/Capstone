from pymongo import ASCENDING, ReturnDocument
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import DuplicateKeyError

from app.config import ALERTS_COLLECTION, DEVICES_COLLECTION
from app.db.collections import (
    alert_document,
    device_document,
    document_to_alert,
    document_to_device,
)
from app.models import AlertResponse, DeviceResponse, DeviceStatus
from app.repositories.protocols import DeviceRepository
from app.services.errors import DeviceAlreadyExistsError


class MongoDeviceRepository(DeviceRepository):
    def __init__(self, database: Database) -> None:
        self.devices: Collection = database[DEVICES_COLLECTION]
        self.alerts: Collection = database[ALERTS_COLLECTION]

    def add_device(self, device: DeviceResponse) -> DeviceResponse:
        try:
            self.devices.insert_one(device_document(device))
        except DuplicateKeyError as exc:
            raise DeviceAlreadyExistsError(device.device_id) from exc
        return device.model_copy(deep=True)

    def list_devices(self) -> list[DeviceResponse]:
        documents = self.devices.find().sort("device_id", ASCENDING)
        return [document_to_device(document) for document in documents]

    def get_device(self, device_id: str) -> DeviceResponse | None:
        document = self.devices.find_one({"device_id": device_id})
        return document_to_device(document) if document is not None else None

    def update_status(
        self, device_id: str, status: DeviceStatus
    ) -> DeviceResponse | None:
        document = self.devices.find_one_and_update(
            {"device_id": device_id},
            {"$set": {"status": status}},
            return_document=ReturnDocument.AFTER,
        )
        return document_to_device(document) if document is not None else None

    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        self.alerts.insert_one(alert_document(alert))
        return alert.model_copy(deep=True)

    def list_alerts(self) -> list[AlertResponse]:
        documents = self.alerts.find().sort("timestamp", ASCENDING)
        return [document_to_alert(document) for document in documents]