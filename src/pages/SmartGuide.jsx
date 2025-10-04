import { useEffect, useMemo, useRef, useState } from "react";
import { fetchNearby, getAudioUrl, fetchMonasteries } from "../lib/player";

const LANG_KEY = "smartguide.lang";
const HEARD_KEY = "smartguide.heard";
const MODE_KEY = "smartguide.mode"; // "auto" | "manual"

export default function SmartGuide() {
  const [mode, setMode] = useState(localStorage.getItem(MODE_KEY) || "auto");
  const [status, setStatus] = useState("Waiting for location…");
  const [lang, setLang] = useState(localStorage.getItem(LANG_KEY) || "en");

  // Auto (GPS) state
  const [nearby, setNearby] = useState([]);
  const [current, setCurrent] = useState(null);
  const audioRef = useRef(null);

  // Manual state
  const [all, setAll] = useState([]);
  const [search, setSearch] = useState("");
  const [selectedId, setSelectedId] = useState("");

  useEffect(() => localStorage.setItem(LANG_KEY, lang), [lang]);
  useEffect(() => localStorage.setItem(MODE_KEY, mode), [mode]);

  // Fetch all for manual mode (once)
  useEffect(() => {
    fetchMonasteries().then(setAll).catch(console.error);
  }, []);

  // --- AUTO (GPS) MODE: watch position & fetch nearby ---
  useEffect(() => {
    if (mode !== "auto") return;
    if (!("geolocation" in navigator)) {
      setStatus("Geolocation not supported");
      return;
    }
    const ok = async (pos) => {
      const { latitude, longitude } = pos.coords;
      setStatus(`📍 ${latitude.toFixed(5)}, ${longitude.toFixed(5)}`);
      // larger radius while testing from far away
      const { results } = await fetchNearby(latitude, longitude, 5000);
      setNearby(results || []);
    };
    const err = (e) => setStatus("Location error: " + e.message);
    const id = navigator.geolocation.watchPosition(ok, err, {
      enableHighAccuracy: true, maximumAge: 3000, timeout: 10000
    });
    return () => navigator.geolocation.clearWatch(id);
  }, [mode]);

  // when nearby changes, auto-play the next unheard POI
  useEffect(() => {
    if (mode !== "auto") return;
    if (!nearby.length) return;
    const heard = new Set(JSON.parse(localStorage.getItem(HEARD_KEY) || "[]"));
    const next = nearby.find(p => !heard.has(`${p.id}:${lang}`));
    if (!next) return;

    (async () => {
      const url = await getAudioUrl(next.id, lang);
      if (!url) { setCurrent(null); return; }
      setCurrent({ ...next, audioUrl: url });
      if (!audioRef.current) audioRef.current = new Audio();
      audioRef.current.src = url;
      try { await audioRef.current.play(); } catch {}
      audioRef.current.onended = () => {
        heard.add(`${next.id}:${lang}`);
        localStorage.setItem(HEARD_KEY, JSON.stringify([...heard]));
      };
    })();
  }, [nearby, lang, mode]);

  // --- MANUAL MODE helpers ---
  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return all;
    return all.filter(m => (m.name || "").toLowerCase().includes(q));
  }, [all, search]);

  async function playManual(poiId, langCode = lang) {
    const url = await getAudioUrl(poiId, langCode);
    if (!url) return;
    if (!audioRef.current) audioRef.current = new Audio();
    audioRef.current.src = url;
    try { await audioRef.current.play(); } catch {}
    setCurrent({
      ...(all.find(a => a.id === poiId) || nearby.find(n => n.id === poiId) || { name: poiId }),
      audioUrl: url,
    });
  }

  return (
    <div className="grid gap-4 lg:grid-cols-3">
      <section className="lg:col-span-2 space-y-3">
        {/* Header / Controls */}
        <div className="bg-white rounded-2xl shadow-sm ring-1 ring-black/5 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-500">Mode</span>
            <div className="flex gap-1 bg-gray-100 rounded-lg p-1">
              <button
                className={`px-3 py-1 rounded-md text-sm ${mode==="auto" ? "bg-white shadow-sm" : "text-gray-700"}`}
                onClick={() => setMode("auto")}
                title="Uses GPS and distance"
              >Auto (GPS)</button>
              <button
                className={`px-3 py-1 rounded-md text-sm ${mode==="manual" ? "bg-white shadow-sm" : "text-gray-700"}`}
                onClick={() => setMode("manual")}
                title="Pick any monastery, anywhere"
              >Manual (Anywhere)</button>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-500">Language</span>
            <select
              className="border rounded-lg px-2 py-1 text-sm"
              value={lang}
              onChange={(e)=>setLang(e.target.value)}
            >
              <option value="en">English</option>
              <option value="hi">Hindi</option>
              <option value="ne">Nepali</option>
            </select>
          </div>
        </div>

        {/* Status + Player */}
        {mode === "auto" && (
          <div className="bg-white rounded-2xl shadow-sm ring-1 ring-black/5 p-4">
            <div className="text-sm text-gray-600 mb-2">{status}</div>
            {current?.audioUrl ? (
              <>
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold">{current.name}</h3>
                  {"distanceM" in current && <span className="text-xs text-gray-500">{current.distanceM} m</span>}
                </div>
                <audio controls className="w-full mt-3" src={current.audioUrl} />
              </>
            ) : (
              <div className="text-sm text-gray-500">
                Move within radius to auto-play (or increase test radius). Use <b>Manual</b> mode to play from anywhere.
              </div>
            )}
          </div>
        )}

        {mode === "manual" && (
          <div className="bg-white rounded-2xl shadow-sm ring-1 ring-black/5 p-4 space-y-3">
            <div className="flex flex-col sm:flex-row gap-2">
              <input
                className="flex-1 border rounded-lg px-3 py-2 text-sm"
                placeholder="Search monasteries…"
                value={search}
                onChange={(e)=>setSearch(e.target.value)}
              />
              <select
                className="border rounded-lg px-3 py-2 text-sm"
                value={selectedId}
                onChange={(e)=>setSelectedId(e.target.value)}
              >
                <option value="">Select a monastery…</option>
                {filtered.map(m => (
                  <option key={m.id} value={m.id}>{m.name}</option>
                ))}
              </select>
              <button
                className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm disabled:opacity-50"
                disabled={!selectedId}
                onClick={()=>playManual(selectedId, lang)}
              >
                Play
              </button>
            </div>

            {current?.audioUrl && (
              <div className="border rounded-xl p-3">
                <div className="font-semibold">{current.name}</div>
                <audio controls className="w-full mt-2" src={current.audioUrl} />
              </div>
            )}
          </div>
        )}
      </section>

      {/* Sidebar list */}
      <aside className="space-y-2">
        <div className="text-sm font-medium text-gray-700">
          {mode === "auto" ? "Nearby" : "All Monasteries"}
        </div>
        <div className="bg-white rounded-2xl shadow-sm ring-1 ring-black/5 divide-y max-h-[70vh] overflow-auto">
          {(mode === "auto" ? (nearby || []) : (filtered || [])).map(p => (
            <div key={p.id} className="px-4 py-3 flex items-center justify-between">
              <div className="text-sm">{p.name}</div>
              <div className="flex items-center gap-2">
                {"distanceM" in p && mode==="auto" && (
                  <span className="text-xs text-gray-500">{p.distanceM} m</span>
                )}
                <button
                  className="text-xs text-indigo-600 hover:underline"
                  onClick={()=>playManual(p.id, lang)}
                >
                  Play
                </button>
              </div>
            </div>
          ))}
          {((mode==="auto" ? nearby : filtered)?.length ?? 0) === 0 && (
            <div className="px-4 py-6 text-sm text-gray-500">No items.</div>
          )}
        </div>
      </aside>
    </div>
  );
}
