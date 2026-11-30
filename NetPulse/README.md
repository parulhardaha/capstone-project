# NetPulse

A modular monolith FastAPI project for network-device monitoring. NetPulse extends the Hands-on 1 in-memory application with typed repository composition, device summaries, centralized domain errors, and a simulated async probe.

## Submission Evidence

!<img width="1755" height="781" alt="screenshot-01 png" src="https://github.com/user-attachments/assets/f8d7416a-756f-44b0-b971-85b391fed059" />

!<img width="343" height="649" alt="new_registered_devices png" src="https://github.com/user-attachments/assets/e627b2eb-af4d-4d95-9c70-f1995e0b90ad" />

The submission should include `/docs` for the summary and probe endpoints, Swagger results for two devices and the offline alert, the probe result, async probe terminal output, pytest output, and the Git commit ID.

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
