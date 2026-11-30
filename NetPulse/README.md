# NetPulse

A modular monolith FastAPI project for persistent network-device monitoring. NetPulse uses a SQLAlchemy repository backed by SQLite and preserves the same route and service contracts used in earlier labs.

## Submission Evidence
!"C:\Users\pahardah\OneDrive - Cisco\Pictures\Screenshots\screenshot-01.png.png"

!"C:\Users\pahardah\OneDrive - Cisco\Pictures\Screenshots\new_registered_devices.png.png"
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
