from fastapi import FastAPI

from app.routes.devices import router

app = FastAPI(
    title="NetPulse Device Monitoring API",
    description="A modular in-memory API for registering and monitoring network devices.",
)
app.include_router(router)
