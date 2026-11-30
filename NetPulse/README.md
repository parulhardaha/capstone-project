# NetPulse

A modular monolith FastAPI project for network-device monitoring. NetPulse extends the Hands-on 1 in-memory application with typed repository composition, device summaries, centralized domain errors, and a simulated async probe.

## Submission Evidence

![NetPulse Hands-on 2 submission evidence](screenshots/submission-evidence.png)

This one screenshot may combine `/docs`, Swagger results for two devices, one offline alert, the probe, async probe terminal output, pytest output, and the Git commit ID.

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

Device and alert state is stored only in memory. The data resets whenever the Uvicorn application process restarts.

## Python Runtime

FastAPI is the ASGI application framework, and Uvicorn is the ASGI server that runs it. ASGI supports asynchronous endpoints such as the simulated probe. The probe uses `asyncio.sleep()` and does not call a real network device or change device status or alerts.
