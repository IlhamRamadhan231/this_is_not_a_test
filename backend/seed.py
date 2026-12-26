from datetime import date, timedelta
from app.db.session import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models.models import (
    User,
    Package,
    Schedule,
    Booking,
    Itinerary,
    ItineraryItem,
    Review,
    UserRole,
    UserStatus,
    VendorVerificationStatus,
    BookingStatus,
)


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        today = date.today()

        admin = db.query(User).filter_by(email="admin@travora.id").first()
        if not admin:
            admin = User(
                nama="Admin Travora",
                email="admin@travora.id",
                password_hash=get_password_hash("admin123"),
                role=UserRole.ADMIN,
                status=UserStatus.ACTIVE,
                vendor_status=VendorVerificationStatus.APPROVED,
            )
            db.add(admin)

        vendor1 = db.query(User).filter_by(email="vendor@travora.id").first()
        if not vendor1:
            vendor1 = User(
                nama="Nusantara Eksplora Tour",
                email="vendor@travora.id",
                password_hash=get_password_hash("vendor123"),
                role=UserRole.VENDOR,
                status=UserStatus.ACTIVE,
                vendor_status=VendorVerificationStatus.APPROVED,
            )
            db.add(vendor1)

        vendor_pending = db.query(User).filter_by(email="pending.vendor@travora.id").first()
        if not vendor_pending:
            vendor_pending = User(
                nama="Borneo Rimba Wisata",
                email="pending.vendor@travora.id",
                password_hash=get_password_hash("vendor123"),
                role=UserRole.VENDOR,
                status=UserStatus.ACTIVE,
                vendor_status=VendorVerificationStatus.PENDING,
            )
            db.add(vendor_pending)

        traveler = db.query(User).filter_by(email="traveler@travora.id").first()
        if not traveler:
            traveler = User(
                nama="Ilham Wisatawan",
                email="traveler@travora.id",
                password_hash=get_password_hash("traveler123"),
                role=UserRole.TRAVELER,
                status=UserStatus.ACTIVE,
                vendor_status=VendorVerificationStatus.APPROVED,
            )
            db.add(traveler)

        db.flush()

        extra_packages_data = [
            {
                "judul": "Eksplorasi Raja Ampat & Piaynemo 4D3N",
                "deskripsi": "Jelajahi gugusan pulau karst Piaynemo, Telaga Bintang, dan snorkeling di perairan jernih Raja Ampat.",
                "lokasi": "Papua Barat Daya",
                "harga": 4850000,
                "kategori": "Pantai & Bahari",
                "foto_url": "https://images.unsplash.com/photo-1516690561799-46d8f74f9abf?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Petualangan Labuan Bajo & Pulau Komodo 3D2N",
                "deskripsi": "Trekking di Pulau Padar, melihat Komodo secara langsung, dan bersantai di Pink Beach.",
                "lokasi": "Nusa Tenggara Timur",
                "harga": 3200000,
                "kategori": "Pantai & Bahari",
                "foto_url": "https://images.unsplash.com/photo-1518509562904-e7ef99cdcc86?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Pesona Danau Toba & Pulau Samosir 3D2N",
                "deskripsi": "Nikmati panorama Danau Toba, Bukit Holbung, dan wisata budaya di Pulau Samosir.",
                "lokasi": "Sumatera Utara",
                "harga": 1450000,
                "kategori": "Gunung & Alam",
                "foto_url": "https://images.unsplash.com/photo-1588668214407-6ea9a6d8c272?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Wisata Alam & Kawah Putih Bandung 2D1N",
                "deskripsi": "Kunjungi Kawah Putih Ciwidey, Perkebunan Teh Rancabali, dan glamping di udara sejuk.",
                "lokasi": "Jawa Barat",
                "harga": 950000,
                "kategori": "Gunung & Alam",
                "foto_url": "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Jelajah Sejarah & Kuliner Kota Tua Jakarta 1D",
                "deskripsi": "Telusuri bangunan bersejarah kawasan Kota Tua, museum, dan kuliner khas Batavia.",
                "lokasi": "DKI Jakarta",
                "harga": 350000,
                "kategori": "Budaya & Sejarah",
                "foto_url": "https://images.unsplash.com/photo-1555899434-94d1368aa7af?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Wisata Budaya & Pusaka Solo 2D1N",
                "deskripsi": "Kunjungi Keraton Surakarta, Pura Mangkunegaran, sentra batik Laweyan, dan kuliner malam Solo.",
                "lokasi": "Jawa Tengah",
                "harga": 780000,
                "kategori": "Budaya & Sejarah",
                "foto_url": "https://images.unsplash.com/photo-1596402184320-417e7178b2cd?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Eksplorasi Pantai Pink & Sembalun Lombok 3D2N",
                "deskripsi": "Nikmati hamparan padang savana Sembalun, Bukit Pergasingan, dan keindahan Pantai Pink Lombok.",
                "lokasi": "Nusa Tenggara Barat",
                "harga": 1850000,
                "kategori": "Pantai & Bahari",
                "foto_url": "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Pesona Belitung & Pulau Lengkuas 3D2N",
                "deskripsi": "Island hopping di perairan granit Belitung, Mercusuar Pulau Lengkuas, dan Pantai Tanjung Tinggi.",
                "lokasi": "Kepulauan Bangka Belitung",
                "harga": 1650000,
                "kategori": "Pantai & Bahari",
                "foto_url": "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Wisata Alam & Budaya Toraja 4D3N",
                "deskripsi": "Jelajahi rumah adat Tongkonan, tradisi budaya Toraja, dan perbukitan hijau di Sulawesi Selatan.",
                "lokasi": "Sulawesi Selatan",
                "harga": 2750000,
                "kategori": "Budaya & Sejarah",
                "foto_url": "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Eksplorasi Banda Neira & Benteng Belgica 4D3N",
                "deskripsi": "Menyelami sejarah rempah Nusantara di Banda Neira, Benteng Belgica, dan snorkeling terumbu karang.",
                "lokasi": "Maluku",
                "harga": 3950000,
                "kategori": "Budaya & Sejarah",
                "foto_url": "https://images.unsplash.com/photo-1500375592092-40eb2168fd21?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Petualangan Derawan & Pulau Maratua 3D2N",
                "deskripsi": "Berjalan di atas pasir putih Pulau Maratua, melihat penyu, dan menikmati laguna biru Kalimantan Timur.",
                "lokasi": "Kalimantan Timur",
                "harga": 2900000,
                "kategori": "Pantai & Bahari",
                "foto_url": "https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?auto=format&fit=crop&w=900&q=80",
            },
            {
                "judul": "Wisata Bahari & Sejarah Sabang Pulau Weh 3D2N",
                "deskripsi": "Kunjungi Tugu Nol Kilometer Indonesia, Pantai Iboih, dan spot snorkeling air jernih di Sabang.",
                "lokasi": "Aceh",
                "harga": 1550000,
                "kategori": "Pantai & Bahari",
                "foto_url": "https://images.unsplash.com/photo-1519046904884-53103b34b206?auto=format&fit=crop&w=900&q=80",
            },
        ]

        existing_titles = {row[0] for row in db.query(Package.judul).all()}
        extra_packages = [
            Package(
                vendor_id=vendor1.id,
                judul=item["judul"],
                deskripsi=item["deskripsi"],
                lokasi=item["lokasi"],
                harga=item["harga"],
                kategori=item["kategori"],
                foto_url=item["foto_url"],
            )
            for item in extra_packages_data
            if item["judul"] not in existing_titles
        ]

        if extra_packages:
            db.add_all(extra_packages)
            db.flush()

            for pkg in extra_packages:
                db.add_all([
                    Schedule(package_id=pkg.id, tanggal=today + timedelta(days=7), kuota_tersedia=12),
                    Schedule(package_id=pkg.id, tanggal=today + timedelta(days=14), kuota_tersedia=15),
                ])

        p1 = db.query(Package).filter_by(judul="Eksplorasi Pantai & Sunset Nusa Penida 2D1N").first()
        p2 = db.query(Package).filter_by(judul="Sunrise Bromo & Kawah Ijen 3D2N").first()
        p3 = db.query(Package).filter_by(judul="Wisata Budaya & Kuliner Jogja 2D1N").first()

        created_initial = False
        if not p1:
            p1 = Package(
                vendor_id=vendor1.id,
                judul="Eksplorasi Pantai & Sunset Nusa Penida 2D1N",
                deskripsi="Nikmati tebing Kelingking, Broken Beach, dan snorkeling di Crystal Bay bersama pemandu lokal berpengalaman.",
                lokasi="Bali",
                harga=1250000,
                kategori="Pantai & Bahari",
                foto_url="https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=900&q=80",
            )
            db.add(p1)
            created_initial = True

        if not p2:
            p2 = Package(
                vendor_id=vendor1.id,
                judul="Sunrise Bromo & Kawah Ijen 3D2N",
                deskripsi="Petualangan melihat matahari terbit Gunung Bromo dan api biru Kawah Ijen dengan transportasi nyaman.",
                lokasi="Jawa Timur",
                harga=1650000,
                kategori="Gunung & Alam",
                foto_url="https://images.unsplash.com/photo-1588668214407-6ea9a6d8c272?auto=format&fit=crop&w=900&q=80",
            )
            db.add(p2)
            created_initial = True

        if not p3:
            p3 = Package(
                vendor_id=vendor1.id,
                judul="Wisata Budaya & Kuliner Jogja 2D1N",
                deskripsi="Jelajahi Candi Prambanan, Keraton Yogyakarta, dan wisata kuliner malam khas Jogja.",
                lokasi="Yogyakarta",
                harga=850000,
                kategori="Budaya & Sejarah",
                foto_url="https://images.unsplash.com/photo-1555400038-63f5ba51797a?auto=format&fit=crop&w=900&q=80",
            )
            db.add(p3)
            created_initial = True

        db.flush()

        if created_initial and db.query(Schedule).count() == 0:
            s1 = Schedule(package_id=p1.id, tanggal=today + timedelta(days=7), kuota_tersedia=12)
            s2 = Schedule(package_id=p1.id, tanggal=today + timedelta(days=14), kuota_tersedia=15)
            s3 = Schedule(package_id=p2.id, tanggal=today + timedelta(days=10), kuota_tersedia=8)
            s4 = Schedule(package_id=p3.id, tanggal=today + timedelta(days=5), kuota_tersedia=20)
            db.add_all([s1, s2, s3, s4])
            db.flush()

            b1 = Booking(
                traveler_id=traveler.id,
                package_id=p3.id,
                schedule_id=s4.id,
                jumlah_peserta=2,
                total_harga=p3.harga * 2,
                payment_status="Simulated Paid",
                status=BookingStatus.COMPLETED,
            )
            b2 = Booking(
                traveler_id=traveler.id,
                package_id=p1.id,
                schedule_id=s1.id,
                jumlah_peserta=2,
                total_harga=p1.harga * 2,
                payment_status="Simulated Paid",
                status=BookingStatus.CONFIRMED,
            )
            db.add_all([b1, b2])

            itin = Itinerary(
                traveler_id=traveler.id,
                judul="Liburan Akhir Tahun Seru",
                tanggal_mulai=today + timedelta(days=5),
                tanggal_selesai=today + timedelta(days=10),
            )
            db.add(itin)
            db.flush()

            db.add_all([
                ItineraryItem(
                    itinerary_id=itin.id,
                    package_id=p3.id,
                    tanggal=today + timedelta(days=5),
                    urutan=1,
                    catatan="Mulai perjalanan budaya di Jogja",
                ),
                ItineraryItem(
                    itinerary_id=itin.id,
                    package_id=p1.id,
                    tanggal=today + timedelta(days=7),
                    urutan=1,
                    catatan="Lanjut eksplor pantai di Bali",
                ),
            ])

            db.add(
                Review(
                    traveler_id=traveler.id,
                    package_id=p3.id,
                    rating=5,
                    komentar="Pemandu ramah, itinerary terstruktur rapi, dan kuliner Jogja sangat memuaskan!",
                )
            )

        db.commit()
        print("Seed data TRAVORA berhasil dibuat!")
        print("Akun demo:")
        print("  Admin    : admin@travora.id / admin123")
        print("  Vendor   : vendor@travora.id / vendor123")
        print("  Traveler : traveler@travora.id / traveler123")
    finally:
        db.close()
if __name__ == "__main__":
    seed()
