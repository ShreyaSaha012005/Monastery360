#!/usr/bin/env python3
"""
pipeline.py
Fetch -> Translate -> On-demand Audio -> Serve API -> Interactive Terminal
Usage:
  # Run everything and then serve
  python pipeline.py --all --serve

  # Serve only
  python pipeline.py --serve

  # Run full pipeline only
  python pipeline.py --all

  # Interactive terminal audio mode
  python pipeline.py --interactive
"""
import argparse
import os
import json
import traceback
import wikipediaapi
from deep_translator import GoogleTranslator
from gtts import gTTS
from flask import Flask, jsonify, send_from_directory, abort
from flask_cors import CORS

app = Flask(__name__)
CORS(app)


# Terminal playback
try:
    import playsound  # pip install playsound==1.2.2
except ImportError:
    playsound = None

# --- Config & dirs ---
DATA_DIR = "data"
AUDIO_DIR = "audio_cache"
FINAL_JSON = os.path.join(DATA_DIR, "monasteries_final.json")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(AUDIO_DIR, exist_ok=True)

# --- Monastery list ---
MONASTERIES_SEED = [
    "Pemayangtse Monastery",
    "Rumtek Monastery",
    "Tashiding Monastery",
    "Enchey Monastery",
    "Phodong Monastery",
    "Ralang Monastery",
    "Dubdi Monastery",
    "Sanga Choeling Monastery",
    "Tendong Monastery",
    # add more if needed
]

# --- Helpers ---
def safe_save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def safe_load(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def sanitize_filename(name):
    return name.replace(" ", "_").replace("/", "-")

# --- Step 1: fetch ---
def fetch_monasteries():
    print("📥 Fetching monastery pages from Wikipedia...")
    # WikipediaAPI requires 'language' and 'user_agent'
    wiki = wikipediaapi.Wikipedia(
        language="en",
        user_agent="MonasteryTourGuide/1.0 (https://sih-project.example; contact: shreya@example.com)"
    )

    monasteries = []

    for title in MONASTERIES_SEED:
        page = wiki.page(title)
        if page.exists():
            monasteries.append({
                "name": title,
                "summary": page.summary[:1200],  # limit for TTS
                "source": page.fullurl,
                "translations": {}
            })
            print("  ✓", title)
        else:
            print("  - Page not found:", title)

    safe_save(os.path.join(DATA_DIR, "monasteries.json"), monasteries)
    print("✅ Saved initial data to data/monasteries.json")
    return monasteries


# --- Step 2: translate ---
def translate_monasteries(monasteries):
    print("🌐 Translating summaries (Hindi, Nepali)...")
    language_map = {"hi": "Hindi", "ne": "Nepali"}  # Dzongkha skipped

    for m in monasteries:
        for code, lang in language_map.items():
            try:
                translated = GoogleTranslator(source="en", target=code).translate(m["summary"])
                m["translations"][lang] = translated
                print(f"  ✓ {m['name']} -> {lang}")
            except Exception as e:
                m["translations"][lang] = f"Translation failed: {e}"
                print(f"  ⚠ Translation failed for {m['name']} -> {lang}")

    safe_save(os.path.join(DATA_DIR, "monasteries_translated.json"), monasteries)
    print("✅ Saved translated data")
    return monasteries

# --- Step 3: generate audio on-demand ---
def generate_audio(monastery, lang_code):
    gtts_map = {"hi": "hi", "ne": "ne", "en": "en"}
    lang_label = {"hi": "Hindi", "ne": "Nepali", "en": "English"}[lang_code]
    text = monastery["translations"].get(lang_label, monastery["summary"])

    safe_name = sanitize_filename(monastery["name"])
    filename = f"{safe_name}_{lang_label}.mp3"
    filepath = os.path.join(AUDIO_DIR, filename)

    if not os.path.exists(filepath):
        try:
            tts = gTTS(text=text, lang=gtts_map[lang_code])
            tts.save(filepath)
            print(f"✅ Generated audio: {filename}")
        except Exception as e:
            print(f"❌ Audio generation failed: {e}")
            return None
    else:
        print(f"🎵 Using cached audio: {filename}")

    return filepath

# --- Serve API ---
def serve_api(monasteries, host="127.0.0.1", port=5000, debug=False):
    app = Flask(__name__)
    app.config["JSON_AS_ASCII"] = False

    @app.route("/", methods=["GET"])
    def root():
        return jsonify({"status": "ok", "monasteries_count": len(monasteries)})

    @app.route("/monasteries", methods=["GET"])
    def get_monasteries():
        return jsonify(monasteries)

    @app.route("/audio/<path:filename>", methods=["GET"])
    def get_audio(filename):
        fp = os.path.join(AUDIO_DIR, filename)
        if os.path.exists(fp):
            return send_from_directory(AUDIO_DIR, filename)
        abort(404, description=f"Audio file not found: {filename}")

    app.run(host=host, port=port, debug=debug, use_reloader=False)

# --- Interactive terminal ---
def interactive_mode(monasteries):
    if playsound is None:
        print("❌ Install playsound==1.2.2 for audio playback")
        return

    print("\nAvailable monasteries:")
    for m in monasteries:
        print("-", m["name"])

    while True:
        choice = input("\nEnter monastery name (or 'exit' to quit): ").strip()
        if choice.lower() == "exit":
            break

        monastery = next((m for m in monasteries if m["name"].lower() == choice.lower()), None)
        if not monastery:
            print("❌ Not found, try again.")
            continue

        print("Available languages: en (English), hi (Hindi), ne (Nepali)")
        lang_code = input("Enter language code: ").strip().lower()
        if lang_code not in ["en", "hi", "ne"]:
            print("❌ Invalid language code")
            continue

        # Generate audio on-demand
        filepath = generate_audio(monastery, lang_code)
        if not filepath:
            continue

        # Play audio
        print(f"🔊 Playing {monastery['name']} ({lang_code})...")
        try:
            playsound.playsound(filepath)
        except Exception as e:
            print(f"❌ Playback failed: {e}")

# --- Orchestrator ---
def run_pipeline(force=False):
    if not force and os.path.exists(FINAL_JSON):
        return safe_load(FINAL_JSON)

    monasteries = fetch_monasteries()
    if not monasteries:
        return []
    monasteries = translate_monasteries(monasteries)
    safe_save(FINAL_JSON, monasteries)
    return monasteries

# --- CLI ---
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="Run full pipeline")
    parser.add_argument("--serve", action="store_true", help="Start API server")
    parser.add_argument("--interactive", action="store_true", help="Interactive terminal audio mode")
    parser.add_argument("--force", action="store_true", help="Force rerun pipeline")
    parser.add_argument("--host", default="127.0.0.1", help="Flask host")
    parser.add_argument("--port", type=int, default=5000, help="Flask port")
    parser.add_argument("--debug", action="store_true", help="Flask debug mode")
    args = parser.parse_args()

    if args.all or args.force:
        run_pipeline(force=args.force)

    if args.serve:
        if not os.path.exists(FINAL_JSON):
            run_pipeline(force=True)
        data = safe_load(FINAL_JSON)
        serve_api(data, host=args.host, port=args.port, debug=args.debug)

    if args.interactive:
        if not os.path.exists(FINAL_JSON):
            run_pipeline(force=True)
        data = safe_load(FINAL_JSON)
        interactive_mode(data)

    if not any([args.all, args.serve, args.interactive]):
        print("Use --all to run pipeline, --serve to start API, or --interactive for terminal audio.")
