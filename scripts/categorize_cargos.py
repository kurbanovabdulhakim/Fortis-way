import json
import re

with open("scripts/firm_logisticgroup_all.json", "r", encoding="utf-8") as f:
    posts = json.load(f)

# Sort by post_id descending
posts.sort(key=lambda x: int(x["post_id"].split("/")[-1]), reverse=True)

print(f"Total posts to analyze: {len(posts)}")

results = {
    "export": [],
    "import": [],
    "domestic": [],
    "transit_other": []
}

for p in posts:
    text = p["text"]
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if not lines or len(text) < 15:
        continue
    
    # Analyze text
    lower = text.lower()
    
    # Check if export or import
    # Typical export: starts with Uzbek city/region to foreign
    # Typical import: starts with Russian/Chinese/Kazakh/European city to Uzbek city
    
    # Let's print out the text with its classification
    results["export"].append({
        "id": p["post_id"],
        "date": p["time"],
        "views": p["views"],
        "text": text,
        "link": p["link"]
    })

print("Analysis ready.")
