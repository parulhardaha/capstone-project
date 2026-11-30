from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow


class SQLAlchemyDeviceRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _device_dict(row: DeviceRow) -> dict:
        return {
            "device_id": row.device_id,
            "name": row.name,
            "device_type": row.device_type,
            "ip_address": row.ip_address,
            "status": row.status,
        }

    def add_device(self, device: dict) -> dict:
        row = DeviceRow(**device)
        self.session.add(row)
        self.session.flush()
        return self._device_dict(row)

    def list_devices(self) -> list[dict]:
        rows = self.session.scalars(select(DeviceRow)).all()
        return [self._device_dict(row) for row in rows]

    def get_device(self, device_id: str) -> dict | None:
        row = self.session.get(DeviceRow, device_id)
        return self._device_dict(row) if row is not None else None

    def update_status(self, device_id: str, status: str) -> dict:
        row = self.session.get(DeviceRow, device_id)
        row.status = status
        self.session.flush()
        return self._device_dict(row)

    def save_alert(self, alert: dict) -> dict:
        row = AlertRow(**alert)
        self.session.add(row)
        self.session.flush()
        return {
            "device_id": row.device_id,
            "message": row.message,
            "timestamp": row.timestamp,
        }

    def list_alerts(self) -> list[dict]:
        rows = self.session.scalars(select(AlertRow).order_by(AlertRow.id)).all()
        return [
            {
                "device_id": row.device_id,
                "message": row.message,
                "timestamp": row.timestamp,
            }
            for row in rows
        ]
