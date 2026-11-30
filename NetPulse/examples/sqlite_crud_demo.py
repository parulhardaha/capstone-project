import os
import tempfile

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.models import Base, DeviceRow


def run():
    database_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    database_file.close()
    engine = create_engine(f"sqlite:///{database_file.name}")

    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            device = DeviceRow(
                device_id="DEMO-1",
                name="Demo Router",
                device_type="router",
                ip_address="192.168.1.1",
                status="online",
            )
            session.add(device)
            session.commit()
            print("Create: added DEMO-1")

            session.expire_all()
            found = session.get(DeviceRow, "DEMO-1")
            print("Read:", found.name)

            found.status = "offline"
            session.commit()
            print("Update: DEMO-1 status changed to offline")

            session.delete(found)
            session.commit()
            remaining = session.scalars(select(DeviceRow)).all()
            print("Delete: remaining devices =", len(remaining))
    finally:
        engine.dispose()
        os.unlink(database_file.name)


if __name__ == "__main__":
    run()
