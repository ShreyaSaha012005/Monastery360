const base = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

export async function fetchMonasteries() {
  const r = await fetch(`${base}/api/monasteries`);
  if (!r.ok) throw new Error("monasteries fetch failed");
  return r.json();
}

export async function fetchNearby(lat, lng, maxRadiusM = 2500) {
  const r = await fetch(`${base}/api/guide/nearby`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ lat, lng, maxRadiusM })
  });
  if (!r.ok) return { results: [] };
  return r.json();
}

export async function getAudioUrl(poiId, lang = "en") {
  const u = new URL(`${base}/api/guide/audio`);
  u.searchParams.set("poiId", poiId);
  u.searchParams.set("lang", lang);
  const r = await fetch(u);
  if (!r.ok) return null;
  const { url } = await r.json();
  return `${base}${url}`;
}
