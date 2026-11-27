from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.mongo_device_repository import MongoDeviceRepository
from app.repositories.mysql_device_repository import MySqlDeviceRepository
from app.repositories.protocols import DeviceRepository
from app.services.device_service import DeviceService


def get_repository(
    request: Request, db: Session | None = Depends(get_db)
) -> DeviceRepository:
    if request.app.state.mysql_mode:
        if db is None:
            raise RuntimeError("MySQL storage is enabled but no database session exists.")
        return MySqlDeviceRepository(db)
    if request.app.state.mongodb_mode:
        return MongoDeviceRepository(request.app.state.mongo_database)
    return request.app.state.repository


def get_device_service(
    repository: DeviceRepository = Depends(get_repository),
) -> DeviceService:
    return DeviceService(repository)