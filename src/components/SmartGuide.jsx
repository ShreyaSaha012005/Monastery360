import { useEffect, useRef, useState } from "react";
import { fetchNearby, getAudioUrl } from "../lib/player";

const LANG_PREF_KEY = "smartguide.lang";
const HEARD_KEY = "smartguide.heard";

export default function SmartGuide() {
  const [status, setStatus] = useState("Waiting for location…");
  const [queue, setQueue] = useState([]);
  const [current, setCurrent] = useState(null);
  const [lang, setLang] = useState(localStorage.getItem(LANG_PREF_KEY) || "en");
  const audioRef = useRef(null);

  useEffect(() => localStorage.setItem(LANG_PREF_KEY, lang), [lang]);

  useEffect(() => {
    if (!("geolocation" in navigator)) {
      setStatus("Geolocation not supported");
      return;
    }
    const onPos = async (pos) => {
      const { latitude, longitude } = pos.coords;
      setStatus(`📍 ${latitude.toFixed(5)}, ${longitude.toFixed(5)}`);
      const { results } = await fetchNearby(latitude, longitude);
      setQueue(results || []);
    };
    const onErr = (e) => setStatus("Location error: " + e.message);

    const id = navigator.geolocation.watchPosition(onPos, onErr, {
      enableHighAccuracy: true, maximumAge: 3000, timeout: 10000
    });
    return () => navigator.geolocation.clearWatch(id);
  }, []);

  useEffect(() => {
    if (!queue.length) return;
    const heard = new Set(JSON.parse(localStorage.getItem(HEARD_KEY) || "[]"));
    const next = queue.find(p => !heard.has(`${p.id}:${lang}`));
    if (!next) return;
    (async () => {
      const url = await getAudioUrl(next.id, lang);
      if (!url) return;
      setCurrent({ ...next, audioUrl: url });
      if (!audioRef.current) audioRef.current = new Audio();
      audioRef.current.src = url;
      try { await audioRef.current.play(); } catch {}
      audioRef.current.onended = () => {
        heard.add(`${next.id}:${lang}`);
        localStorage.setItem(HEARD_KEY, JSON.stringify([...heard]));
      };
    })();
  }, [queue, lang]);

  return (
    <div className="max-w-xl mx-auto p-4 space-y-4">
      <div className="text-sm opacity-75">{status}</div>

      <div className="flex items-center gap-2">
        <span className="text-sm">Language:</span>
        <select
          className="border rounded px-2 py-1"
          value={lang}
          onChange={(e)=>setLang(e.target.value)}
        >
          <option value="en">English</option>
          <option value="hi">Hindi</option>
          <option value="ne">Nepali</option>
        </select>
      </div>

      {current ? (
        <div className="border rounded-xl p-3">
          <div className="font-semibold">{current.name}</div>
          {typeof current.distanceM === "number" && (
            <div className="text-xs opacity-70">{current.distanceM} m away</div>
          )}
          <audio controls className="w-full mt-2" src={current.audioUrl} />
        </div>
      ) : (
        <div className="text-sm opacity-75">Move closer to a monastery to auto-play its guide.</div>
      )}

      <div>
        <div className="font-semibold mb-1">Nearby</div>
        <ul className="text-sm space-y-1">
          {queue.map(p => (
            <li key={p.id} className="flex justify-between">
              <span>{p.name}</span>
              {"distanceM" in p ? <span className="opacity-70">{p.distanceM} m</span> : <span/>}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
