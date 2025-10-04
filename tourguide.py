#!/usr/bin/env python3
import argparse, json, os, sys
from gtts import gTTS
from playsound import playsound
from rapidfuzz import process

DATA_FILE = "content/monasteries.json"
AUDIO_CACHE = "audio_cache"

def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def list_monasteries(data, lang="en"):
    for mid, m in data.items():
        name = m.get("names", {}).get(lang) or m.get("names", {}).get("en") or mid
        print(f"{mid}\t- {name}")

def show_monastery(data, mid, lang="en", tts=False):
    m = data.get(mid)
    if not m:
        print("Monastery not found:", mid)
        return
    name = m.get("names", {}).get(lang) or m.get("names", {}).get("en")
    desc = m.get("descriptions", {}).get(lang) or m.get("descriptions", {}).get("en") or ""
    print(f"\n{name}\n{'='*len(name)}\n{desc}\n")
    if "tags" in m:
        print(f"Tags: {', '.join(m.get('tags', []))}")
    print(f"Source: {m.get('source','-')}\n")
    if tts:
        speak_text(desc, lang, f"{mid}_{lang}")

def ensure_dir(d):
    os.makedirs(d, exist_ok=True)

def speak_text(text, lang, key="tmp"):
    ensure_dir(AUDIO_CACHE)
    mp3_path = os.path.join(AUDIO_CACHE, f"{key}.mp3")
    if not os.path.exists(mp3_path):
        tts = gTTS(text=text, lang=lang if lang != "ne" else "ne")
        tts.save(mp3_path)
    playsound(mp3_path)  # works on all OS

def search_monastery(data, query):
    choices = {mid: m["names"]["en"] for mid, m in data.items()}
    match, score, mid = process.extractOne(query, choices.values())
    print(f"Best match: {match} (score {score})")
    for k, v in choices.items():
        if v == match:
            return k
    return None

def main():
    p = argparse.ArgumentParser(description="Sikkim Monastery CLI tourguide")
    p.add_argument("--list", action="store_true")
    p.add_argument("--show", metavar="ID", help="show monastery by id")
    p.add_argument("--search", metavar="QUERY", help="search monastery by name")
    p.add_argument("--lang", default="en", help="language code (en, ne, ...)")
    p.add_argument("--tts", action="store_true", help="speak the description")
    args = p.parse_args()

    data = load_data()
    if args.list:
        list_monasteries(data, args.lang)
    elif args.show:
        show_monastery(data, args.show, args.lang, args.tts)
    elif args.search:
        mid = search_monastery(data, args.search)
        if mid:
            show_monastery(data, mid, args.lang, args.tts)
    else:
        p.print_help()

if __name__ == "__main__":
    main()
