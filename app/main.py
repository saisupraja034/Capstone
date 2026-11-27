import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import __version__
from app.db.collections import ensure_indexes
from app.db.mongo import close_mongo_client, get_db as get_mongo_db
from app.repositories.device_repository import DeviceRepository, InMemoryDeviceRepository
from app.repositories.mongo_device_repository import MongoDeviceRepository
from app.routes.devices import router
from app.services.device_service import DeviceService


def create_app(repository: DeviceRepository | None = None) -> FastAPI:
	repository_mode = os.getenv("NETPULSE_REPOSITORY", "memory").lower()
	if repository_mode not in {"memory", "mysql", "mongodb", "mongo"}:
		raise ValueError(f"Unsupported NETPULSE_REPOSITORY: {repository_mode}")

	mysql_mode = repository is None and repository_mode == "mysql"
	mongodb_mode = repository is None and repository_mode in {"mongodb", "mongo"}
	if repository is None and not mysql_mode and not mongodb_mode:
		repository = InMemoryDeviceRepository()

	@asynccontextmanager
	async def lifespan(application: FastAPI) -> AsyncIterator[None]:
		try:
			if application.state.mongodb_mode:
				database = get_mongo_db()
				ensure_indexes(database)
				application.state.device_service = DeviceService(
					MongoDeviceRepository(database)
				)
			yield
		finally:
			if application.state.mongodb_mode:
				close_mongo_client()

	application = FastAPI(
		title="NetPulse",
		version=__version__,
		description="Modular network device monitoring API",
		lifespan=lifespan,
	)
	application.state.mysql_mode = mysql_mode
	application.state.mongodb_mode = mongodb_mode
	application.state.device_service = (
		DeviceService(repository) if repository is not None else None
	)
	application.include_router(router)
	return application


app = create_app()