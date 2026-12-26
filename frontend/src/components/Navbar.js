"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { getAuthSession, clearAuthSession } from "@/lib/api";

export default function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const [user, setUser] = useState(null);

  useEffect(() => {
    const session = getAuthSession();
    setUser(session ? session.user : null);
  }, [pathname]);

  function handleLogout() {
    clearAuthSession();
    setUser(null);
    router.push("/login");
  }

  function getDashboardPath(role) {
    if (role === "vendor") return "/vendor";
    if (role === "admin") return "/admin";
    return "/traveler";
  }

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-30">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-4">
        <div className="flex items-center gap-6">
          <Link href="/" className="text-xl font-bold tracking-tight text-teal-700">
            TRAVORA
          </Link>
          <nav className="hidden md:flex items-center gap-5 text-sm font-medium text-slate-600">
            <Link
              href="/"
              className={pathname === "/" ? "text-teal-700 font-semibold" : "hover:text-slate-900"}
            >
              Jelajah Paket
            </Link>
            {user && user.role === "traveler" && (
              <Link
                href="/traveler"
                className={
                  pathname.startsWith("/traveler") ? "text-teal-700 font-semibold" : "hover:text-slate-900"
                }
              >
                Dashboard Traveler
              </Link>
            )}
            {user && user.role === "vendor" && (
              <Link
                href="/vendor"
                className={
                  pathname.startsWith("/vendor") ? "text-teal-700 font-semibold" : "hover:text-slate-900"
                }
              >
                Dashboard Vendor
              </Link>
            )}
            {user && user.role === "admin" && (
              <Link
                href="/admin"
                className={
                  pathname.startsWith("/admin") ? "text-teal-700 font-semibold" : "hover:text-slate-900"
                }
              >
                Dashboard Admin
              </Link>
            )}
          </nav>
        </div>

        <div className="flex items-center gap-3">
          {user ? (
            <>
              <Link
                href={getDashboardPath(user.role)}
                className="text-xs sm:text-sm px-3 py-1.5 rounded-lg bg-slate-100 text-slate-800 hover:bg-slate-200 font-medium"
              >
                {user.nama} ({user.role})
              </Link>
              <button
                onClick={handleLogout}
                className="text-xs sm:text-sm px-3 py-1.5 rounded-lg border border-slate-300 text-slate-700 hover:bg-slate-50 font-medium"
              >
                Keluar
              </button>
            </>
          ) : (
            <>
              <Link
                href="/login"
                className="text-sm px-3.5 py-1.5 rounded-lg text-slate-700 hover:bg-slate-100 font-medium"
              >
                Masuk
              </Link>
              <Link
                href="/register"
                className="text-sm px-3.5 py-1.5 rounded-lg bg-teal-600 text-white hover:bg-teal-700 font-medium"
              >
                Daftar
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
