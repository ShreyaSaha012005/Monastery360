import wikipediaapi
import json

def fetch_monasteries():
    # IMPORTANT: Always specify BOTH user_agent and language
    wiki_wiki = wikipediaapi.Wikipedia(
        language='en',
        user_agent='MonasteryTourGuide/1.0 (https://sih-project.example; contact: shreya@example.com)'
    )

    monasteries_list = [
        "Pemayangtse Monastery",
        "Rumtek Monastery",
        "Tashiding Monastery",
        "Enchey Monastery",
        "Phodong Monastery",
        "Ralang Monastery"
    ]

    monasteries = []
    for name in monasteries_list:
        page = wiki_wiki.page(name)
        if page.exists():
            monasteries.append({
                "name": name,
                "summary": page.summary,
                "source": page.fullurl
            })
        else:
            monasteries.append({
                "name": name,
                "summary": "No information found.",
                "source": ""
            })
    return monasteries

if __name__ == "__main__":
    data = fetch_monasteries()
    with open("monasteries.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print("✅ monasteries.json generated successfully!")
