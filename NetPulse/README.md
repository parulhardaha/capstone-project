# NetPulse

A modular monolith FastAPI project for persistent network-device monitoring. NetPulse uses a SQLAlchemy repository backed by SQLite and preserves the same route and service contracts used in earlier labs.

## Submission Screenshots

Place lab evidence under [`screenshots/`](screenshots/) and display it from this README:

```markdown
### Swagger API Documentation
![Six NetPulse endpoints](screenshots/swagger-endpoints.png)

### Persistent Devices and Summary
![Persisted devices and summary](screenshots/persisted-devices-summary.png)

### Offline Alert
![Exactly one offline alert](screenshots/offline-alert.png)

### Data After Uvicorn Restart
![Persisted data after restart](screenshots/restart-persistence.png)

### Passing Tests
![Pytest summary](screenshots/pytest-results.png)

### Git Commit
![NetPulse commit](screenshots/git-commit.png)
```

Do not add `netpulse.db` to Git. Submission screenshots should show `/docs`, two devices and summary, one alert after repeated PATCH, persistence after restart, passing pytest output, and the commit.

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
