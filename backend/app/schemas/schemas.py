from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from app.models.models import UserRole, UserStatus, VendorVerificationStatus, BookingStatus


# --- Auth & User ---
class RegisterRequest(BaseModel):
    nama: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: UserRole = UserRole.TRAVELER


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=6)


class UserOut(BaseModel):
    id: int
    nama: str
    email: EmailStr
    role: UserRole
    status: UserStatus
    vendor_status: VendorVerificationStatus
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class UserStatusUpdate(BaseModel):
    status: UserStatus


class VendorVerificationUpdate(BaseModel):
    vendor_status: VendorVerificationStatus


# --- Schedule & Package ---
class ScheduleCreate(BaseModel):
    tanggal: date
    kuota_tersedia: int = Field(..., ge=0)


class ScheduleUpdate(BaseModel):
    tanggal: Optional[date] = None
    kuota_tersedia: Optional[int] = Field(None, ge=0)


class ScheduleOut(BaseModel):
    id: int
    package_id: int
    tanggal: date
    kuota_tersedia: int

    class Config:
        from_attributes = True


class ReviewOut(BaseModel):
    id: int
    traveler_id: int
    traveler_nama: Optional[str] = None
    package_id: int
    rating: int
    komentar: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PackageCreate(BaseModel):
    judul: str = Field(..., min_length=3, max_length=180)
    deskripsi: str = Field(..., min_length=5)
    lokasi: str = Field(..., min_length=2, max_length=120)
    harga: float = Field(..., gt=0)
    kategori: str = Field(..., min_length=2, max_length=80)
    foto_url: Optional[str] = None
    schedules: Optional[List[ScheduleCreate]] = None


class PackageUpdate(BaseModel):
    judul: Optional[str] = Field(None, min_length=3, max_length=180)
    deskripsi: Optional[str] = Field(None, min_length=5)
    lokasi: Optional[str] = Field(None, min_length=2, max_length=120)
    harga: Optional[float] = Field(None, gt=0)
    kategori: Optional[str] = Field(None, min_length=2, max_length=80)
    foto_url: Optional[str] = None


class PackageOut(BaseModel):
    id: int
    vendor_id: int
    vendor_nama: Optional[str] = None
    judul: str
    deskripsi: str
    lokasi: str
    harga: float
    kategori: str
    foto_url: Optional[str] = None
    average_rating: float = 0.0
    review_count: int = 0
    schedules: List[ScheduleOut] = []
    reviews: List[ReviewOut] = []

    class Config:
        from_attributes = True


# --- Booking ---
class BookingCreate(BaseModel):
    package_id: int
    schedule_id: int
    jumlah_peserta: int = Field(..., ge=1)


class BookingStatusUpdate(BaseModel):
    status: BookingStatus


class BookingOut(BaseModel):
    id: int
    traveler_id: int
    traveler_nama: Optional[str] = None
    package_id: int
    package_judul: Optional[str] = None
    package_lokasi: Optional[str] = None
    schedule_id: int
    tanggal_wisata: Optional[date] = None
    jumlah_peserta: int
    total_harga: float
    payment_status: str
    status: BookingStatus
    created_at: datetime

    class Config:
        from_attributes = True


# --- Itinerary ---
class ItineraryItemCreate(BaseModel):
    package_id: int
    tanggal: date
    urutan: int = Field(default=1, ge=1)
    catatan: Optional[str] = None


class ItineraryItemUpdate(BaseModel):
    tanggal: Optional[date] = None
    urutan: Optional[int] = Field(None, ge=1)
    catatan: Optional[str] = None


class ItineraryItemOut(BaseModel):
    id: int
    itinerary_id: int
    package_id: int
    package_judul: Optional[str] = None
    package_lokasi: Optional[str] = None
    package_harga: Optional[float] = None
    tanggal: date
    urutan: int
    catatan: Optional[str] = None

    class Config:
        from_attributes = True


class ItineraryCreate(BaseModel):
    judul: str = Field(..., min_length=2, max_length=160)
    tanggal_mulai: date
    tanggal_selesai: date


class ItineraryOut(BaseModel):
    id: int
    traveler_id: int
    judul: str
    tanggal_mulai: date
    tanggal_selesai: date
    items: List[ItineraryItemOut] = []

    class Config:
        from_attributes = True


# --- Review ---
class ReviewCreate(BaseModel):
    package_id: int
    rating: int = Field(..., ge=1, le=5)
    komentar: Optional[str] = None


# --- Admin Stats ---
class AdminStatsOut(BaseModel):
    total_users: int
    total_travelers: int
    total_vendors: int
    pending_vendors: int
    total_packages: int
    total_bookings: int
    total_revenue: float
    bookings_by_status: dict
