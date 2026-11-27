# Changelog

## [1.2.0] - 2026-11-27

### Added

- Reference-aligned `NETPULSE_STORAGE` backend selection and dependency providers.
- Alembic directory layout, version metadata, and GitHub Actions test workflow.
- MongoDB collection serialization tests.

## [1.1.0] - 2026-11-27

### Added

- Optional PyMongo persistence selected with `NETPULSE_STORAGE=mongo`.
- Idempotent device uniqueness and alert lookup indexes initialized at startup.
- MongoDB lifecycle, legacy-location, repository, API, and isolated service tests.

## [1.0.0] - 2026-11-27

### Added

- Complete FastAPI device and alert API with in-memory storage as the default.
- Optional MySQL persistence, environment-based configuration, and Alembic migrations.
- Swagger examples, documented HTTP errors, and service/repository/API tests.

## [0.2.0] - 2026-11-27

### Added

- Modular FastAPI device and alert endpoints with Pydantic validation, Swagger examples, and documented HTTP errors.
- Device service, repository, and event layers; duplicate and missing-device handling; one alert for an online-to-offline transition; pytest coverage.
- MySQL configuration via environment variables, SQLAlchemy sessions and ORM models, and a MySQL repository adapter with transaction handling.
- Alembic initial schema and follow-up optional device-location migration, plus isolated SQLite tests for service and repository behavior.