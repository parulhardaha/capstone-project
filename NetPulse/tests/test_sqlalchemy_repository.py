from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.models import Base
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def database(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


def device(status="online"):
    return {
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": status,
    }


def test_create_read_update(database):
    with Session(database) as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        assert service.register(device())["device_id"] == "RTR-101"
        session.commit()

    with Session(database) as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        assert service.get("RTR-101")["status"] == "online"
        updated = service.update_status("RTR-101", "offline")
        session.commit()
        assert updated["status"] == "offline"


def test_persistence_across_sessions(database):
    with Session(database) as first_session:
        service = DeviceService(SQLAlchemyDeviceRepository(first_session))
        service.register(device())
        first_session.commit()

    with Session(database) as second_session:
        service = DeviceService(SQLAlchemyDeviceRepository(second_session))
        assert service.get("RTR-101")["name"] == "Branch Router"


def test_duplicate_and_missing(database):
    with Session(database) as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(device())
        with pytest.raises(DeviceAlreadyExistsError):
            service.register(device())
        with pytest.raises(DeviceNotFoundError):
            service.get("RTR-999")


def test_one_online_to_offline_alert(database):
    with Session(database) as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(device())
        service.update_status("RTR-101", "offline")
        service.update_status("RTR-101", "offline")
        session.commit()

    with Session(database) as session:
        repository = SQLAlchemyDeviceRepository(session)
        assert len(repository.list_alerts()) == 1


def test_initial_offline_has_no_alert(database):
    with Session(database) as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(device(status="offline"))
        session.commit()

    with Session(database) as session:
        assert SQLAlchemyDeviceRepository(session).list_alerts() == []


def test_status_and_alert_roll_back_together(database):
    with Session(database) as session:
        service = DeviceService(SQLAlchemyDeviceRepository(session))
        service.register(device())
        session.commit()

    try:
        with Session(database) as session:
            service = DeviceService(SQLAlchemyDeviceRepository(session))
            service.update_status("RTR-101", "offline")
            service.repository.save_alert({
                "device_id": "RTR-101",
                "message": "simulated failure",
                "timestamp": datetime.now(timezone.utc),
            })
            session.flush()
            raise RuntimeError("deliberate test failure")
    except RuntimeError:
        pass

    with Session(database) as session:
        repository = SQLAlchemyDeviceRepository(session)
        assert repository.get_device("RTR-101")["status"] == "online"
        assert repository.list_alerts() == []
