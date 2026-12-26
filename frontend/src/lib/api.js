const API_URL = (
  process.env.NEXT_PUBLIC_API_URL ||
  "https://backend-git-main-ilhamramadhan231.vercel.app"
).replace(/\/+$/, "");

export function getAuthSession() {
  if (typeof window === "undefined") return null;
  try {
    const raw = localStorage.getItem("travora_session");
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function setAuthSession(session) {
  if (typeof window === "undefined") return;
  localStorage.setItem("travora_session", JSON.stringify(session));
}

export function clearAuthSession() {
  if (typeof window === "undefined") return;
  localStorage.removeItem("travora_session");
}

export async function apiRequest(path, options = {}) {
  const session = getAuthSession();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  if (session && session.access_token && !headers.Authorization) {
    headers.Authorization = `Bearer ${session.access_token}`;
  }

  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  });

  const text = await res.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!res.ok) {
    const message =
      (data && (data.detail || data.message)) || `Permintaan gagal (status ${res.status})`;
    throw new Error(message);
  }

  return data;
}

export function formatRupiah(amount) {
  const num = Number(amount || 0);
  return new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    maximumFractionDigits: 0,
  }).format(num);
}
