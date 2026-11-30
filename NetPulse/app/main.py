from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.database import engine
from app.db.models import Base
import app.db.models  # Import all ORM models before create_all.
from app.routes.devices import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="NetPulse Device Monitoring API",
    description="A modular FastAPI API for persistent network-device monitoring.",
    lifespan=lifespan,
)
app.include_router(router)
