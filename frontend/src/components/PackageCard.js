import Link from "next/link";
import { formatRupiah } from "@/lib/api";

export default function PackageCard({ pkg }) {
  const imageSrc =
    pkg.foto_url ||
    "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=900&q=80";

  return (
    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm hover:shadow-md transition flex flex-col">
      <img src={imageSrc} alt={pkg.judul} className="h-44 w-full object-cover bg-slate-100" />
      <div className="p-4 flex-1 flex flex-col justify-between gap-3">
        <div>
          <div className="flex items-center justify-between gap-2 text-xs text-slate-500 mb-1">
            <span className="px-2 py-0.5 rounded-full bg-teal-50 text-teal-700 font-medium">
              {pkg.kategori}
            </span>
            <span>
              ★ {pkg.average_rating > 0 ? pkg.average_rating : "Baru"} ({pkg.review_count})
            </span>
          </div>
          <h3 className="font-semibold text-slate-900 text-base line-clamp-1">{pkg.judul}</h3>
          <p className="text-xs text-slate-500 mt-0.5">Lokasi: {pkg.lokasi}</p>
          <p className="text-sm text-slate-600 mt-2 line-clamp-2">{pkg.deskripsi}</p>
        </div>

        <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-2">
          <div>
            <p className="text-xs text-slate-400">Mulai dari</p>
            <p className="font-bold text-teal-700 text-sm">{formatRupiah(pkg.harga)}</p>
          </div>
          <Link
            href={`/packages/${pkg.id}`}
            className="px-3.5 py-2 rounded-lg bg-teal-600 text-white text-xs font-semibold hover:bg-teal-700"
          >
            Lihat Detail
          </Link>
        </div>
      </div>
    </div>
  );
}
