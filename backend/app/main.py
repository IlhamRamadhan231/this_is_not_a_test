
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.session import engine, Base
from app.routers import (
    auth,
    packages,
    bookings,
    itineraries,
    reviews,
    admin,
)

# Initialize database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TRAVORA API",
    description=(
        "REST API Platform Perencanaan dan "
        "Pemesanan Perjalanan Wisata Berbasis Web"
    ),
    version="1.0.0",
)

# CORS configuration
default_origins = [
    "https://frontend-ilhamramadhan231.vercel.app",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

env_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]

allowed_origins = list(
    dict.fromkeys(default_origins + env_origins)
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "Accept",
    ],
)

# Register API routers
app.include_router(auth.router)
app.include_router(packages.router)
app.include_router(bookings.router)
app.include_router(itineraries.router)
app.include_router(reviews.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {
        "message": "Selamat datang di TRAVORA API",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "message": "TRAVORA API berjalan",
    }
