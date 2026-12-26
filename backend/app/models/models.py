import enum
from datetime import datetime, date, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Date,
    DateTime,
    ForeignKey,
    Enum as SAEnum,
)
from sqlalchemy.orm import relationship
from app.db.session import Base


class UserRole(str, enum.Enum):
    TRAVELER = "traveler"
    VENDOR = "vendor"
    ADMIN = "admin"


class UserStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class VendorVerificationStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class BookingStatus(str, enum.Enum):
    PENDING = "Pending"
    CONFIRMED = "Confirmed"
    COMPLETED = "Completed"
    CANCELLED = "Cancelled"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole), default=UserRole.TRAVELER, nullable=False)
    status = Column(SAEnum(UserStatus), default=UserStatus.ACTIVE, nullable=False)
    vendor_status = Column(
        SAEnum(VendorVerificationStatus),
        default=VendorVerificationStatus.APPROVED,
        nullable=False,
    )
    reset_token = Column(String(120), nullable=True)
    reset_token_expires = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    packages = relationship("Package", back_populates="vendor", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="traveler", cascade="all, delete-orphan")
    itineraries = relationship("Itinerary", back_populates="traveler", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="traveler", cascade="all, delete-orphan")


class Package(Base):
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    judul = Column(String(180), nullable=False, index=True)
    deskripsi = Column(Text, nullable=False)
    lokasi = Column(String(120), nullable=False, index=True)
    harga = Column(Float, nullable=False)
    kategori = Column(String(80), nullable=False, index=True)
    foto_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    vendor = relationship("User", back_populates="packages")
    schedules = relationship("Schedule", back_populates="package", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="package", cascade="all, delete-orphan")
    itinerary_items = relationship("ItineraryItem", back_populates="package", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="package", cascade="all, delete-orphan")


class Schedule(Base):
    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, index=True)
    package_id = Column(Integer, ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    tanggal = Column(Date, nullable=False, index=True)
    kuota_tersedia = Column(Integer, nullable=False, default=10)

    package = relationship("Package", back_populates="schedules")
    bookings = relationship("Booking", back_populates="schedule", cascade="all, delete-orphan")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    package_id = Column(Integer, ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    schedule_id = Column(Integer, ForeignKey("schedules.id", ondelete="CASCADE"), nullable=False)
    jumlah_peserta = Column(Integer, nullable=False)
    total_harga = Column(Float, nullable=False)
    payment_status = Column(String(40), default="Simulated Paid", nullable=False)
    status = Column(SAEnum(BookingStatus), default=BookingStatus.PENDING, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    traveler = relationship("User", back_populates="bookings")
    package = relationship("Package", back_populates="bookings")
    schedule = relationship("Schedule", back_populates="bookings")


class Itinerary(Base):
    __tablename__ = "itineraries"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    judul = Column(String(160), nullable=False)
    tanggal_mulai = Column(Date, nullable=False)
    tanggal_selesai = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    traveler = relationship("User", back_populates="itineraries")
    items = relationship(
        "ItineraryItem",
        back_populates="itinerary",
        cascade="all, delete-orphan",
        order_by="ItineraryItem.tanggal, ItineraryItem.urutan",
    )


class ItineraryItem(Base):
    __tablename__ = "itinerary_items"

    id = Column(Integer, primary_key=True, index=True)
    itinerary_id = Column(Integer, ForeignKey("itineraries.id", ondelete="CASCADE"), nullable=False)
    package_id = Column(Integer, ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    tanggal = Column(Date, nullable=False)
    urutan = Column(Integer, nullable=False, default=1)
    catatan = Column(String(255), nullable=True)

    itinerary = relationship("Itinerary", back_populates="items")
    package = relationship("Package", back_populates="itinerary_items")


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    traveler_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    package_id = Column(Integer, ForeignKey("packages.id", ondelete="CASCADE"), nullable=False)
    rating = Column(Integer, nullable=False)
    komentar = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    traveler = relationship("User", back_populates="reviews")
    package = relationship("Package", back_populates="reviews")
