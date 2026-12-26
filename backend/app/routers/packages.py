from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Package, Schedule, User, UserRole, VendorVerificationStatus
from app.routers.deps import require_role
from app.schemas.schemas import (
    PackageCreate,
    PackageOut,
    PackageUpdate,
    ScheduleCreate,
    ScheduleOut,
    ScheduleUpdate,
)

router = APIRouter(prefix="/packages", tags=["Packages & Schedules"])


def serialize_package(pkg: Package) -> Dict[str, Any]:
    reviews = getattr(pkg, "reviews", None) or []
    ratings = [r.rating for r in reviews if getattr(r, "rating", None) is not None]
    avg_rating = round(sum(ratings) / len(ratings), 1) if ratings else 0.0

    schedules = getattr(pkg, "schedules", None) or []
    vendor = getattr(pkg, "vendor", None)

    return {
        "id": pkg.id,
        "vendor_id": pkg.vendor_id,
        "vendor_name": getattr(vendor, "nama", None) or getattr(vendor, "name", None) or "Mitra TRAVORA",
        "judul": pkg.judul,
        "deskripsi": pkg.deskripsi,
        "lokasi": pkg.lokasi,
        "harga": pkg.harga,
        "kategori": pkg.kategori,
        "foto_url": pkg.foto_url,
        "average_rating": avg_rating,
        "review_count": len(ratings),
        "schedules": schedules,
        "created_at": getattr(pkg, "created_at", None),
    }


@router.get("", response_model=List[PackageOut])
def list_packages(
    q: Optional[str] = Query(None, description="Kata kunci judul atau deskripsi"),
    search: Optional[str] = Query(None, description="Alias kata kunci"),
    lokasi: Optional[str] = Query(None, description="Filter lokasi"),
    location: Optional[str] = Query(None, description="Alias lokasi"),
    kategori: Optional[str] = Query(None, description="Filter kategori"),
    category: Optional[str] = Query(None, description="Alias kategori"),
    min_harga: Optional[float] = Query(None, ge=0),
    max_harga: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    min_rating: Optional[float] = Query(None, ge=0, le=5),
    rating: Optional[float] = Query(None, ge=0, le=5),
    db: Session = Depends(get_db),
):
    keyword = (q or search or "").strip()
    loc_filter = (lokasi or location or "").strip()
    cat_filter = (kategori or category or "").strip()
    upper_price = max_harga if max_harga is not None else max_price
    req_rating = min_rating if min_rating is not None else rating

    query = (
        db.query(Package)
        .outerjoin(User, Package.vendor_id == User.id)
        .filter(
            (Package.vendor_id.is_(None))
            | (
                (User.status == "active")
                & (User.vendor_status == VendorVerificationStatus.APPROVED)
            )
        )
    )

    if keyword:
        like_q = f"%{keyword}%"
        query = query.filter(
            Package.judul.ilike(like_q)
            | Package.deskripsi.ilike(like_q)
            | Package.lokasi.ilike(like_q)
        )
    if loc_filter:
        query = query.filter(Package.lokasi.ilike(f"%{loc_filter}%"))
    if cat_filter and cat_filter.lower() not in {"semua", "semua kategori", "all"}:
        query = query.filter(Package.kategori.ilike(f"%{cat_filter}%"))
    if min_harga is not None:
        query = query.filter(Package.harga >= min_harga)
    if upper_price is not None and upper_price > 0:
        query = query.filter(Package.harga <= upper_price)

    packages = query.order_by(Package.created_at.desc()).all()
    results = []
    for pkg in packages:
        serialized = serialize_package(pkg)
        pkg_rating = float(serialized.get("average_rating") or 0.0)
        if req_rating is not None and req_rating > 0 and pkg_rating < req_rating:
            continue
        results.append(serialized)
    return results


