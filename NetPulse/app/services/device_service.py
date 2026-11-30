from app.events import create_offline_alert
from app.repositories.contracts import DeviceRepository


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def register(self, device: dict) -> dict:
        if self.repository.get_device(device["device_id"]):
            raise DeviceAlreadyExistsError(
                f'Device {device["device_id"]} already exists'
            )
        return self.repository.add_device(device)

    def list(self) -> list[dict]:
        return self.repository.list_devices()

    def get(self, device_id: str) -> dict:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(f"Device {device_id} not found")
        return device

    def get_device_summary(self) -> dict:
        devices = self.repository.list_devices()
        return {
            "total_devices": len(devices),
            "online_count": sum(device["status"] == "online" for device in devices),
            "offline_count": sum(device["status"] == "offline" for device in devices),
            "device_types": sorted({device["device_type"] for device in devices}),
        }

    def update_status(self, device_id: str, status: str) -> dict:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(f"Device {device_id} not found")

        previous_status = device["status"]
        updated = self.repository.update_status(device_id, status)
        if previous_status == "online" and status == "offline":
            create_offline_alert(self.repository, device_id)
        return updated
