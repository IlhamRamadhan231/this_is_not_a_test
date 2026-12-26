"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { apiRequest, formatRupiah, getAuthSession } from "@/lib/api";

export default function TravelerDashboard() {
  const [bookings, setBookings] = useState([]);
  const [itineraries, setItineraries] = useState([]);
  const [packages, setPackages] = useState([]);
  const [judul, setJudul] = useState("");
  const [tglMulai, setTglMulai] = useState("");
  const [tglSelesai, setTglSelesai] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const session = typeof window !== "undefined" ? getAuthSession() : null;
  const user = session ? session.user : null;

  async function loadData() {
    if (!user || user.role !== "traveler") return;
    setError("");
    try {
      const [bData, iData, pData] = await Promise.all([
        apiRequest("/bookings/my"),
        apiRequest("/itineraries"),
        apiRequest("/packages"),
      ]);
      setBookings(bData || []);
      setItineraries(iData || []);
      setPackages(pData || []);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  async function handleCreateItinerary(e) {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      await apiRequest("/itineraries", {
        method: "POST",
        body: JSON.stringify({
          judul,
          tanggal_mulai: tglMulai,
          tanggal_selesai: tglSelesai,
        }),
      });
      setJudul("");
      setTglMulai("");
      setTglSelesai("");
      setMessage("Itinerary baru berhasil dibuat.");
      loadData();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDeleteItem(itemId) {
    setError("");
    try {
      await apiRequest(`/itineraries/items/${itemId}`, { method: "DELETE" });
      setMessage("Item itinerary dihapus.");
      loadData();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleCancelBooking(bookingId) {
    setError("");
    try {
      await apiRequest(`/bookings/${bookingId}/cancel`, { method: "PATCH" });
      setMessage("Pesanan berhasil dibatalkan.");
      loadData();
    } catch (err) {
      setError(err.message);
    }
  }

  if (!user || user.role !== "traveler") {
    return (
      <div className="bg-white p-6 rounded-xl border border-slate-200 text-sm text-slate-700">
        Silakan <Link href="/login" className="text-teal-700 font-semibold underline">masuk sebagai Traveler</Link> untuk mengakses dashboard ini.
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Dashboard Traveler</h1>
        <p className="text-sm text-slate-500">Kelola itinerary perjalanan harian dan riwayat pemesanan paket wisata.</p>
      </div>

      {message && <div className="bg-emerald-50 text-emerald-800 p-3 rounded-lg text-sm">{message}</div>}
      {error && <div className="bg-red-50 text-red-700 p-3 rounded-lg text-sm">{error}</div>}

      <section className="bg-white p-6 rounded-xl border border-slate-200 space-y-5">
        <h2 className="text-lg font-bold text-slate-900">Itinerary Perjalanan Saya</h2>

        <form onSubmit={handleCreateItinerary} className="grid grid-cols-1 sm:grid-cols-4 gap-3">
          <input
            type="text"
            required
            placeholder="Judul itinerary (mis. Liburan Bali)"
            value={judul}
            onChange={(e) => setJudul(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
          />
          <input
            type="date"
            required
            value={tglMulai}
            onChange={(e) => setTglMulai(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
          />
          <input
            type="date"
            required
            value={tglSelesai}
            onChange={(e) => setTglSelesai(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-2 text-sm"
          />
          <button
            type="submit"
            className="bg-teal-600 hover:bg-teal-700 text-white font-semibold rounded-lg px-4 py-2 text-sm"
          >
            + Buat Itinerary
          </button>
        </form>

        <div className="space-y-4">
          {itineraries.length === 0 ? (
            <p className="text-sm text-slate-500">Belum ada itinerary yang dibuat.</p>
          ) : (
            itineraries.map((itin) => {
              const grouped = (itin.items || []).reduce((acc, item) => {
                acc[item.tanggal] = acc[item.tanggal] || [];
                acc[item.tanggal].push(item);
                return acc;
              }, {});
              const dates = Object.keys(grouped).sort();

              return (
                <div key={itin.id} className="border border-slate-200 rounded-xl p-4 space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h3 className="font-semibold text-slate-900">{itin.judul}</h3>
                    <span className="text-xs text-slate-500">
                      {itin.tanggal_mulai} s/d {itin.tanggal_selesai}
                    </span>
                  </div>

                  {dates.length === 0 ? (
                    <p className="text-xs text-slate-500">
                      Belum ada destinasi di itinerary ini. Buka{" "}
                      <Link href="/" className="text-teal-700 underline">
                        halaman detail paket
                      </Link>{" "}
                      untuk menambahkan.
                    </p>
                  ) : (
                    <div className="space-y-3 border-l-2 border-teal-500 pl-4">
                      {dates.map((d) => (
                        <div key={d} className="space-y-1.5">
                          <p className="text-xs font-bold text-teal-700">Tanggal: {d}</p>
                          {grouped[d].map((itItem) => (
                            <div
                              key={itItem.id}
                              className="bg-slate-50 p-3 rounded-lg flex items-center justify-between gap-2 text-sm"
                            >
                              <div>
                                <span className="font-medium text-slate-900">
                                  #{itItem.urutan} {itItem.package_judul}
                                </span>
                                {itItem.catatan && (
                                  <span className="text-xs text-slate-500 ml-2">— {itItem.catatan}</span>
                                )}
                              </div>
                              <button
                                onClick={() => handleDeleteItem(itItem.id)}
                                className="text-xs text-red-600 hover:underline"
                              >
                                Hapus
                              </button>
                            </div>
                          ))}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>
      </section>

      <section className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Riwayat Pemesanan Saya</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="border-b border-slate-200 text-xs text-slate-500 uppercase">
              <tr>
                <th className="py-2 pr-4">Paket</th>
                <th className="py-2 pr-4">Tanggal</th>
                <th className="py-2 pr-4">Peserta</th>
                <th className="py-2 pr-4">Total</th>
                <th className="py-2 pr-4">Status</th>
                <th className="py-2">Aksi</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {bookings.map((b) => (
                <tr key={b.id}>
                  <td className="py-3 pr-4 font-medium">
                    <Link href={`/packages/${b.package_id}`} className="text-teal-700 hover:underline">
                      {b.package_judul}
                    </Link>
                  </td>
                  <td className="py-3 pr-4">{b.tanggal_wisata}</td>
                  <td className="py-3 pr-4">{b.jumlah_peserta}</td>
                  <td className="py-3 pr-4">{formatRupiah(b.total_harga)}</td>
                  <td className="py-3 pr-4 font-semibold">{b.status}</td>
                  <td className="py-3">
                    {b.status === "Pending" || b.status === "Confirmed" ? (
                      <button
                        onClick={() => handleCancelBooking(b.id)}
                        className="text-xs px-2.5 py-1 rounded border border-red-300 text-red-700 hover:bg-red-50"
                      >
                        Batalkan
                      </button>
                    ) : (
                      <span className="text-xs text-slate-400">-</span>
                    )}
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
