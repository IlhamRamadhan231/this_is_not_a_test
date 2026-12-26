import "./globals.css";
import Navbar from "@/components/Navbar";

export const metadata = {
  title: "TRAVORA - Platform Perencanaan & Pemesanan Perjalanan Wisata",
  description: "Cari destinasi, susun itinerary harian, dan pesan paket wisata terpercaya."
};

export default function RootLayout({ children }) {
  return (
    <html lang="id">
      <body className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
        <Navbar />
        <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {children}
        </main>
        <footer className="bg-white border-t border-slate-200 py-6 text-center text-xs text-slate-500">
          TRAVORA &copy; 2026 — Platform Perencanaan dan Pemesanan Perjalanan Wisata
        </footer>
      </body>
    </html>
  );
}
