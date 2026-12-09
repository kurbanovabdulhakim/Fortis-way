# -*- coding: utf-8 -*-
"""
Finds ONLY NEW loads for today (2026-12-09) across:
- Turkey <-> Uzbekistan (33 <-> 14)
- China <-> Uzbekistan (50 <-> 14)
- Poland <-> Uzbekistan (28 <-> 14)
- Iran <-> Uzbekistan (58 <-> 14)
- Telegram @firm_logisticgroup
Applies strict filters (18-24t, <=10 days, UZ direct only, no ADR/wood/citrus),
compares against previously known ati_ids, updates DB & dashboard, and prints ONLY NEW loads.
"""

import html
import json
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.library_storage import LibraryStorage
from scripts.sync_ati_to_db_and_dashboard import (
    DB_PATH,
    HEADERS,
    OUT_JS_PATH,
    OUT_JSON_PATH,
    RAW_FALLBACK_PATH,
    SEARCH_URL,
    save_to_db,
    transform_load,
)


def fetch_ati_pair(from_id: int, to_id: int, max_pages: int = 2) -> list[dict]:
    results = []
    for page in range(1, max_pages + 1):
        flt = {
            "weight": {"min": 18, "max": 24},
            "from": {"id": str(from_id), "type": 0},
            "to": {"id": str(to_id), "type": 0},
        }
        payload = {"page": page, "items_per_page": 50, "filter": flt}
        delay = 2.0
        for attempt in range(3):
            try:
                req = urllib.request.Request(
                    SEARCH_URL, data=json.dumps(payload).encode("utf-8"), headers=HEADERS
                )
                with urllib.request.urlopen(req, timeout=12) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    loads = data.get("loads", [])
                    results.extend(loads)
                    total = data.get("totalItems", 0)
                    print(f"[ATI] ({from_id}->{to_id}) p={page}: {len(loads)} (total={total})", flush=True)
                    if len(loads) == 0 or len(results) >= total:
                        return results
                    break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 2:
                    print(f"[ATI] 429 on ({from_id}->{to_id}) p={page}, wait {delay}s...", flush=True)
                    time.sleep(delay)
                    delay *= 2
                else:
                    print(f"[ATI] Skip ({from_id}->{to_id}) p={page}: HTTP {e.code}", flush=True)
                    return results
            except Exception as e:
                print(f"[ATI] Skip ({from_id}->{to_id}) p={page}: {e}", flush=True)
                return results
        time.sleep(1.5)
    return results


def fetch_tg_firm_recent() -> list[dict]:
    url = "https://t.me/s/firm_logisticgroup"
    req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
    posts = []
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            raw_html = resp.read().decode("utf-8", errors="replace")
        blocks = re.split(r'<div class="tgme_widget_message_wrap', raw_html)
        for b in blocks[1:]:
            pm = re.search(r'data-post="([^"]+)"', b)
            tm = re.search(r'<time[^>]*datetime="([^"]+)"', b)
            tx = re.search(r'<div class="[^"]*tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', b, re.DOTALL)
            if pm and tx:
                dt_str = tm.group(1) if tm else ""
                clean = re.sub(r'<br\s*/?>', '\n', tx.group(1))
                clean = html.unescape(re.sub(r'<[^>]+>', '', clean)).strip()
                posts.append({
                    "post_id": pm.group(1),
                    "date": dt_str[:16],
                    "link": f"https://t.me/{pm.group(1)}",
                    "text": clean
                })
    except Exception as e:
        print(f"[TG] Error: {e}", flush=True)
    return posts


def main():
    con = sqlite3.connect(DB_PATH)
    old_ids = {r[0] for r in con.execute("SELECT ati_id FROM ati_loads").fetchall()}
    con.close()

    raw_map = {}
    if RAW_FALLBACK_PATH.exists():
        try:
            for it in json.loads(RAW_FALLBACK_PATH.read_text(encoding="utf-8")):
                raw_map[it["id"]] = it
                old_ids.add(str(it["id"]))
        except Exception:
            pass

    pairs = [
        (33, 14), (14, 33),  # Turkey <-> UZ
        (50, 14), (14, 50),  # China <-> UZ
        (28, 14), (14, 28),  # Poland <-> UZ
        (58, 14), (14, 58),  # Iran <-> UZ
    ]
    raw_fetched = []
    for f_id, t_id in pairs:
        raw_fetched.extend(fetch_ati_pair(f_id, t_id, max_pages=2))
        time.sleep(1.5)

    for it in raw_fetched:
        raw_map[it["id"]] = it

    RAW_FALLBACK_PATH.write_text(
        json.dumps(list(raw_map.values()), ensure_ascii=False, indent=2), encoding="utf-8"
    )

    now_utc = datetime.now(timezone.utc)
    records = []
    new_records = []
    for it in raw_map.values():
        rec = transform_load(it, now_utc)
        if rec:
            records.append(rec)
            if rec["ati_id"] not in old_ids:
                new_records.append(rec)

    records.sort(key=lambda x: (-x["is_selected"], x["days_on_site"]))
    save_to_db(records)

    export_payload = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total": len(records),
        "selected_count": sum(1 for r in records if r["is_selected"] == 1),
        "loads": records,
    }
    json_str = json.dumps(export_payload, ensure_ascii=False, indent=2)
    OUT_JSON_PATH.write_text(json_str, encoding="utf-8")
    OUT_JS_PATH.write_text(f"window.ATI_DASHBOARD_DATA = {json_str};\n", encoding="utf-8")
    LibraryStorage(str(DB_PATH)).export_catalog_json(str(ROOT_DIR / "web" / "catalog.json"))

    print(f"\n=== ТОЛЬКО НОВЫЕ ГРУЗЫ НА ATI.SU ({now_utc.strftime('%Y-%m-%d')}) ===")
    print(f"Всего новых: {len(new_records)} (всего актуальных в базе <=10 дн.: {len(records)})")
    for idx, r in enumerate(new_records, 1):
        print(
            f"{idx}. [{r['category']} | {r['direction']}] {r['from_location']} -> {r['to_location']} | "
            f"{r['cargo_name']} | {r['weight_t']} т / {r['volume_m3']} м3 | "
            f"{r['trucks_count']} авто, {r['truck_type']} {r['temp_regime']} | "
            f"ТН ВЭД: {r['tnved_code']} | Погрузка: {r['loading_date']} | "
            f"На сайте: {r['days_on_site']} дн. | {r['rate_info']} | {r['ati_url']}"
        )

    tg_posts = fetch_tg_firm_recent()
    recent_tg = [p for p in tg_posts if p["date"][:10] >= "2026-12-07"]
    print(f"\n=== СВЕЖИЕ ПОСТЫ TELEGRAM @firm_logisticgroup (с 07.12.2026: {len(recent_tg)}) ===")
    for p in recent_tg:
        first = p["text"].replace("\n", " | ")[:140]
        print(f"- [{p['date']}] {p['link']} | {first}")


if __name__ == "__main__":
    main()
