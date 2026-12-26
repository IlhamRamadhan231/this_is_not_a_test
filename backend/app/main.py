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
