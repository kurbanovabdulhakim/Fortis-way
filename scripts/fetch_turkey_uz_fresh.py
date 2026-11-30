# -*- coding: utf-8 -*-
"""
Fetches fresh Turkey <-> Uzbekistan loads from ATI.SU with polite rate-limit
handling (backoff on HTTP 429), merges into ati_raw_full.json, updates
db/fortisway.db (ati_loads), web/ati_data.{json,js}, and web/catalog.{json,js}.
"""

import json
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


def fetch_with_backoff(from_id: int, to_id: int, max_pages: int = 2) -> list[dict]:
    results = []
    for page in range(1, max_pages + 1):
        flt = {
            "weight": {"min": 18, "max": 24},
            "from": {"id": str(from_id), "type": 0},
            "to": {"id": str(to_id), "type": 0},
        }
        payload = {"page": page, "items_per_page": 50, "filter": flt}
        delay = 2.0
        for attempt in range(4):
            try:
                req = urllib.request.Request(
                    SEARCH_URL, data=json.dumps(payload).encode("utf-8"), headers=HEADERS
                )
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    loads = data.get("loads", [])
                    results.extend(loads)
                    total = data.get("totalItems", 0)
                    print(f"[+] ({from_id} -> {to_id}) p={page}: got {len(loads)} (total={total})", flush=True)
                    if len(loads) == 0 or len(results) >= total:
                        return results
                    break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    print(f"[!] 429 rate-limit on ({from_id}->{to_id}) p={page}, sleeping {delay}s...", flush=True)
                    time.sleep(delay)
                    delay *= 2
                elif e.code == 404:
                    return results
                else:
                    print(f"[!] HTTP {e.code} on ({from_id}->{to_id}) p={page}", flush=True)
                    return results
            except Exception as e:
                if attempt < 3:
                    print(f"[!] Retry ({from_id}->{to_id}) p={page}: {e}", flush=True)
                    time.sleep(delay)
                    delay *= 2
                else:
                    print(f"[!] Failed ({from_id}->{to_id}) p={page}: {e}", flush=True)
                    return results
        time.sleep(1.5)
    return results


def main():
    con = sqlite3.connect(DB_PATH)
    old_ids = {
        r[0]
        for r in con.execute(
            "SELECT ati_id FROM ati_loads WHERE from_location LIKE '%Турц%' OR to_location LIKE '%Турц%'"
        ).fetchall()
    }
    con.close()

    time.sleep(1.5)
    tr_to_uz = fetch_with_backoff(33, 14, max_pages=2)
    time.sleep(2.0)
    uz_to_tr = fetch_with_backoff(14, 33, max_pages=2)

    raw_map = {}
    if RAW_FALLBACK_PATH.exists():
        try:
            for it in json.loads(RAW_FALLBACK_PATH.read_text(encoding="utf-8")):
                raw_map[it["id"]] = it
        except Exception:
            pass

    for it in tr_to_uz + uz_to_tr:
        raw_map[it["id"]] = it

    RAW_FALLBACK_PATH.write_text(
        json.dumps(list(raw_map.values()), ensure_ascii=False, indent=2), encoding="utf-8"
    )

    now_utc = datetime.now(timezone.utc)
    records = []
    for it in raw_map.values():
        rec = transform_load(it, now_utc)
        if rec:
            records.append(rec)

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

    tr_records = [
        r for r in records if "турц" in r["from_location"].lower() or "турц" in r["to_location"].lower()
    ]
    new_tr = [r for r in tr_records if r["ati_id"] not in old_ids]

    print(f"\n=== ИТОГ ПО ТУРЦИИ ⇄ УЗБЕКИСТАН (18-24 т, <=10 дн, без ADR/леса/цитрусов) ===")
    print(f"Всего в базе по Турции: {len(tr_records)} | Из них НОВЫХ: {len(new_tr)}")
    for idx, r in enumerate(tr_records, 1):
        tag = "[НОВЫЙ] " if r["ati_id"] not in old_ids else ""
        print(
            f"{idx}. {tag}{r['direction']} | {r['from_location']} -> {r['to_location']} | "
            f"{r['cargo_name']} | {r['weight_t']} т / {r['volume_m3']} м3 | "
            f"{r['trucks_count']} авто, {r['truck_type']} {r['temp_regime']} | "
            f"ТН ВЭД: {r['tnved_code']} | Погрузка: {r['loading_date']} | "
            f"На сайте: {r['days_on_site']} дн. | {r['ati_url']}"
        )


if __name__ == "__main__":
    main()
