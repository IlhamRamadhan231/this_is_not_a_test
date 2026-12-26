from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import User, Package, Booking, UserRole, VendorVerificationStatus, BookingStatus
from app.schemas.schemas import (
    UserOut,
    UserStatusUpdate,
    VendorVerificationUpdate,
    AdminStatsOut,
    BookingOut,
)
from app.routers.deps import require_role
from app.services.helpers import serialize_booking

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats", response_model=AdminStatsOut, dependencies=[Depends(require_role(UserRole.ADMIN))])
def get_stats(db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_travelers = db.query(User).filter(User.role == UserRole.TRAVELER).count()
    total_vendors = db.query(User).filter(User.role == UserRole.VENDOR).count()
    pending_vendors = (
        db.query(User)
        .filter(User.role == UserRole.VENDOR, User.vendor_status == VendorVerificationStatus.PENDING)
        .count()
    )
    total_packages = db.query(Package).count()
    bookings = db.query(Booking).all()
    total_bookings = len(bookings)
    total_revenue = sum(
        b.total_harga for b in bookings if b.status in [BookingStatus.CONFIRMED, BookingStatus.COMPLETED]
    )
    by_status = {s.value: 0 for s in BookingStatus}
    for b in bookings:
        by_status[b.status.value] = by_status.get(b.status.value, 0) + 1

    return {
        "total_users": total_users,
        "total_travelers": total_travelers,
        "total_vendors": total_vendors,
        "pending_vendors": pending_vendors,
        "total_packages": total_packages,
        "total_bookings": total_bookings,
        "total_revenue": total_revenue,
        "bookings_by_status": by_status,
    }


@router.get("/users", response_model=List[UserOut], dependencies=[Depends(require_role(UserRole.ADMIN))])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.patch("/users/{user_id}/status", response_model=UserOut, dependencies=[Depends(require_role(UserRole.ADMIN))])
def update_user_status(user_id: int, payload: UserStatusUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pengguna tidak ditemukan")
    if user.role == UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Status Admin tidak dapat diubah")
    user.status = payload.status
    db.commit()
    db.refresh(user)
    return user


@router.patch(
    "/vendors/{user_id}/verify",
    response_model=UserOut,
    dependencies=[Depends(require_role(UserRole.ADMIN))],
)
def verify_vendor(user_id: int, payload: VendorVerificationUpdate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id, User.role == UserRole.VENDOR).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Akun Vendor tidak ditemukan")
    user.vendor_status = payload.vendor_status
    db.commit()
    db.refresh(user)
    return user


@router.get("/bookings", response_model=List[BookingOut], dependencies=[Depends(require_role(UserRole.ADMIN))])
def list_all_bookings(db: Session = Depends(get_db)):
    bookings = db.query(Booking).order_by(Booking.created_at.desc()).all()
    return [serialize_booking(b) for b in bookings]
