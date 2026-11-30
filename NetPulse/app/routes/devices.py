import asyncio

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.models import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceSummary,
    StatusUpdate,
)
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)

router = APIRouter()


def get_service(session: Session = Depends(get_session, scope="function")) -> DeviceService:
    return DeviceService(SQLAlchemyDeviceRepository(session))


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=201,
    responses={409: {"description": "A device with this device_id already exists"}},
)
def register_device(
    device: DeviceCreate,
    service: DeviceService = Depends(get_service),
):
    try:
        return service.register(device.model_dump())
    except DeviceAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: DeviceService = Depends(get_service)):
    return service.list()


@router.get("/devices/summary", response_model=DeviceSummary)
def devices_summary(service: DeviceService = Depends(get_service)):
    devices = service.list()
    return {
        "total_devices": len(devices),
        "online_count": sum(device["status"] == "online" for device in devices),
        "offline_count": sum(device["status"] == "offline" for device in devices),
        "device_types": sorted({device["device_type"] for device in devices}),
    }


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
)
def get_device(device_id: str, service: DeviceService = Depends(get_service)):
    try:
        return service.get(device_id)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.patch(
    "/devices/{device_id}/status",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
)
def update_status(
    device_id: str,
    update: StatusUpdate,
    service: DeviceService = Depends(get_service),
):
    try:
        return service.update_status(device_id, update.status)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/devices/{device_id}/probe")
async def probe_device(device_id: str, service: DeviceService = Depends(get_service)):
    try:
        service.get(device_id)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    await asyncio.sleep(0.05)
    return {"device_id": device_id, "simulated": True, "reachable": True}


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: DeviceService = Depends(get_service)):
    return service.repository.list_alerts()
