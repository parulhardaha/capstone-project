from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.routes.devices import router
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
)

app = FastAPI(
    title="NetPulse Device Monitoring API",
    description="A modular in-memory FastAPI application for network-device monitoring.",
)
app.include_router(router)


@app.exception_handler(DeviceAlreadyExistsError)
async def duplicate_device_handler(request, exc: DeviceAlreadyExistsError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(DeviceNotFoundError)
async def missing_device_handler(request, exc: DeviceNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})
