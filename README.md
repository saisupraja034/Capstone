the schema with `alembic upgrade head` before starting the API.
# Capstone: NetPulse

A small FastAPI network-monitoring architecture exercise. It does not ping real
devices. In-memory storage is the default; optional MySQL storage persists data
across application restarts.

## Setup and run

From the project root on Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

On Windows, activate with `.venv\\Scripts\\activate`. In VS Code, select the
`.venv` interpreter. Open http://127.0.0.1:8000/docs for Swagger UI or
http://127.0.0.1:8000/openapi.json for the generated contract. FastAPI builds
OpenAPI from routes, response codes, annotations, and Pydantic models.

Run all tests from the project root:

```bash
python -m pytest -q
```

## API

- `POST /devices` registers a device and returns 201; duplicate IDs return 409.
- `GET /devices` lists devices; `GET /devices/{device_id}` returns one or 404.
- `PATCH /devices/{device_id}/status` changes status or returns 404.
- `GET /alerts` lists transition alerts; `GET /health` returns `{"status":"ok"}`.

Device types are `router`, `switch`, and `server`; status is `online` or
`offline`. IP addresses must be IPv4. Invalid request data returns 422.

## Swagger walkthrough

Restart the server for a clean in-memory state, then open `/docs`:

1. In `POST /devices`, register the following and expect HTTP 201:

	```json
	{
	  "device_id": "RTR-101",
	  "name": "Branch Router",
	  "device_type": "router",
	  "ip_address": "192.168.10.1",
	  "status": "online"
	}
	```

2. In `PATCH /devices/{device_id}/status`, enter `RTR-101` and submit
	`{"status":"offline"}` twice. Both requests return HTTP 200.
3. Run `GET /alerts`: exactly one alert should exist for `RTR-101`. Starting
	offline creates no alert; a later online-to-offline transition creates one.
4. `GET /health` returns `{"status":"ok"}`. Re-registering the ID returns
	HTTP 409. Restart the process to clear in-memory data.

## Optional MySQL persistence

The API uses in-memory storage unless `DATABASE_URL` or `MYSQL_HOST` is set.
Copy `.env.example` to `.env`, set your own database values, create the database,
then run:

```bash
alembic upgrade head
```

The migrations create device and alert tables and add optional device location.
Never commit `.env` or real database credentials. MySQL repository tests use an
isolated in-memory SQLite database and do not require a MySQL server.

## Architecture

- Routes validate HTTP requests and translate service errors into HTTP status codes.
- The service enforces duplicate/missing-device rules and detects status transitions.
- Repositories own storage and return copies; the repository interface allows
  MySQL to replace in-memory storage without changing service rules.
- The event function creates a UTC-timestamped alert through the repository.

All layers run in one process and deploy as one modular monolith. Database
storage needs migrations and transaction/concurrency handling, but does not
move business rules out of the service.