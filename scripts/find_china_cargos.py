# -*- coding: utf-8 -*-
import json
import sqlite3
from pathlib import Path

conn = sqlite3.connect("db/fortisway.db")
cur = conn.cursor()
cur.execute(
    "SELECT id, route_name, cargo_type, vehicle_type, rate, currency, conditions "
    "FROM tariffs_routes WHERE route_name LIKE '%Китай%' OR route_name LIKE '%Хоргос%' "
    "OR route_name LIKE '%Шанхай%' OR conditions LIKE '%Китай%'"
)
print("=== tariffs_routes China ===")
for r in cur.fetchall():
    print(r)

cur.execute(
    "SELECT id, created_at, title, raw_text FROM library_items "
    "WHERE raw_text LIKE '%Китай%' OR raw_text LIKE '%Хоргос%' OR raw_text LIKE '%Шанхай%' "
    "OR country = 'Китай' ORDER BY id DESC LIMIT 10"
)
print("\n=== library_items China ===")
for r in cur.fetchall():
    print(r[0], r[1], r[2], "->", (r[3] or "")[:150].replace("\n", " "))
conn.close()

for jf in ["scripts/ati_strict_uz.json", "scripts/ati_short_list.json"]:
    p = Path(jf)
    if p.exists():
        data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
        print(f"\n=== {jf}: {len(data) if isinstance(data, list) else list(data.keys())} ===")
        items = data if isinstance(data, list) else data.get("items", data.get("cargos", []))
        for it in items[:10]:
            s = json.dumps(it, ensure_ascii=False)
            if any(k in s.lower() for k in ["китай", "china", "хоргос", "шанхай", "урумчи", "гуанчжоу"]):
                print(" ", s[:160])
