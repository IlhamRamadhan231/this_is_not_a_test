"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { apiRequest, formatRupiah, getAuthSession } from "@/lib/api";

export default function VendorDashboard() {
  const [me, setMe] = useState(null);
  const [packages, setPackages] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [judul, setJudul] = useState("");
  const [lokasi, setLokasi] = useState("");
  const [kategori, setKategori] = useState("Pantai & Bahari");
  const [harga, setHarga] = useState("");
  const [deskripsi, setDeskripsi] = useState("");
  const [jadwalTanggal, setJadwalTanggal] = useState("");
  const [jadwalKuota, setJadwalKuota] = useState("10");

  const session = typeof window !== "undefined" ? getAuthSession() : null;
  const user = session ? session.user : null;

  async function loadVendorData() {
    if (!user || user.role !== "vendor") return;
    setError("");
    try {
      const [profile, pkgs, bkgs] = await Promise.all([
        apiRequest("/auth/me"),
        apiRequest("/packages/vendor/mine"),
        apiRequest("/bookings/vendor"),
      ]);
      setMe(profile);
      setPackages(pkgs || []);
      setBookings(bkgs || []);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadVendorData();
  }, []);

  async function handleCreatePackage(e) {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      const schedules =
        jadwalTanggal ? [{ tanggal: jadwalTanggal, kuota_tersedia: Number(jadwalKuota) }] : [];
      await apiRequest("/packages", {
        method: "POST",
        body: JSON.stringify({
          judul,
          lokasi,
          kategori,
          harga: Number(harga),
          deskripsi,
          schedules,
        }),
      });
      setJudul("");
      setLokasi("");
      setHarga("");
      setDeskripsi("");
      setJadwalTanggal("");
      setMessage("Paket wisata berhasil ditambahkan.");
      loadVendorData();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDeletePackage(pkgId) {
    setError("");
    try {
      await apiRequest(`/packages/${pkgId}`, { method: "DELETE" });
      setMessage("Paket wisata dihapus.");
      loadVendorData();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleUpdateBookingStatus(bookingId, status) {
    setError("");
    try {
      await apiRequest(`/bookings/${bookingId}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status }),
      });
      setMessage(`Status pesanan diubah menjadi ${status}.`);
      loadVendorData();
    } catch (err) {
      setError(err.message);
    }
  }

  if (!user || user.role !== "vendor") {
    return (
      <div className="bg-white p-6 rounded-xl border border-slate-200 text-sm text-slate-700">
        Silakan <Link href="/login" className="text-teal-700 font-semibold underline">masuk sebagai Vendor</Link> untuk mengakses dashboard ini.
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Dashboard Vendor</h1>
          <p className="text-sm text-slate-500">Kelola paket wisata, jadwal &amp; kuota, serta pesanan masuk.</p>
        </div>
        {me && (
          <span className="text-xs font-semibold px-3 py-1.5 rounded-full bg-slate-100 text-slate-800">
            Status Verifikasi: {me.vendor_status.toUpperCase()}
          </span>
        )}
      </div>

      {message && <div className="bg-emerald-50 text-emerald-800 p-3 rounded-lg text-sm">{message}</div>}
      {error && <div className="bg-red-50 text-red-700 p-3 rounded-lg text-sm">{error}</div>}

      <section className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Tambah Paket Wisata Baru</h2>
        <form onSubmit={handleCreatePackage} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          <input
            type="text"
            required
            placeholder="Judul paket wisata"
            value={judul}
            onChange={(e) => setJudul(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
          />
          <input
            type="text"
            required
            placeholder="Lokasi"
            value={lokasi}
            onChange={(e) => setLokasi(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
          />
          <select
            value={kategori}
            onChange={(e) => setKategori(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm bg-white"
          >
            <option value="Pantai & Bahari">Pantai &amp; Bahari</option>
            <option value="Gunung & Alam">Gunung &amp; Alam</option>
            <option value="Budaya & Sejarah">Budaya &amp; Sejarah</option>
          </select>
          <input
            type="number"
            required
            min="1000"
            placeholder="Harga (Rp)"
            value={harga}
            onChange={(e) => setHarga(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
          />
          <input
            type="date"
            value={jadwalTanggal}
            onChange={(e) => setJadwalTanggal(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
          />
          <input
            type="number"
            min="1"
            placeholder="Kuota awal"
            value={jadwalKuota}
            onChange={(e) => setJadwalKuota(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
          />
          <textarea
            required
            rows={2}
            placeholder="Deskripsi lengkap paket wisata..."
            value={deskripsi}
            onChange={(e) => setDeskripsi(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm sm:col-span-2 lg:col-span-3"
          />
          <button
            type="submit"
            className="bg-teal-600 hover:bg-teal-700 text-white font-semibold py-2.5 px-4 rounded-lg text-sm sm:w-fit"
          >
            Simpan Paket Wisata
          </button>
        </form>
      </section>

      <section className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Daftar Paket Saya ({packages.length})</h2>
        <div className="space-y-3">
          {packages.map((p) => (
            <div
              key={p.id}
              className="border border-slate-200 rounded-lg p-4 flex flex-wrap items-center justify-between gap-3"
            >
              <div>
                <p className="font-semibold text-slate-900">{p.judul}</p>
                <p className="text-xs text-slate-500">
                  {p.lokasi} • {p.kategori} • {formatRupiah(p.harga)}
                </p>
              </div>
              <button
                onClick={() => handleDeletePackage(p.id)}
                className="text-xs px-3 py-1.5 rounded-lg border border-red-300 text-red-700 hover:bg-red-50"
              >
                Hapus
              </button>
            </div>
          ))}
        </div>
      </section>

      <section className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Pesanan Masuk ({bookings.length})</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="border-b border-slate-200 text-xs text-slate-500 uppercase">
              <tr>
                <th className="py-2 pr-4">Traveler</th>
                <th className="py-2 pr-4">Paket</th>
                <th className="py-2 pr-4">Peserta</th>
                <th className="py-2 pr-4">Total</th>
                <th className="py-2 pr-4">Status</th>
                <th className="py-2">Ubah Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {bookings.map((b) => (
                <tr key={b.id}>
                  <td className="py-3 pr-4">{b.traveler_nama}</td>
                  <td className="py-3 pr-4 font-medium">{b.package_judul}</td>
                  <td className="py-3 pr-4">{b.jumlah_peserta}</td>
                  <td className="py-3 pr-4">{formatRupiah(b.total_harga)}</td>
                  <td className="py-3 pr-4 font-semibold">{b.status}</td>
                  <td className="py-3 flex flex-wrap gap-1.5">
                    {["Confirmed", "Completed", "Cancelled"].map((st) => (
                      <button
                        key={st}
                        onClick={() => handleUpdateBookingStatus(b.id, st)}
                        className="text-xs px-2 py-1 rounded border border-slate-300 hover:bg-slate-50"
                      >
                        {st}
                      </button>
                    ))}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
