"use client";

import { useState } from "react";
import Link from "next/link";
import { apiRequest } from "@/lib/api";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [message, setMessage] = useState("");
  const [token, setToken] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      const res = await apiRequest("/auth/forgot-password", {
        method: "POST",
        body: JSON.stringify({ email }),
      });
      setMessage(res.message);
      setToken(res.reset_token || "");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="max-w-md mx-auto bg-white p-6 sm:p-8 rounded-2xl border border-slate-200 shadow-sm space-y-5">
      <h1 className="text-xl font-bold text-slate-900">Lupa Password</h1>
      <p className="text-sm text-slate-500">Masukkan email terdaftar untuk mendapatkan token reset password.</p>

      {error && <div className="bg-red-50 text-red-700 p-3 rounded-lg text-sm">{error}</div>}
      {message && (
        <div className="bg-emerald-50 text-emerald-800 p-3 rounded-lg text-sm space-y-2">
          <p>{message}</p>
          {token && (
            <p className="font-mono text-xs bg-white p-2 rounded border break-all">
              Token: {token}
            </p>
          )}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          type="email"
          required
          placeholder="email@contoh.com"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm"
        />
        <button
          type="submit"
          className="w-full bg-teal-600 hover:bg-teal-700 text-white font-semibold py-2.5 rounded-lg text-sm"
        >
          Kirim Permintaan Reset
        </button>
      </form>

      <div className="flex justify-between text-xs pt-2 border-t border-slate-100">
        <Link href="/reset-password" className="text-teal-700 font-semibold hover:underline">
          Lanjut ke Halaman Reset Password →
        </Link>
        <Link href="/login" className="text-slate-600 hover:underline">
          Kembali ke Login
        </Link>
      </div>
    </div>
  );
}
