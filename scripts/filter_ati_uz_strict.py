# -*- coding: utf-8 -*-
"""
Strict ATI.SU filter for FortisWay:
- Direct Uzbekistan Export or Import only (international)
- Weight: 18 to 24 tons inclusive
- Age on site: <= 10 days
- Excludes: ADR / dangerous goods, lumber/wood, citrus fruits
"""

import urllib.request
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Content-Type': 'application/json',
    'Accept': 'application/json, text/plain, */*',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}

SEARCH_URL = "https://loads.ati.su/webapi/public/v1.0/loads/search"
NOW = datetime(2026, 11, 26, 11, 12, 0, tzinfo=timezone.utc)
MAX_DAYS = 10.0

EXCLUDE_ADR_KW = ["опасн", "adr", "адр", "кислот", "щелоч", "взрыв", "огнеопас"]
EXCLUDE_WOOD_KW = ["древесин", "пиломатериал", "тахта", "лес ", "кругляк", "доск", "брус", "фанер", "шпон", "дсп", "мдф", "лдсп"]
EXCLUDE_CITRUS_KW = ["цитрус", "мандарин", "апельсин", "лимон", "грейпфрут", "помело", "лайм"]


def fetch_pages(from_id=None, to_id=None, max_pages=2):
    results = []
    for page in range(1, max_pages + 1):
        flt = {"weight": {"min": 18, "max": 24}}
        if from_id is not None:
            flt["from"] = {"id": str(from_id), "type": 0}
        if to_id is not None:
            flt["to"] = {"id": str(to_id), "type": 0}

        payload = {"page": page, "items_per_page": 50, "filter": flt}
        try:
            req = urllib.request.Request(SEARCH_URL, data=json.dumps(payload).encode('utf-8'), headers=HEADERS)
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                loads = data.get("loads", [])
                results.extend(loads)
                total = data.get("totalItems", 0)
                if len(loads) == 0 or len(results) >= total:
                    break
        except Exception as e:
            print(f"[!] Skip (from={from_id}, to={to_id}, p={page}): {e}", flush=True)
            break
    return results


def filter_load(it):
    load_info = it.get("load", {})
    weight = load_info.get("weight") or 0
    if weight < 18 or weight > 24:
        return None

    # Exclude ADR
    if (load_info.get("adr") or 0) > 0:
        return None

    cargo = (load_info.get("cargoType") or "Груз").strip()
    cargo_lower = cargo.lower()

    if any(kw in cargo_lower for kw in EXCLUDE_ADR_KW):
        return None
    if any(kw in cargo_lower for kw in EXCLUDE_WOOD_KW):
        return None
    if any(kw in cargo_lower for kw in EXCLUDE_CITRUS_KW):
        return None

    # Date check <= 10 days
    date_str = it.get("changeDate") or it.get("addDate")
    if not date_str:
        return None
    try:
        dt_clean = date_str.split(".")[0].replace("Z", "")
        item_dt = datetime.fromisoformat(dt_clean).replace(tzinfo=timezone.utc)
        days_old = (NOW - item_dt).total_seconds() / 86400.0
        if days_old > MAX_DAYS or days_old < -0.5:
            return None
    except Exception:
        return None

    # Geo check: strictly international Uzbekistan (Export or Import)
    loc_from = it.get("loading", {}).get("location", {})
    loc_to = it.get("unloading", {}).get("location", {})
    full_from = loc_from.get("fullGeoName") or ""
    full_to = loc_to.get("fullGeoName") or ""

    from_is_uz = "узбекистан" in full_from.lower()
    to_is_uz = "узбекистан" in full_to.lower()

    # Must be connected to Uzbekistan, and NOT domestic (UZ -> UZ)
    if not (from_is_uz ^ to_is_uz):
        return None

    from_city = loc_from.get("city") or ""
    from_reg = loc_from.get("region") or ""
    to_city = loc_to.get("city") or ""
    to_reg = loc_to.get("region") or ""

    # Country extraction from fullGeoName (usually last comma-separated part)
    from_country = full_from.split(",")[-1].strip() if "," in full_from else full_from
    to_country = full_to.split(",")[-1].strip() if "," in full_to else full_to

    from_label = f"{from_city} ({from_country})" if not from_is_uz and from_city and from_country != from_city else (f"{from_city} ({from_reg})" if from_reg and from_reg != from_city else from_city or full_from)
    to_label = f"{to_city} ({to_country})" if not to_is_uz and to_city and to_country != to_city else (f"{to_city} ({to_reg})" if to_reg and to_reg != to_city else to_city or full_to)

    direction = "ЭКСПОРТ (ИЗ УЗБ)" if from_is_uz else "ИМПОРТ (В УЗБ)"
    partner_geo = (full_to if from_is_uz else full_from).lower()

    if "турци" in partner_geo:
        cat = "ТУРЦИЯ / ИРАН / ПОЛЬША"
    elif "иран" in partner_geo:
        cat = "ТУРЦИЯ / ИРАН / ПОЛЬША"
    elif "польш" in partner_geo:
        cat = "ТУРЦИЯ / ИРАН / ПОЛЬША"
    elif "китай" in partner_geo:
        cat = "КИТАЙ"
    else:
        cat = "ОСТАЛЬНЫЕ СТРАНЫ (УЗБ)"

    rate = it.get("rate", {})
    price = rate.get("price")
    curr = rate.get("currency") or ""
    price_str = f"{price} {curr}".strip() if price else "Договорная"

    return {
        "id": it.get("id"),
        "category": cat,
        "direction": direction,
        "from": from_label,
        "to": to_label,
        "cargo": cargo,
        "weight": weight,
        "volume": load_info.get("volume") or 0,
        "truck": (it.get("truck") or {}).get("carType") or "",
        "price": price_str,
        "days_on_site": round(max(days_old, 0.0), 1),
        "date": date_str[:10]
    }


def main():
    print("[*] Запуск строгого поиска на ATI.SU (18-24т, <=10 дн, только Узб, без ADR/леса/цитрусов)...", flush=True)
    queries = [
        (14, None, 3),
        (None, 14, 3),
        (33, 14, 2), (14, 33, 2),
        (58, 14, 2), (14, 58, 2),
        (28, 14, 2), (14, 28, 2),
        (50, 14, 2), (14, 50, 2),
    ]
    raw_items = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(fetch_pages, f_id, t_id, mp) for f_id, t_id, mp in queries]
        for fut in as_completed(futs):
            raw_items.extend(fut.result())

    seen = set()
    valid = []
    for it in raw_items:
        lid = it.get("id")
        if not lid or lid in seen:
            continue
        seen.add(lid)
        res = filter_load(it)
        if res:
            valid.append(res)

    valid.sort(key=lambda x: x["days_on_site"])

    with open("scripts/ati_strict_uz.json", "w", encoding="utf-8") as f:
        json.dump(valid, f, ensure_ascii=False, indent=2)

    print(f"[+] Найдено подходящих грузов: {len(valid)}\n")
    for cat in ["ТУРЦИЯ / ИРАН / ПОЛЬША", "КИТАЙ", "ОСТАЛЬНЫЕ СТРАНЫ (УЗБ)"]:
        items = [x for x in valid if x["category"] == cat]
        print(f"=== {cat} ({len(items)}) ===")
        for i, x in enumerate(items, 1):
            print(f"{i}. [{x['direction']}] {x['from']} ➔ {x['to']} | {x['cargo']} | {x['weight']} т | {x['days_on_site']} дн.")
        print()


if __name__ == "__main__":
    main()
