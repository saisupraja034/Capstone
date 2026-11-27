import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import __version__
from app.config import STORAGE_BACKEND
from app.db.collections import ensure_indexes
from app.db.mongo import close_client, get_db as get_mongo_db
from app.repositories.device_repository import InMemoryDeviceRepository
from app.repositories.protocols import DeviceRepository
from app.routes.devices import router
from app.services.device_service import DeviceService


def create_app(
	repository: DeviceRepository | None = None,
	*,
	storage_backend: str | None = None,
) -> FastAPI:
	if repository is not None and storage_backend is None:
		repository_mode = "memory"
	else:
		repository_mode = (
			storage_backend
			or os.getenv("NETPULSE_STORAGE")
			or os.getenv("NETPULSE_REPOSITORY")
			or STORAGE_BACKEND
		).strip().lower()
	if repository_mode == "mongodb":
		repository_mode = "mongo"
	if repository_mode not in {"memory", "mysql", "mongo"}:
		raise ValueError(f"Unsupported storage backend: {repository_mode}")

	mysql_mode = repository is None and repository_mode == "mysql"
	mongodb_mode = repository is None and repository_mode == "mongo"
	if repository is None and not mysql_mode and not mongodb_mode:
		repository = InMemoryDeviceRepository()

	@asynccontextmanager
	async def lifespan(application: FastAPI) -> AsyncIterator[None]:
		try:
			if application.state.mongodb_mode:
				database = get_mongo_db()
				ensure_indexes(database)
				application.state.mongo_database = database
			yield
		finally:
			if application.state.mongodb_mode:
				close_client()

	application = FastAPI(
		title="NetPulse",
		version=__version__,
		description="Modular network device monitoring API",
		lifespan=lifespan,
	)
	application.state.mysql_mode = mysql_mode
	application.state.mongodb_mode = mongodb_mode
	application.state.mongo_database = None
	application.state.repository = repository
	application.include_router(router)
	return application


app = create_app()