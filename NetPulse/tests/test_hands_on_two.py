import asyncio

from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)
from app.services.probe import simulate_device_probe


def make_service():
    repository = InMemoryDeviceRepository()
    return DeviceService(repository), repository


def make_device(device_id: str, device_type: str, status: str = "online"):
    return {
        "device_id": device_id,
        "name": f"Test {device_type}",
        "device_type": device_type,
        "ip_address": "192.168.10.1",
        "status": status,
    }


def test_empty_summary():
    service, _ = make_service()
    assert service.get_device_summary() == {
        "total_devices": 0,
        "online_count": 0,
        "offline_count": 0,
        "device_types": [],
    }


def test_populated_summary():
    service, _ = make_service()
    service.register(make_device("RTR-101", "router"))
    service.register(make_device("SW-102", "switch"))
    service.update_status("RTR-101", "offline")

    assert service.get_device_summary() == {
        "total_devices": 2,
        "online_count": 1,
        "offline_count": 1,
        "device_types": ["router", "switch"],
    }


def test_duplicate_device_exception():
    service, _ = make_service()
    service.register(make_device("RTR-101", "router"))

    try:
        service.register(make_device("RTR-101", "router"))
        assert False, "DeviceAlreadyExistsError was not raised"
    except DeviceAlreadyExistsError:
        pass


def test_missing_device_exception():
    service, _ = make_service()

    try:
        service.get("UNKNOWN-1")
        assert False, "DeviceNotFoundError was not raised"
    except DeviceNotFoundError:
        pass


def test_simulated_probe():
    result = asyncio.run(simulate_device_probe("RTR-101"))

    assert result == {
        "device_id": "RTR-101",
        "reachable": True,
        "simulated": True,
    }


def test_probe_does_not_change_status_or_alerts():
    service, repository = make_service()
    service.register(make_device("RTR-101", "router"))

    asyncio.run(simulate_device_probe("RTR-101"))

    assert service.get("RTR-101")["status"] == "online"
    assert repository.list_alerts() == []
