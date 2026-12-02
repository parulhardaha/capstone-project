
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db import engine, Base

from product_model import Product

from product_controller import router


# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Product Management API",
    description="FastAPI + SQLAlchemy + SQLite",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register product controller
app.include_router(router)


@app.get("/")
def home():

    return {
        "message": "Product Management API is running"
    }
