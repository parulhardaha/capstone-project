import pytest

from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def service():
    repository = InMemoryDeviceRepository()
    return DeviceService(repository), repository


def online_device(status="online"):
    return {
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": status,
    }


def test_register(service):
    device_service, repository = service
    assert device_service.register(online_device())["device_id"] == "RTR-101"
    assert len(repository.list_devices()) == 1


def test_duplicate_registration(service):
    device_service, _ = service
    device_service.register(online_device())
    with pytest.raises(DeviceAlreadyExistsError):
        device_service.register(online_device())


def test_missing_device(service):
    device_service, _ = service
    with pytest.raises(DeviceNotFoundError):
        device_service.get("RTR-999")


def test_initial_offline_registration_creates_no_alert(service):
    device_service, repository = service
    device_service.register(online_device(status="offline"))
    assert repository.list_alerts() == []


def test_online_to_offline_creates_one_alert(service):
    device_service, repository = service
    device_service.register(online_device())
    device_service.update_status("RTR-101", "offline")
    assert len(repository.list_alerts()) == 1


def test_repeated_offline_creates_no_second_alert(service):
    device_service, repository = service
    device_service.register(online_device())
    device_service.update_status("RTR-101", "offline")
    device_service.update_status("RTR-101", "offline")
    assert len(repository.list_alerts()) == 1
