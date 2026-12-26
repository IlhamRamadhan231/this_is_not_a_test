from sqlalchemy.orm import Session
from app.models.models import Package, Booking, Itinerary, Review, BookingStatus


def serialize_package(pkg: Package) -> dict:
    ratings = [r.rating for r in pkg.reviews] if pkg.reviews else []
    avg_rating = round(sum(ratings) / len(ratings), 1) if ratings else 0.0
    reviews_out = []
    for r in (pkg.reviews or []):
        reviews_out.append({
            "id": r.id,
            "traveler_id": r.traveler_id,
            "traveler_nama": r.traveler.nama if r.traveler else "Traveler",
            "package_id": r.package_id,
            "rating": r.rating,
            "komentar": r.komentar,
            "created_at": r.created_at,
        })
    schedules_out = [
        {
            "id": s.id,
            "package_id": s.package_id,
            "tanggal": s.tanggal,
            "kuota_tersedia": s.kuota_tersedia,
        }
        for s in sorted(pkg.schedules or [], key=lambda x: x.tanggal)
    ]
    return {
        "id": pkg.id,
        "vendor_id": pkg.vendor_id,
        "vendor_nama": pkg.vendor.nama if pkg.vendor else "Vendor",
        "judul": pkg.judul,
        "deskripsi": pkg.deskripsi,
        "lokasi": pkg.lokasi,
        "harga": pkg.harga,
        "kategori": pkg.kategori,
        "foto_url": pkg.foto_url,
        "average_rating": avg_rating,
        "review_count": len(ratings),
        "schedules": schedules_out,
        "reviews": reviews_out,
    }


def serialize_booking(b: Booking) -> dict:
    return {
        "id": b.id,
        "traveler_id": b.traveler_id,
        "traveler_nama": b.traveler.nama if b.traveler else None,
        "package_id": b.package_id,
        "package_judul": b.package.judul if b.package else None,
        "package_lokasi": b.package.lokasi if b.package else None,
        "schedule_id": b.schedule_id,
        "tanggal_wisata": b.schedule.tanggal if b.schedule else None,
        "jumlah_peserta": b.jumlah_peserta,
        "total_harga": b.total_harga,
        "payment_status": b.payment_status,
        "status": b.status,
        "created_at": b.created_at,
    }


def serialize_itinerary(itin: Itinerary) -> dict:
    items_out = []
    for item in (itin.items or []):
        items_out.append({
            "id": item.id,
            "itinerary_id": item.itinerary_id,
            "package_id": item.package_id,
            "package_judul": item.package.judul if item.package else None,
            "package_lokasi": item.package.lokasi if item.package else None,
            "package_harga": item.package.harga if item.package else None,
            "tanggal": item.tanggal,
            "urutan": item.urutan,
            "catatan": item.catatan,
        })
    return {
        "id": itin.id,
        "traveler_id": itin.traveler_id,
        "judul": itin.judul,
        "tanggal_mulai": itin.tanggal_mulai,
        "tanggal_selesai": itin.tanggal_selesai,
        "items": items_out,
    }


def traveler_can_review(db: Session, traveler_id: int, package_id: int) -> bool:
    completed = (
        db.query(Booking)
        .filter(
            Booking.traveler_id == traveler_id,
            Booking.package_id == package_id,
            Booking.status == BookingStatus.COMPLETED,
        )
        .first()
    )
    return completed is not None
