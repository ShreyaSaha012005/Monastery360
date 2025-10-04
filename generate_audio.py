import os
import json
from gtts import gTTS

AUDIO_DIR = "audio_cache"
os.makedirs(AUDIO_DIR, exist_ok=True)

def generate_audio():
    with open("monasteries_translated.json", "r", encoding="utf-8") as f:
        monasteries = json.load(f)

    for monastery in monasteries:
        translations = monastery.get("translations", {})

        # Iterate over a COPY to avoid modifying while looping
        for lang, text in list(translations.items()):
            if not text or "failed" in text.lower():
                continue

            # Pick correct gTTS language codes
            if lang == "Hindi":
                gtts_lang = "hi"
            elif lang == "Nepali":
                gtts_lang = "ne"
            elif lang == "Dzongkha":
                gtts_lang = "en"   # Dzongkha not directly supported in gTTS, fallback English
            else:
                gtts_lang = "en"

            filename = f"{monastery['name'].replace(' ', '_')}_{lang}.mp3"
            filepath = os.path.join(AUDIO_DIR, filename)

            if not os.path.exists(filepath):  # skip if already exists
                try:
                    tts = gTTS(text=text, lang=gtts_lang)
                    tts.save(filepath)
                    print(f"Generated audio: {filepath}")
                except Exception as e:
                    print(f"❌ Failed for {monastery['name']} in {lang}: {e}")
                    filepath = ""

            # Add audio file reference (safe to modify after loop since we iterated on a copy)
            monastery["translations"][lang + "_audio"] = filepath

    with open("monasteries_final.json", "w", encoding="utf-8") as f:
        json.dump(monasteries, f, indent=4, ensure_ascii=False)

    print("✅ monasteries_final.json with audio paths created!")

if __name__ == "__main__":
    generate_audio()
