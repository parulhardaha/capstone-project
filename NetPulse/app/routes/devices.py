from fastapi import APIRouter, HTTPException

from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)

router = APIRouter()
repository = InMemoryDeviceRepository()
service = DeviceService(repository)


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=201,
    responses={409: {"description": "A device with this device_id already exists"}},
)
def register_device(device: DeviceCreate):
    try:
        return service.register(device.model_dump())
    except DeviceAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices():
    return service.list()


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
)
def get_device(device_id: str):
    try:
        return service.get(device_id)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.patch(
    "/devices/{device_id}/status",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
)
def update_status(device_id: str, update: StatusUpdate):
    try:
        return service.update_status(device_id, update.status)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts():
    return repository.list_alerts()
