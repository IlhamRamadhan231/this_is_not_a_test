from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import Review, Package, User, UserRole
from app.schemas.schemas import ReviewCreate, ReviewOut
from app.routers.deps import require_role
from app.services.helpers import traveler_can_review

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get("/package/{package_id}", response_model=List[ReviewOut])
def list_package_reviews(package_id: int, db: Session = Depends(get_db)):
    reviews = (
        db.query(Review)
        .filter(Review.package_id == package_id)
        .order_by(Review.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "traveler_id": r.traveler_id,
            "traveler_nama": r.traveler.nama if r.traveler else "Traveler",
            "package_id": r.package_id,
            "rating": r.rating,
            "komentar": r.komentar,
            "created_at": r.created_at,
        }
        for r in reviews
    ]


@router.post("", response_model=ReviewOut, status_code=status.HTTP_201_CREATED)
def create_review(
    payload: ReviewCreate,
    current_user: User = Depends(require_role(UserRole.TRAVELER)),
    db: Session = Depends(get_db),
):
    pkg = db.query(Package).filter(Package.id == payload.package_id).first()
    if not pkg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paket wisata tidak ditemukan")

    if not traveler_can_review(db, current_user.id, pkg.id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Anda hanya dapat memberi ulasan pada paket yang pesanan-nya sudah berstatus Completed",
        )

    existing = (
        db.query(Review)
        .filter(Review.traveler_id == current_user.id, Review.package_id == pkg.id)
        .first()
    )
    if existing:
        existing.rating = payload.rating
        existing.komentar = payload.komentar
        db.commit()
        db.refresh(existing)
        review = existing
    else:
        review = Review(
            traveler_id=current_user.id,
            package_id=pkg.id,
            rating=payload.rating,
            komentar=payload.komentar,
        )
        db.add(review)
        db.commit()
        db.refresh(review)

    return {
        "id": review.id,
        "traveler_id": review.traveler_id,
        "traveler_nama": current_user.nama,
        "package_id": review.package_id,
        "rating": review.rating,
        "komentar": review.komentar,
        "created_at": review.created_at,
    }
