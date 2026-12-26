from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import Booking, Package, Schedule, User, UserRole, BookingStatus
from app.schemas.schemas import BookingCreate, BookingStatusUpdate, BookingOut
from app.routers.deps import get_current_user, require_role
from app.services.helpers import serialize_booking

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(
    payload: BookingCreate,
    current_user: User = Depends(require_role(UserRole.TRAVELER)),
    db: Session = Depends(get_db),
):
    pkg = db.query(Package).filter(Package.id == payload.package_id).first()
    if not pkg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paket wisata tidak ditemukan")

    sched = (
        db.query(Schedule)
        .filter(Schedule.id == payload.schedule_id, Schedule.package_id == pkg.id)
        .first()
    )
    if not sched:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Jadwal tidak ditemukan")

    if sched.kuota_tersedia < payload.jumlah_peserta:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Kuota tidak mencukupi. Sisa kuota: {sched.kuota_tersedia}",
        )

    sched.kuota_tersedia -= payload.jumlah_peserta
    total_harga = pkg.harga * payload.jumlah_peserta

    booking = Booking(
        traveler_id=current_user.id,
        package_id=pkg.id,
        schedule_id=sched.id,
        jumlah_peserta=payload.jumlah_peserta,
        total_harga=total_harga,
        payment_status="Simulated Paid",
        status=BookingStatus.PENDING,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.get("/my", response_model=List[BookingOut])
def my_bookings(
    current_user: User = Depends(require_role(UserRole.TRAVELER)),
    db: Session = Depends(get_db),
):
    bookings = (
        db.query(Booking)
        .filter(Booking.traveler_id == current_user.id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    return [serialize_booking(b) for b in bookings]


@router.get("/vendor", response_model=List[BookingOut])
def vendor_bookings(
    current_user: User = Depends(require_role(UserRole.VENDOR)),
    db: Session = Depends(get_db),
):
    bookings = (
        db.query(Booking)
        .join(Package, Booking.package_id == Package.id)
        .filter(Package.vendor_id == current_user.id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    return [serialize_booking(b) for b in bookings]


@router.patch("/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(require_role(UserRole.TRAVELER)),
    db: Session = Depends(get_db),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pesanan tidak ditemukan")
    if booking.traveler_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bukan pesanan milik Anda")
    if booking.status in [BookingStatus.COMPLETED, BookingStatus.CANCELLED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Pesanan berstatus {booking.status.value} tidak dapat dibatalkan",
        )

    if booking.schedule:
        booking.schedule.kuota_tersedia += booking.jumlah_peserta
    booking.status = BookingStatus.CANCELLED
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)


@router.patch("/{booking_id}/status", response_model=BookingOut)
def update_booking_status(
    booking_id: int,
    payload: BookingStatusUpdate,
    current_user: User = Depends(require_role(UserRole.VENDOR, UserRole.ADMIN)),
    db: Session = Depends(get_db),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pesanan tidak ditemukan")
    if current_user.role == UserRole.VENDOR and booking.package.vendor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bukan pesanan untuk paket Anda")

    if (
        payload.status == BookingStatus.CANCELLED
        and booking.status != BookingStatus.CANCELLED
        and booking.schedule
    ):
        booking.schedule.kuota_tersedia += booking.jumlah_peserta

    booking.status = payload.status
    db.commit()
    db.refresh(booking)
    return serialize_booking(booking)
