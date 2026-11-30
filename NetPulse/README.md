# NetPulse

A beginner modular monolith FastAPI project for a fictional network-monitoring API.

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

All device and alert state is stored in memory and is cleared when the server restarts.
