"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { apiRequest, formatRupiah, getAuthSession } from "@/lib/api";

export default function PackageDetailPage() {
  const params = useParams();
  const router = useRouter();
  const packageId = params.id;

  const [pkg, setPkg] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [scheduleId, setScheduleId] = useState("");
  const [jumlahPeserta, setJumlahPeserta] = useState(1);

  const [itineraries, setItineraries] = useState([]);
  const [selectedItineraryId, setSelectedItineraryId] = useState("");
  const [itemDate, setItemDate] = useState("");
  const [itemNote, setItemNote] = useState("");

  const [rating, setRating] = useState(5);
  const [komentar, setKomentar] = useState("");

  const session = typeof window !== "undefined" ? getAuthSession() : null;
  const user = session ? session.user : null;

  async function loadDetail() {
    setLoading(true);
    setError("");
    try {
      const data = await apiRequest(`/packages/${packageId}`);
      setPkg(data);
      if (data.schedules && data.schedules.length > 0) {
        setScheduleId(String(data.schedules[0].id));
        setItemDate(data.schedules[0].tanggal);
      }
      if (user && user.role === "traveler") {
        const itins = await apiRequest("/itineraries");
        setItineraries(itins || []);
        if (itins && itins.length > 0) {
          setSelectedItineraryId(String(itins[0].id));
        }
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (packageId) loadDetail();
  }, [packageId]);

  async function handleBooking(e) {
    e.preventDefault();
    setError("");
    setMessage("");
    if (!user) {
      router.push("/login");
      return;
    }
    if (user.role !== "traveler") {
      setError("Hanya akun Traveler yang dapat memesan paket wisata.");
      return;
    }
    try {
      await apiRequest("/bookings", {
        method: "POST",
        body: JSON.stringify({
          package_id: Number(packageId),
          schedule_id: Number(scheduleId),
          jumlah_peserta: Number(jumlahPeserta),
        }),
      });
      setMessage("Pemesanan berhasil dibuat (status: Pending, pembayaran disimulasikan lunas).");
      loadDetail();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleAddItinerary(e) {
    e.preventDefault();
    setError("");
    setMessage("");
    if (!user || user.role !== "traveler") {
      setError("Masuk sebagai Traveler untuk menambahkan ke itinerary.");
      return;
    }
    try {
      await apiRequest(`/itineraries/${selectedItineraryId}/items`, {
        method: "POST",
        body: JSON.stringify({
          package_id: Number(packageId),
          tanggal: itemDate,
          urutan: 1,
          catatan: itemNote || null,
        }),
      });
      setItemNote("");
      setMessage("Paket berhasil ditambahkan ke itinerary Anda.");
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleReview(e) {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      await apiRequest("/reviews", {
        method: "POST",
        body: JSON.stringify({
          package_id: Number(packageId),
          rating: Number(rating),
          komentar,
        }),
      });
      setKomentar("");
      setMessage("Ulasan berhasil disimpan.");
      loadDetail();
    } catch (err) {
      setError(err.message);
    }
  }

  if (loading) return <p className="text-sm text-slate-500">Memuat detail paket...</p>;
  if (!pkg) return <p className="text-sm text-red-600">{error || "Paket tidak ditemukan."}</p>;

  const imageSrc =
    pkg.foto_url ||
    "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=900&q=80";

  return (
    <div className="space-y-8">
      {message && (
        <div className="bg-emerald-50 border border-emerald-200 text-emerald-800 px-4 py-3 rounded-lg text-sm">
          {message}
        </div>
      )}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6 bg-white p-6 rounded-xl border border-slate-200">
          <img src={imageSrc} alt={pkg.judul} className="w-full h-64 object-cover rounded-xl" />
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-teal-50 text-teal-700">
              {pkg.kategori}
            </span>
            <span className="text-sm font-medium text-slate-700">
              ★ {pkg.average_rating} ({pkg.review_count} ulasan) • Vendor: {pkg.vendor_nama}
            </span>
          </div>
          <h1 className="text-2xl font-bold text-slate-900">{pkg.judul}</h1>
          <p className="text-sm text-slate-500">Lokasi: {pkg.lokasi}</p>
          <p className="text-slate-700 leading-relaxed whitespace-pre-line">{pkg.deskripsi}</p>

          <div>
            <h2 className="font-semibold text-slate-900 mb-2">Jadwal &amp; Kuota Tersedia</h2>
            {pkg.schedules && pkg.schedules.length > 0 ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {pkg.schedules.map((sc) => (
                  <div
                    key={sc.id}
                    className="border border-slate-200 rounded-lg p-3 flex items-center justify-between text-sm"
                  >
                    <span className="font-medium">{sc.tanggal}</span>
                    <span className="text-teal-700 font-semibold">Kuota: {sc.kuota_tersedia}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-500">Belum ada jadwal tersedia.</p>
            )}
          </div>
        </div>

        <div className="space-y-6">
          <form
            onSubmit={handleBooking}
            className="bg-white p-6 rounded-xl border border-slate-200 space-y-4 shadow-sm"
          >
            <div className="flex items-baseline justify-between">
              <span className="text-xs text-slate-500">Harga per peserta</span>
              <span className="text-xl font-bold text-teal-700">{formatRupiah(pkg.harga)}</span>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Pilih Jadwal</label>
              <select
                value={scheduleId}
                onChange={(e) => setScheduleId(e.target.value)}
                required
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
              >
                {(pkg.schedules || []).map((sc) => (
                  <option key={sc.id} value={sc.id}>
                    {sc.tanggal} (Sisa {sc.kuota_tersedia} slot)
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Jumlah Peserta</label>
              <input
                type="number"
                min="1"
                value={jumlahPeserta}
                onChange={(e) => setJumlahPeserta(e.target.value)}
                required
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm"
              />
            </div>

            <div className="border-t border-slate-100 pt-3 flex justify-between text-sm font-semibold">
              <span>Total Estimasi</span>
              <span>{formatRupiah(pkg.harga * Number(jumlahPeserta || 1))}</span>
            </div>

            <button
              type="submit"
              className="w-full bg-teal-600 hover:bg-teal-700 text-white font-semibold py-2.5 rounded-lg text-sm"
            >
              Pesan Paket Sekarang
            </button>
          </form>

          {user && user.role === "traveler" && itineraries.length > 0 && (
            <form
              onSubmit={handleAddItinerary}
              className="bg-white p-6 rounded-xl border border-slate-200 space-y-3"
            >
              <h3 className="font-semibold text-slate-900 text-sm">Tambahkan ke Itinerary</h3>
              <select
                value={selectedItineraryId}
                onChange={(e) => setSelectedItineraryId(e.target.value)}
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
              >
                {itineraries.map((it) => (
                  <option key={it.id} value={it.id}>
                    {it.judul} ({it.tanggal_mulai} s/d {it.tanggal_selesai})
                  </option>
                ))}
              </select>
              <input
                type="date"
                value={itemDate}
                onChange={(e) => setItemDate(e.target.value)}
                required
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm"
              />
              <input
                type="text"
                placeholder="Catatan singkat (opsional)"
                value={itemNote}
                onChange={(e) => setItemNote(e.target.value)}
                className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm"
              />
              <button
                type="submit"
                className="w-full border border-teal-600 text-teal-700 hover:bg-teal-50 font-semibold py-2 rounded-lg text-sm"
              >
                Simpan ke Itinerary
              </button>
            </form>
          )}
        </div>
      </div>

      <section className="bg-white p-6 rounded-xl border border-slate-200 space-y-6">
        <h2 className="text-lg font-bold text-slate-900">Ulasan Wisatawan ({pkg.review_count})</h2>

        {user && user.role === "traveler" && (
          <form onSubmit={handleReview} className="bg-slate-50 p-4 rounded-xl space-y-3 border border-slate-200">
            <p className="text-sm font-semibold text-slate-800">
              Tulis Ulasan (khusus pesanan berstatus Completed)
            </p>
            <div className="flex flex-col sm:flex-row gap-3">
              <select
                value={rating}
                onChange={(e) => setRating(e.target.value)}
                className="border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white sm:w-40"
              >
                <option value="5">5 - Sangat Puas</option>
                <option value="4">4 - Puas</option>
                <option value="3">3 - Cukup</option>
                <option value="2">2 - Kurang</option>
                <option value="1">1 - Buruk</option>
              </select>
              <input
                type="text"
                placeholder="Bagikan pengalaman perjalanan Anda..."
                value={komentar}
                onChange={(e) => setKomentar(e.target.value)}
                className="flex-1 border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
              />
              <button
                type="submit"
                className="bg-teal-600 hover:bg-teal-700 text-white text-sm font-semibold px-4 py-2 rounded-lg"
              >
                Kirim Ulasan
              </button>
            </div>
          </form>
        )}

        <div className="space-y-3">
          {(pkg.reviews || []).length === 0 ? (
            <p className="text-sm text-slate-500">Belum ada ulasan untuk paket ini.</p>
          ) : (
            pkg.reviews.map((rev) => (
              <div key={rev.id} className="border border-slate-200 rounded-lg p-4">
                <div className="flex items-center justify-between text-sm">
                  <span className="font-semibold text-slate-900">{rev.traveler_nama}</span>
                  <span className="text-amber-600 font-semibold">★ {rev.rating}/5</span>
                </div>
                {rev.komentar && <p className="text-sm text-slate-600 mt-1">{rev.komentar}</p>}
              </div>
            ))
          )}
        </div>
      </section>
    </div>
  );
}
