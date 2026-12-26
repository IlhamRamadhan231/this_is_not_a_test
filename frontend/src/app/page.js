"use client";

import { useEffect, useState } from "react";
import { apiRequest } from "@/lib/api";
import PackageCard from "@/components/PackageCard";

export default function HomePage() {
  const [packages, setPackages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [q, setQ] = useState("");
  const [lokasi, setLokasi] = useState("");
  const [kategori, setKategori] = useState("Semua");
  const [maxHarga, setMaxHarga] = useState("");
  const [minRating, setMinRating] = useState("");

  async function fetchPackages(filters = {}) {
    setLoading(true);
    setError("");
    try {
      const params = new URLSearchParams();
      if (filters.q) params.set("q", filters.q);
      if (filters.lokasi) params.set("lokasi", filters.lokasi);
      if (filters.kategori && filters.kategori !== "Semua") params.set("kategori", filters.kategori);
      if (filters.maxHarga) params.set("max_harga", filters.maxHarga);
      if (filters.minRating) params.set("min_rating", filters.minRating);

      const queryString = params.toString();
      const data = await apiRequest(`/packages${queryString ? `?${queryString}` : ""}`);
      setPackages(data || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchPackages();
  }, []);

  function handleFilterSubmit(e) {
    e.preventDefault();
    fetchPackages({ q, lokasi, kategori, maxHarga, minRating });
  }

  function handleReset() {
    setQ("");
    setLokasi("");
    setKategori("Semua");
    setMaxHarga("");
    setMinRating("");
    fetchPackages({});
  }

  return (
    <div className="space-y-8">
      <section className="bg-gradient-to-r from-teal-700 to-cyan-700 text-white rounded-2xl p-6 sm:p-10 shadow-sm">
        <div className="max-w-2xl space-y-3">
          <span className="inline-block text-xs font-semibold uppercase tracking-wider bg-white/15 px-3 py-1 rounded-full">
            Perencanaan &amp; Pemesanan Wisata Terpadu
          </span>
          <h1 className="text-2xl sm:text-4xl font-bold leading-tight">
            Rencanakan Perjalanan Impian &amp; Pesan Paket Wisata Terbaik
          </h1>
          <p className="text-sm sm:text-base text-teal-50">
            Temukan destinasi unggulan, susun itinerary harian secara terstruktur, dan pesan paket dari mitra wisata terverifikasi.
          </p>
        </div>
      </section>

      <form
        onSubmit={handleFilterSubmit}
        className="bg-white p-4 sm:p-6 rounded-xl border border-slate-200 shadow-sm grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3"
      >
        <input
          type="text"
          placeholder="Cari paket wisata..."
          value={q}
          onChange={(e) => setQ(e.target.value)}
          className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
        />
        <input
          type="text"
          placeholder="Lokasi (mis. Bali)"
          value={lokasi}
          onChange={(e) => setLokasi(e.target.value)}
          className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
        />
        <select
          value={kategori}
          onChange={(e) => setKategori(e.target.value)}
          className="border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
        >
          <option value="Semua">Semua Kategori</option>
          <option value="Pantai & Bahari">Pantai &amp; Bahari</option>
          <option value="Gunung & Alam">Gunung &amp; Alam</option>
          <option value="Budaya & Sejarah">Budaya &amp; Sejarah</option>
        </select>
        <input
          type="number"
          placeholder="Maks Harga (Rp)"
          value={maxHarga}
          onChange={(e) => setMaxHarga(e.target.value)}
          className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
        />
        <select
          value={minRating}
          onChange={(e) => setMinRating(e.target.value)}
          className="border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
        >
          <option value="">Semua Rating</option>
          <option value="4">Rating 4.0+</option>
          <option value="4.5">Rating 4.5+</option>
        </select>
        <div className="flex gap-2">
          <button
            type="submit"
            className="flex-1 bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold rounded-lg px-4 py-2"
          >
            Cari
          </button>
          <button
            type="button"
            onClick={handleReset}
            className="border border-slate-300 hover:bg-slate-50 text-slate-700 text-sm rounded-lg px-3 py-2"
          >
            Reset
          </button>
        </div>
      </form>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          {error}
        </div>
      )}

      {loading ? (
        <p className="text-slate-500 text-sm">Memuat daftar paket wisata...</p>
      ) : packages.length === 0 ? (
        <div className="bg-white border border-slate-200 rounded-xl p-8 text-center text-slate-500 text-sm">
          Belum ada paket wisata yang sesuai dengan filter pencarian.
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {packages.map((pkg) => (
            <PackageCard key={pkg.id} pkg={pkg} />
          ))}
        </div>
      )}
    </div>
  );
}
