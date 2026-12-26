from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.models import Itinerary, ItineraryItem, Package, User, UserRole
from app.schemas.schemas import (
    ItineraryCreate,
    ItineraryOut,
    ItineraryItemCreate,
    ItineraryItemUpdate,
    ItineraryItemOut,
)
from app.routers.deps import require_role
from app.services.helpers import serialize_itinerary

router = APIRouter(prefix="/itineraries", tags=["Itineraries"])


@router.get("", response_model=List[ItineraryOut])
def list_itineraries(
    current_user: User = Depends(require_role(UserRole.TRAVELER)),
    db: Session = Depends(get_db),
):
    itins = (
        db.query(Itinerary)
        .filter(Itinerary.traveler_id == current_user.id)
        .order_by(Itinerary.created_at.desc())
        .all()
    )
    return [serialize_itinerary(i) for i in itins]


@router.post("", response_model=ItineraryOut, status_code=status.HTTP_201_CREATED)
def create_itinerary(
    payload: ItineraryCreate,
    current_user: User = Depends(require_role(UserRole.TRAVELER)),
    db: Session = Depends(get_db),
):
    if payload.tanggal_selesai < payload.tanggal_mulai:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tanggal selesai tidak boleh lebih awal dari tanggal mulai",
        )
    itin = Itinerary(
        traveler_id=current_user.id,
        judul=payload.judul,
        tanggal_mulai=payload.tanggal_mulai,
        tanggal_selesai=payload.tanggal_selesai,
    )
    db.add(itin)
    db.commit()
    db.refresh(itin)
    return serialize_itinerary(itin)


@router.post("/{itinerary_id}/items", response_model=ItineraryItemOut, status_code=status.HTTP_201_CREATED)
def add_itinerary_item(
    itinerary_id: int,
    payload: ItineraryItemCreate,
    current_user: User = Depends(require_role(UserRole.TRAVELER)),
    db: Session = Depends(get_db),
):
    itin = db.query(Itinerary).filter(Itinerary.id == itinerary_id).first()
    if not itin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Itinerary tidak ditemukan")
    if itin.traveler_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bukan itinerary milik Anda")

    pkg = db.query(Package).filter(Package.id == payload.package_id).first()
    if not pkg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paket wisata tidak ditemukan")

    item = ItineraryItem(
        itinerary_id=itin.id,
        package_id=pkg.id,
        tanggal=payload.tanggal,
        urutan=payload.urutan,
        catatan=payload.catatan,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "id": item.id,
        "itinerary_id": item.itinerary_id,
        "package_id": item.package_id,
        "package_judul": pkg.judul,
        "package_lokasi": pkg.lokasi,
        "package_harga": pkg.harga,
        "tanggal": item.tanggal,
        "urutan": item.urutan,
        "catatan": item.catatan,
    }


@router.put("/items/{item_id}", response_model=ItineraryItemOut)
def update_itinerary_item(
    item_id: int,
    payload: ItineraryItemUpdate,
    current_user: User = Depends(require_role(UserRole.TRAVELER)),
    db: Session = Depends(get_db),
):
    item = db.query(ItineraryItem).filter(ItineraryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item itinerary tidak ditemukan")
    if item.itinerary.traveler_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bukan item milik Anda")

    if payload.tanggal is not None:
        item.tanggal = payload.tanggal
    if payload.urutan is not None:
        item.urutan = payload.urutan
    if payload.catatan is not None:
        item.catatan = payload.catatan

    db.commit()
    db.refresh(item)
    return {
        "id": item.id,
        "itinerary_id": item.itinerary_id,
        "package_id": item.package_id,
        "package_judul": item.package.judul if item.package else None,
        "package_lokasi": item.package.lokasi if item.package else None,
        "package_harga": item.package.harga if item.package else None,
        "tanggal": item.tanggal,
        "urutan": item.urutan,
        "catatan": item.catatan,
    }


@router.delete("/items/{item_id}")
def delete_itinerary_item(
    item_id: int,
    current_user: User = Depends(require_role(UserRole.TRAVELER)),
    db: Session = Depends(get_db),
):
    item = db.query(ItineraryItem).filter(ItineraryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item itinerary tidak ditemukan")
    if item.itinerary.traveler_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bukan item milik Anda")

    db.delete(item)
    db.commit()
    return {"message": "Item itinerary berhasil dihapus"}
