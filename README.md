# TRAVORA — Platform Perencanaan dan Pemesanan Perjalanan Wisata

Aplikasi web sesuai dokumen SRS TRAVORA dengan:
- **Backend:** Python (FastAPI, SQLAlchemy ORM, JWT Access & Refresh Token, bcrypt)
- **Database:** PostgreSQL
- **Frontend:** Node.js (Next.js App Router menggunakan **JavaScript `.js` / `.jsx`**, tanpa TypeScript/`.tsx`)

## 1. Menjalankan Backend (FastAPI + PostgreSQL)

1. Pastikan PostgreSQL berjalan dan buat database `travora` serta user `travora` (password `travora`):
   ```sql
   CREATE USER travora WITH PASSWORD 'travora';
   CREATE DATABASE travora OWNER travora;
   ```
2. Masuk ke folder `backend`:
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate   # Windows
   pip install -r requirements.txt
   copy .env.example .env
   ```
3. Isi data awal (seed) dan jalankan server:
   ```bash
   python seed.py
   uvicorn app.main:app --reload
   ```
   Dokumentasi API tersedia di `http://127.0.0.1:8000/docs`.

## 2. Menjalankan Frontend (Node.js / Next.js JavaScript)

1. Masuk ke folder `frontend`:
   ```bash
   cd frontend
   npm install
   ```
2. Jalankan server pengembangan:
   ```bash
   npm run dev
   ```
   Buka `http://localhost:3000`.

## Akun Demo (dari `seed.py`)
- **Admin:** `admin@travora.id` / `admin123`
- **Vendor:** `vendor@travora.id` / `vendor123`
- **Traveler:** `traveler@travora.id` / `traveler123`
