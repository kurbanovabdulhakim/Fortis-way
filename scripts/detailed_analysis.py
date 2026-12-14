# -*- coding: utf-8 -*-
import json
import re

with open("scripts/firm_logisticgroup_all.json", "r", encoding="utf-8") as f:
    posts = json.load(f)

# Sort by post_id descending
posts.sort(key=lambda x: int(x["post_id"].split("/")[-1]), reverse=True)

uz_regions_map = {
    "Ташкент и Ташкентская обл.": ["ташкент", "тошкент", "чирчик", "ангрен", "охангарон", "ахангаран", "янгиюль", "алмалык", "бекабад"],
    "Ферганская область": ["ферган", "фаргон", "коканд", "кукон", "маргилан", "кува", "яйпан"],
    "Андижанская область": ["андижан", "андижон", "асака", "шахрихан"],
    "Наманганская область": ["наманган", "чуст", "учкурган"],
    "Самаркандская область": ["самарканд", "ургут", "каттакурган"],
    "Бухарская область": ["бухар", "бухоро", "гиждуван"],
    "Сырдарьинская область": ["сырдар", "сирдар", "гулистан", "янгиер"],
    "Сурхандарьинская область": ["сурхандар", "термез", "термиз", "денау"],
    "Кашкадарьинская область": ["кашкадар", "карши", "шахрисабз"],
    "Навоийская область": ["навои", "зарафшан"],
    "Хорезмская область": ["хорезм", "ургенч", "хива"],
    "Джизакская область": ["джизак", "жиззах"],
    "Каракалпакстан": ["каракалпак", "нукус"]
}

parsed_entries = []

for p in posts:
    text = p["text"]
    if len(text) < 15 or "pinned Deleted message" in text:
        continue
        
    lower = text.lower()
    
    # Detect regions
    matched_regions = []
    for r_name, kws in uz_regions_map.items():
        if any(kw in lower for kw in kws):
            matched_regions.append(r_name)
            
    # Extract phones
    phones = re.findall(r'\+?998\d{9}', re.sub(r'[\s\-()]', '', text))
    if not phones:
        phones = re.findall(r'(?:\+?998[\s\-]?)?(?:\(?\d{2}\)?[\s\-]?)?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}', text)

    parsed_entries.append({
        "post_id": p["post_id"],
        "date": p["time"][:16] if p["time"] else "",
        "views": p["views"],
        "link": p["link"],
        "regions": matched_regions,
        "raw_text": text,
        "phones": list(set(phones))[:2]
    })

print(f"Total valid cargo posts: {len(parsed_entries)}")
for idx, entry in enumerate(parsed_entries, 1):
    print(f"\n[{idx}] {entry['post_id']} ({entry['date']}) | Регионы: {', '.join(entry['regions']) or 'Общий'}")
    print(f"Ссылка: {entry['link']}")
    print(entry['raw_text'])
    print("=" * 60)
