from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import engine, Base
from app.routers import auth, packages, bookings, itineraries, reviews, admin

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TRAVORA API",
    description="REST API Platform Perencanaan dan Pemesanan Perjalanan Wisata Berbasis Web",
    version="1.0.0",
)

# --- CORS_TRAVORA_START ---
import os
from fastapi.middleware.cors import CORSMiddleware

_default_origins = [
    'https://frontend-ilhamramadhan231.vercel.app',
    'http://localhost:3000',
    'http://127.0.0.1:3000',
]
_env_origins = [
    o.strip().rstrip('/')
    for o in os.getenv('CORS_ORIGINS', '').split(',')
    if o.strip()
]
_allow_origins = list(dict.fromkeys(_default_origins + _env_origins))

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
# --- CORS_TRAVORA_END ---

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(packages.router)
app.include_router(bookings.router)
app.include_router(itineraries.router)
app.include_router(reviews.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {"message": "Selamat datang di TRAVORA API", "docs": "/docs"}
