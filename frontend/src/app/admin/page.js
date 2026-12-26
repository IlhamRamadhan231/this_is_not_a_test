"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { apiRequest, formatRupiah, getAuthSession } from "@/lib/api";

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const session = typeof window !== "undefined" ? getAuthSession() : null;
  const user = session ? session.user : null;

  async function loadAdminData() {
    if (!user || user.role !== "admin") return;
    setError("");
    try {
      const [sData, uData, bData] = await Promise.all([
        apiRequest("/admin/stats"),
        apiRequest("/admin/users"),
        apiRequest("/admin/bookings"),
      ]);
      setStats(sData);
      setUsers(uData || []);
      setBookings(bData || []);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadAdminData();
  }, []);

  async function handleVerifyVendor(userId, vendorStatus) {
    setError("");
    try {
      await apiRequest(`/admin/vendors/${userId}/verify`, {
        method: "PATCH",
        body: JSON.stringify({ vendor_status: vendorStatus }),
      });
      setMessage(`Status verifikasi vendor diubah menjadi ${vendorStatus}.`);
      loadAdminData();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleToggleUserStatus(targetUser) {
    setError("");
    const nextStatus = targetUser.status === "active" ? "inactive" : "active";
    try {
      await apiRequest(`/admin/users/${targetUser.id}/status`, {
        method: "PATCH",
        body: JSON.stringify({ status: nextStatus }),
      });
      setMessage(`Status akun ${targetUser.email} diubah menjadi ${nextStatus}.`);
      loadAdminData();
    } catch (err) {
      setError(err.message);
    }
  }

  if (!user || user.role !== "admin") {
    return (
      <div className="bg-white p-6 rounded-xl border border-slate-200 text-sm text-slate-700">
        Silakan <Link href="/login" className="text-teal-700 font-semibold underline">masuk sebagai Admin</Link> untuk mengakses dashboard ini.
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Dashboard Admin</h1>
        <p className="text-sm text-slate-500">Verifikasi vendor, kelola pengguna, dan pantau statistik transaksi.</p>
      </div>

      {message && <div className="bg-emerald-50 text-emerald-800 p-3 rounded-lg text-sm">{message}</div>}
      {error && <div className="bg-red-50 text-red-700 p-3 rounded-lg text-sm">{error}</div>}

      {stats && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white p-4 rounded-xl border border-slate-200">
            <p className="text-xs text-slate-500">Total Pengguna</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">{stats.total_users}</p>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200">
            <p className="text-xs text-slate-500">Vendor Menunggu Verifikasi</p>
            <p className="text-2xl font-bold text-amber-600 mt-1">{stats.pending_vendors}</p>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200">
            <p className="text-xs text-slate-500">Total Pesanan</p>
            <p className="text-2xl font-bold text-slate-900 mt-1">{stats.total_bookings}</p>
          </div>
          <div className="bg-white p-4 rounded-xl border border-slate-200">
            <p className="text-xs text-slate-500">Total Transaksi Valid</p>
            <p className="text-xl font-bold text-teal-700 mt-1">{formatRupiah(stats.total_revenue)}</p>
          </div>
        </div>
      )}

      <section className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Manajemen Pengguna &amp; Verifikasi Vendor</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="border-b border-slate-200 text-xs text-slate-500 uppercase">
              <tr>
                <th className="py-2 pr-4">Nama</th>
                <th className="py-2 pr-4">Email</th>
                <th className="py-2 pr-4">Role</th>
                <th className="py-2 pr-4">Status Akun</th>
                <th className="py-2 pr-4">Status Vendor</th>
                <th className="py-2">Aksi</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-3 pr-4 font-medium">{u.nama}</td>
                  <td className="py-3 pr-4">{u.email}</td>
                  <td className="py-3 pr-4">{u.role}</td>
                  <td className="py-3 pr-4">{u.status}</td>
                  <td className="py-3 pr-4">{u.role === "vendor" ? u.vendor_status : "-"}</td>
                  <td className="py-3 flex flex-wrap gap-1.5">
                    {u.role === "vendor" && (
                      <>
                        <button
                          onClick={() => handleVerifyVendor(u.id, "approved")}
                          className="text-xs px-2 py-1 rounded bg-emerald-600 text-white"
                        >
                          Approve
                        </button>
                        <button
                          onClick={() => handleVerifyVendor(u.id, "rejected")}
                          className="text-xs px-2 py-1 rounded bg-rose-600 text-white"
                        >
                          Reject
                        </button>
                      </>
                    )}
                    {u.role !== "admin" && (
                      <button
                        onClick={() => handleToggleUserStatus(u)}
                        className="text-xs px-2 py-1 rounded border border-slate-300 hover:bg-slate-50"
                      >
                        {u.status === "active" ? "Nonaktifkan" : "Aktifkan"}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="bg-white p-6 rounded-xl border border-slate-200 space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Monitoring Transaksi ({bookings.length})</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead className="border-b border-slate-200 text-xs text-slate-500 uppercase">
              <tr>
                <th className="py-2 pr-4">ID</th>
                <th className="py-2 pr-4">Traveler</th>
                <th className="py-2 pr-4">Paket</th>
                <th className="py-2 pr-4">Total</th>
                <th className="py-2">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {bookings.map((b) => (
                <tr key={b.id}>
                  <td className="py-3 pr-4">#{b.id}</td>
                  <td className="py-3 pr-4">{b.traveler_nama}</td>
                  <td className="py-3 pr-4">{b.package_judul}</td>
                  <td className="py-3 pr-4 font-medium">{formatRupiah(b.total_harga)}</td>
                  <td className="py-3 font-semibold">{b.status}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
