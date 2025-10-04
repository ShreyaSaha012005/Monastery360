import { useEffect, useMemo, useState } from "react";
import { fetchMonasteries } from "../lib/player";

export default function Explore() {
  const [monasteries, setMonasteries] = useState([]);
  const [search, setSearch] = useState("");

  useEffect(() => {
    fetchMonasteries().then(setMonasteries).catch(console.error);
  }, []);

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return q ? monasteries.filter(m => (m.name || "").toLowerCase().includes(q)) : monasteries;
  }, [monasteries, search]);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl shadow-sm ring-1 ring-black/5 p-3">
        <input
          type="text" placeholder="Search monasteries…"
          className="w-full bg-transparent outline-none px-3 py-2 text-sm"
          value={search} onChange={e=>setSearch(e.target.value)}
        />
      </div>

      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {filtered.map((m) => (
          <article key={m.id} className="bg-white rounded-2xl shadow-sm ring-1 ring-black/5 overflow-hidden hover:shadow-md transition">
            <div className="h-40 w-full bg-gradient-to-br from-indigo-50 to-pink-50" />
            <div className="p-4 space-y-2">
              <h3 className="text-lg font-semibold">{m.name}</h3>
              <p className="text-sm text-gray-600 line-clamp-4">{m.summary}</p>
              {m.source && (
                <a href={m.source} target="_blank" rel="noopener noreferrer" className="inline-flex text-indigo-600 text-sm hover:underline">
                  Read more →
                </a>
              )}
            </div>
          </article>
        ))}
        {!filtered.length && (
          <div className="col-span-full text-center text-sm text-gray-500">No results.</div>
        )}
      </div>
    </div>
  );
}
