from flask import Flask, jsonify, send_from_directory, request, abort
import json, os, math, re

app = Flask(__name__)

# --- CORS (optional, but helpful for the Vite frontend) ---
try:
    from flask_cors import CORS
    CORS(app)
except Exception:
    pass

BASE_DIR = os.path.dirname(__file__)
DATA_DIR = os.path.join(BASE_DIR, "data")
AUDIO_DIR = os.path.join(BASE_DIR, "audio_cache")

# ---------- helpers ----------
def _load_json(filename):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        abort(404, f"{filename} not found")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def _augment(pois):
    """Ensure id/languages/radiusM exist; fill lat/lng from coords file if present."""
    coords = {}
    coord_path = os.path.join(DATA_DIR, "monasteries_coords.json")
    if os.path.exists(coord_path):
        for row in _load_json("monasteries_coords.json"):
            if {"name","lat","lng"} <= row.keys():
                coords[row["name"]] = {"lat": float(row["lat"]), "lng": float(row["lng"])}

    out = []
    for p in pois:
        q = dict(p)
        q.setdefault("id", _slug(q["name"]))
        q.setdefault("languages", ["en","hi","ne"])
        q.setdefault("radiusM", 150)
        q.setdefault("beaconId", None)
        if ("lat" not in q or "lng" not in q) and q["name"] in coords:
            q["lat"] = coords[q["name"]]["lat"]
            q["lng"] = coords[q["name"]]["lng"]
        out.append(q)
    return out

def haversine(lat1, lon1, lat2, lon2):
    R = 6371000.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat/2)**2
         + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2)
    return 2*R*math.atan2(math.sqrt(a), math.sqrt(1-a))

# ---------- sanity/debug ----------
@app.route("/")
def root():
    return "Flask up. Try /api/health or /api/monasteries"

@app.route("/__routes")
def list_routes():
    return jsonify(sorted([str(r) for r in app.url_map.iter_rules()]))

@app.route("/api/health")
def health():
    return jsonify({"ok": True})

# ---------- data routes ----------
@app.route("/api/monasteries")
def get_monasteries():
    return jsonify(_augment(_load_json("monasteries_final.json")))

@app.route("/api/monasteries/translated")
def get_monasteries_translated():
    return jsonify(_augment(_load_json("monasteries_translated.json")))

@app.route("/api/monasteries/raw")
def get_monasteries_raw():
    return jsonify(_augment(_load_json("monasteries.json")))

# serve cached mp3s
@app.route("/audio_cache/<path:filename>")
def audio_file(filename):
    path = os.path.join(AUDIO_DIR, filename)
    if not os.path.exists(path):
        abort(404, f"{filename} not found")
    return send_from_directory(AUDIO_DIR, filename)

# ---------- smart guide ----------
@app.route("/api/guide/nearby", methods=["POST"])
def nearby():
    body = request.get_json(silent=True) or {}
    if "lat" not in body or "lng" not in body:
        abort(400, "lat and lng required")
    lat = float(body["lat"]); lng = float(body["lng"])
    max_radius = float(body.get("maxRadiusM", 250))

    pois = _augment(_load_json("monasteries_final.json"))
    hits = []
    for p in pois:
        if "lat" in p and "lng" in p:
            d = haversine(lat, lng, float(p["lat"]), float(p["lng"]))
            if d <= min(float(p.get("radiusM", 150)), max_radius):
                r = dict(p); r["distanceM"] = int(d); hits.append(r)
    hits.sort(key=lambda x: x["distanceM"])
    return jsonify({"results": hits[:5]})

# flexible audio resolver so your current filenames work
@app.route("/api/guide/audio")
def audio_for_poi():
    poi_id = (request.args.get("poiId") or "").strip()
    lang = (request.args.get("lang") or "en").strip().lower()
    if not poi_id:
        abort(400, "poiId required")

    # strict: <id>_<lang>.mp3
    strict_name = f"{poi_id}_{lang}.mp3"
    for fname in os.listdir(AUDIO_DIR):
        if fname.lower() == strict_name.lower():
            return jsonify({"url": f"/audio_cache/{fname}"})

    # else try to match your current patterns like Rumtek_Monastery_Hindi.mp3
    pois = _augment(_load_json("monasteries_final.json"))
    poi = next((p for p in pois if p["id"] == poi_id), None)
    if not poi:
        abort(404, "POI not found")

    stems = {
        _slug(poi["name"]),
        _slug(poi["name"]).replace("-", "_"),
        poi["name"].replace(" ", "_"),
        re.sub(r"\s+", "", poi["name"]),
    }
    base_only = re.sub(r"(?i)\bmonastery\b", "", poi["name"]).strip()
    if base_only:
        stems |= {
            _slug(base_only),
            _slug(base_only).replace("-", "_"),
            base_only.replace(" ", "_"),
            re.sub(r"\s+", "", base_only),
        }

    lang_variants = {
        "en": ["en","eng","english"],
        "hi": ["hi","hin","hindi"],
        "ne": ["ne","nep","nepali","nepalese"]
    }.get(lang, [lang])

    files = os.listdir(AUDIO_DIR)
    for f in files:
        low = f.lower()
        if (any(s.lower() in low for s in stems)
            and any(v.lower() in low for v in lang_variants)
            and low.endswith(".mp3")):
            return jsonify({"url": f"/audio_cache/{f}"})

    abort(404, "Audio not available")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
