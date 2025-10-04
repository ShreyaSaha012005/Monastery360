import json
from deep_translator import GoogleTranslator

languages = {
    "hi": "Hindi",
    "ne": "Nepali",
    "dz": "Dzongkha"
}

def translate_monasteries():
    with open("monasteries.json", "r", encoding="utf-8") as f:
        monasteries = json.load(f)

    for monastery in monasteries:
        summary_en = monastery["summary"]
        monastery["translations"] = {}

        for code, lang in languages.items():
            try:
                translated = GoogleTranslator(source="en", target=code).translate(summary_en)
                monastery["translations"][lang] = translated
            except Exception as e:
                monastery["translations"][lang] = f"Translation failed: {e}"

    with open("monasteries_translated.json", "w", encoding="utf-8") as f:
        json.dump(monasteries, f, indent=4, ensure_ascii=False)

    print("✅ monasteries_translated.json generated successfully!")

if __name__ == "__main__":
    translate_monasteries()