@router.get("/vendor/mine", response_model=List[PackageOut])
def list_my_packages(
    current_user: User = Depends(require_role(UserRole.VENDOR)),
    db: Session = Depends(get_db),
):
    pkgs = (
        db.query(Package)
        .filter(Package.vendor_id == current_user.id)
        .order_by(Package.created_at.desc())
        .all()
    )
    return [serialize_package(p) for p in pkgs]


@router.get("/{package_id}", response_model=PackageOut)
def get_package_detail(package_id: int, db: Session = Depends(get_db)):
    pkg = db.query(Package).filter(Package.id == package_id).first()
    if not pkg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paket wisata tidak ditemukan")
    return serialize_package(pkg)


@router.post("", response_model=PackageOut, status_code=status.HTTP_201_CREATED)
def create_package(
    payload: PackageCreate,
    current_user: User = Depends(require_role(UserRole.VENDOR)),
    db: Session = Depends(get_db),
):
    if current_user.vendor_status != VendorVerificationStatus.APPROVED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun Vendor Anda belum diverifikasi oleh Admin sehingga belum dapat mempublikasikan paket",
        )

    pkg = Package(
        vendor_id=current_user.id,
        judul=payload.judul,
        deskripsi=payload.deskripsi,
        lokasi=payload.lokasi,
        harga=payload.harga,
        kategori=payload.kategori,
        foto_url=payload.foto_url,
    )
    db.add(pkg)
    db.flush()

    if payload.schedules:
        for sc in payload.schedules:
            db.add(Schedule(package_id=pkg.id, tanggal=sc.tanggal, kuota_tersedia=sc.kuota_tersedia))

    db.commit()
    db.refresh(pkg)
    return serialize_package(pkg)


@router.put("/{package_id}", response_model=PackageOut)
def update_package(
    package_id: int,
    payload: PackageUpdate,
    current_user: User = Depends(require_role(UserRole.VENDOR)),
    db: Session = Depends(get_db),
):
    pkg = db.query(Package).filter(Package.id == package_id).first()
    if not pkg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paket tidak ditemukan")
    if pkg.vendor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bukan paket milik Anda")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(pkg, field, value)

    db.commit()
    db.refresh(pkg)
    return serialize_package(pkg)


@router.delete("/{package_id}")
def delete_package(
    package_id: int,
    current_user: User = Depends(require_role(UserRole.VENDOR)),
    db: Session = Depends(get_db),
):
    pkg = db.query(Package).filter(Package.id == package_id).first()
    if not pkg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paket tidak ditemukan")
    if pkg.vendor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bukan paket milik Anda")

    db.delete(pkg)
    db.commit()
    return {"message": "Paket wisata berhasil dihapus"}


@router.post("/{package_id}/schedules", response_model=ScheduleOut, status_code=status.HTTP_201_CREATED)
def add_schedule(
    package_id: int,
    payload: ScheduleCreate,
    current_user: User = Depends(require_role(UserRole.VENDOR)),
    db: Session = Depends(get_db),
):
    pkg = db.query(Package).filter(Package.id == package_id).first()
    if not pkg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paket tidak ditemukan")
    if pkg.vendor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bukan paket milik Anda")

    sched = Schedule(package_id=pkg.id, tanggal=payload.tanggal, kuota_tersedia=payload.kuota_tersedia)
    db.add(sched)
    db.commit()
    db.refresh(sched)
    return sched


@router.put("/schedules/{schedule_id}", response_model=ScheduleOut)
def update_schedule(
    schedule_id: int,
    payload: ScheduleUpdate,
    current_user: User = Depends(require_role(UserRole.VENDOR)),
    db: Session = Depends(get_db),
):
    sched = db.query(Schedule).filter(Schedule.id == schedule_id).first()
    if not sched:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Jadwal tidak ditemukan")
    if sched.package.vendor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bukan jadwal milik Anda")

    if payload.tanggal is not None:
        sched.tanggal = payload.tanggal
    if payload.kuota_tersedia is not None:
        sched.kuota_tersedia = payload.kuota_tersedia

    db.commit()
    db.refresh(sched)
    return sched
