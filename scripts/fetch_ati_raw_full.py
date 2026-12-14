# -*- coding: utf-8 -*-
import urllib.request
import json
import time

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Content-Type': 'application/json',
    'Accept': 'application/json, text/plain, */*',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}
SEARCH_URL = "https://loads.ati.su/webapi/public/v1.0/loads/search"

def fetch(from_id=None, to_id=None):
    flt = {"weight": {"min": 18, "max": 24}}
    if from_id: flt["from"] = {"id": str(from_id), "type": 0}
    if to_id: flt["to"] = {"id": str(to_id), "type": 0}
    payload = {"page": 1, "items_per_page": 50, "filter": flt}
    req = urllib.request.Request(SEARCH_URL, data=json.dumps(payload).encode('utf-8'), headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode('utf-8')).get("loads", [])

# Fetch Turkey->UZ, UZ->Turkey, Poland->UZ, China->UZ, UZ->All, All->UZ sequentially
all_loads = {}
for f_id, t_id in [(33, 14), (14, 33), (28, 14), (50, 14), (14, None), (None, 14)]:
    try:
        items = fetch(f_id, t_id)
        for it in items:
            all_loads[it['id']] = it
        print(f"Fetched ({f_id}, {t_id}): {len(items)}")
        time.sleep(0.4)
    except Exception as e:
        print(f"Error ({f_id}, {t_id}): {e}")

print(f"Total unique raw loads fetched: {len(all_loads)}")
with open("scripts/ati_raw_full.json", "w", encoding="utf-8") as f:
    json.dump(list(all_loads.values()), f, ensure_ascii=False, indent=2)

# Print carTypes & rate samples for our 12 selected items
selected_routes = [
    ("Стамбул", "Ташкент", "мармелад"),
    ("Бурса", "Ташкент", "Замороженная"),
    ("Бурса", "Ташкент", "Кетчуп"),
    ("Самарканд", "Измир", "Фрукты"),
    ("Измир", "Ташкент", "хашбраун"),
    ("Навои", "Искендерун", "Пряжа"),
    ("Алашанькоу", "Бухара", "ТНП"),
    ("Коргас", "Бухара", "Оборудование"),
    ("Тяньцзинь", "Узбекистан", "ТНП"),
    ("Кашгар", "Ташкент", "Продукты"),
    ("Алашанькоу", "Ташкент", "Продукты"),
    ("Тяньцзинь", "Ангрен", "полистирол"),
]

print("\n=== INSPECTING TRUCK & RATE FOR SELECTED 12 ===")
for lid, it in all_loads.items():
    fc = it.get("loading", {}).get("location", {}).get("city", "")
    tc = it.get("unloading", {}).get("location", {}).get("city", "")
    cg = it.get("load", {}).get("cargoType", "")
    for s_f, s_t, s_c in selected_routes:
        if s_f.lower() in fc.lower() and s_t.lower() in tc.lower() and s_c.lower() in cg.lower():
            print(f"{fc} -> {tc} | {cg} | truck={it.get('truck')} | rate={it.get('rate')}")
            break
