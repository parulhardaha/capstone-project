# NetPulse

A modular monolith FastAPI project for persistent network-device monitoring. NetPulse uses a SQLAlchemy repository backed by SQLite and preserves the same route and service contracts used in earlier labs.

## Submission Evidence

Submission screenshots should be saved under [`screenshots/`](screenshots/) using these filenames:

- `swagger-endpoints.png` - `/docs` showing all NetPulse endpoints
- `persisted-devices-summary.png` - two devices and `/devices/summary`
- `offline-alert.png` - one alert after the repeated offline PATCH
- `restart-persistence.png` - devices and alerts after Uvicorn restart
- `pytest-results.png` - passing pytest summary
- `git-commit.png` - the Git commit

Do not add `netpulse.db` to Git. The screenshots folder is currently waiting for the actual image files.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/docs> for Swagger UI.

## Test

```bash
python -m pytest -q
```

Device and alert state is stored in `netpulse.db` and remains after a Uvicorn restart.

## Python Runtime

FastAPI is the ASGI application framework, and Uvicorn is the ASGI server that runs it. ASGI supports asynchronous endpoints such as the simulated probe. The synchronous SQLAlchemy database lookups use `sync def` route handlers and a request-scoped SQLAlchemy session, so the small-lab database work does not block an async event loop. WSGI is the older synchronous interface primarily used by frameworks such as traditional Flask or Django configurations.
