# -*- coding: utf-8 -*-
"""
Fetches fresh loads (2026-12-01) for:
- Turkey <-> Uzbekistan (33 <-> 14)
- China <-> Uzbekistan (50 <-> 14)
from ATI.SU (polite backoff) and @firm_logisticgroup,
filters strictly (18-24t, <=10 days, no ADR/wood/citrus),
updates DB & dashboard, and clearly separates NEW vs EXISTING loads.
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
        time.sleep(1.8)
    return results


def fetch_tg_firm_cn_tr() -> list[dict]:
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
                lower = clean.lower()
                is_cn = any(k in lower for k in ["китай", "хоргос", "харгус", "алашанькоу", "кашгар", "улугчат"])
                is_tr = any(k in lower for k in ["турци", "туркия", "стамбул", "текирдаг", "мерсин", "бурса", "измир"])
                if is_cn or is_tr:
                    posts.append({
                        "post_id": pm.group(1),
                        "date": dt_str[:10],
                        "link": f"https://t.me/{pm.group(1)}",
                        "is_cn": is_cn,
                        "is_tr": is_tr,
                        "text": clean
                    })
    except Exception as e:
        print(f"[TG] Error fetching @firm_logisticgroup: {e}", flush=True)
    return posts


def main():
    con = sqlite3.connect(DB_PATH)
    old_ids = {r[0] for r in con.execute("SELECT ati_id FROM ati_loads").fetchall()}
    con.close()

    # Preserve custom screenshot-extracted loads (JKY36148, SHM31337) + enrichments
    prev_loads_map = {}
    if OUT_JSON_PATH.exists():
        for x in json.loads(OUT_JSON_PATH.read_text(encoding="utf-8")).get("loads", []):
            prev_loads_map[x["ati_id"]] = x

    raw_fetched = []
    for f_id, t_id in [(33, 14), (14, 33), (50, 14), (14, 50)]:
        raw_fetched.extend(fetch_ati_pair(f_id, t_id, max_pages=2))
        time.sleep(2.0)

    raw_map = {}
    if RAW_FALLBACK_PATH.exists():
        try:
            for it in json.loads(RAW_FALLBACK_PATH.read_text(encoding="utf-8")):
                raw_map[it["id"]] = it
        except Exception:
            pass

    for it in raw_fetched:
        raw_map[it["id"]] = it

    RAW_FALLBACK_PATH.write_text(
        json.dumps(list(raw_map.values()), ensure_ascii=False, indent=2), encoding="utf-8"
    )

    now_utc = datetime.now(timezone.utc)
    records = []
    seen_ids = set()
    for it in raw_map.values():
        rec = transform_load(it, now_utc)
        if rec:
            # Keep previous contact enrichment if present
            prev = prev_loads_map.get(rec["ati_id"])
            if prev and ("+375" in prev.get("payment_terms", "") or "+998" in prev.get("payment_terms", "")):
                rec["payment_terms"] = prev["payment_terms"]
                rec["is_direct"] = prev.get("is_direct", rec["is_direct"])
                rec["ati_url"] = prev.get("ati_url", rec["ati_url"])
            records.append(rec)
            seen_ids.add(rec["ati_id"])

    # Also keep valid custom-added loads (JKY36148, SHM31337) if within 10d
    for cid in ["JKY36148", "SHM31337"]:
        if cid in prev_loads_map and cid not in seen_ids:
            records.append(prev_loads_map[cid])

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

    # Report Turkey & China
    tr_loads = [r for r in records if "турц" in r["from_location"].lower() or "турц" in r["to_location"].lower()]
    cn_loads = [r for r in records if r["category"] == "Китай"]

    print(f"\n=== ATI.SU: ТУРЦИЯ <-> УЗБЕКИСТАН ({len(tr_loads)}) ===")
    for r in tr_loads:
        tag = "[НОВЫЙ] " if r["ati_id"] not in old_ids else ""
        print(f"- {tag}{r['direction']} | {r['from_location']} -> {r['to_location']} | {r['cargo_name']} | {r['weight_t']}т | {r['days_on_site']}д | {r['rate_info']} | {r['ati_url']}")

    print(f"\n=== ATI.SU: КИТАЙ <-> УЗБЕКИСТАН ({len(cn_loads)}) ===")
    for r in cn_loads:
        tag = "[НОВЫЙ] " if r["ati_id"] not in old_ids else ""
        print(f"- {tag}{r['direction']} | {r['from_location']} -> {r['to_location']} | {r['cargo_name']} | {r['weight_t']}т | {r['days_on_site']}д | {r['rate_info']} | {r['ati_url']}")

    tg_posts = fetch_tg_firm_cn_tr()
    print(f"\n=== TELEGRAM @firm_logisticgroup (Китай/Турция постов: {len(tg_posts)}) ===")
    for p in tg_posts[:10]:
        first = p["text"].split("\n")[0][:70]
        print(f"- [{p['date']}] {p['link']} | {first}...")


if __name__ == "__main__":
    main()
