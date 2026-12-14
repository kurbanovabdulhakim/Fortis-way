# -*- coding: utf-8 -*-
"""
Collects and filters cargo listings from ATI.SU according to exact user criteria:
1. Category A: Турция, Иран, Польша (Turkey, Iran, Poland)
2. Category B: Китай (China)
3. Category C: Экспорт / Импорт Узбекистана
Filters:
- Weight: strictly >= 18 tons
- Days on site: strictly <= 10 days (after 2026-11-16)
Outputs a concise short list: [Откуда ➔ Куда | Какой груз | Вес | Дней на сайте]
"""

import urllib.request
import json
from datetime import datetime, timezone, timedelta

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Content-Type': 'application/json',
    'Accept': 'application/json, text/plain, */*',
    'Origin': 'https://loads.ati.su',
    'Referer': 'https://loads.ati.su/'
}

SEARCH_URL = "https://loads.ati.su/webapi/public/v1.0/loads/search"
NOW = datetime(2026, 11, 26, 11, 0, 0, tzinfo=timezone.utc)
MAX_DAYS = 10.0

def fetch_ati_loads(from_id=None, to_id=None, limit=50):
    payload = {
        "page": 1,
        "items_per_page": limit,
        "filter": {
            "weight": {"min": 18}
        }
    }
    if from_id is not None:
        payload["filter"]["from"] = {"id": str(from_id), "type": 0}
    if to_id is not None:
        payload["filter"]["to"] = {"id": str(to_id), "type": 0}

    try:
        req = urllib.request.Request(SEARCH_URL, data=json.dumps(payload).encode('utf-8'), headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data.get("loads", [])
    except Exception as e:
        print(f"Error fetching (from={from_id}, to={to_id}): {e}")
        return []

def parse_item(it):
    load_info = it.get("load", {})
    weight = load_info.get("weight") or 0
    if weight < 18:
        return None

    # Check 10 days limit
    # Priority: changeDate, fallback: addDate
    date_str = it.get("changeDate") or it.get("addDate")
    if not date_str:
        return None
    try:
        dt_clean = date_str.split(".")[0].replace("Z", "")
        item_dt = datetime.fromisoformat(dt_clean).replace(tzinfo=timezone.utc)
        days_old = (NOW - item_dt).total_seconds() / 86400.0
        if days_old > MAX_DAYS or days_old < 0:
            return None
    except Exception:
        return None

    # Geo locations
    loc_from = it.get("loading", {}).get("location", {})
    from_city = loc_from.get("city") or ""
    from_region = loc_from.get("region") or ""
    from_country = loc_from.get("fullGeoName") or ""

    loc_to = it.get("unloading", {}).get("location", {})
    to_city = loc_to.get("city") or ""
    to_region = loc_to.get("region") or ""
    to_country = loc_to.get("fullGeoName") or ""

    from_text = f"{from_city} ({from_region})" if from_region and from_region != from_city else from_city or from_country
    to_text = f"{to_city} ({to_region})" if to_region and to_region != to_city else to_city or to_country

    cargo = load_info.get("cargoType") or "Груз"
    truck = it.get("truck", {}).get("carType") or "Любой кузов"
    rate = it.get("rate", {})
    price = rate.get("price")
    curr = rate.get("currency") or ""
    price_str = f"{price} {curr}" if price else "Договорная"

    full_geo = f"{from_country} {to_country} {from_city} {to_city}".lower()

    return {
        "id": it.get("id"),
        "from": from_text,
        "to": to_text,
        "cargo": cargo,
        "weight": weight,
        "truck": truck,
        "price": price_str,
        "days_on_site": round(days_old, 1),
        "full_geo": full_geo,
        "date": date_str[:10]
    }

def main():
    print("[*] Запрос данных с ATI.SU по всем направлениям...")
    
    # 1. China
    # China to Uzbekistan, China to all, Uzbekistan to China
    cn_loads_raw = fetch_ati_loads(from_id=50, limit=50) # From China
    cn_to_uz_raw = fetch_ati_loads(from_id=50, to_id=14, limit=50) # China -> UZ
    uz_to_cn_raw = fetch_ati_loads(from_id=14, to_id=50, limit=50) # UZ -> China

    # 2. Turkey, Iran, Poland
    tr_loads_raw = fetch_ati_loads(from_id=33, limit=50) # From Turkey
    tr_to_uz_raw = fetch_ati_loads(from_id=33, to_id=14, limit=50) # Turkey -> UZ
    uz_to_tr_raw = fetch_ati_loads(from_id=14, to_id=33, limit=50) # UZ -> Turkey

    pl_loads_raw = fetch_ati_loads(from_id=28, limit=50) # From Poland
    pl_to_uz_raw = fetch_ati_loads(from_id=28, to_id=14, limit=50) # Poland -> UZ
    uz_to_pl_raw = fetch_ati_loads(from_id=14, to_id=28, limit=50) # UZ -> Poland

    ir_loads_raw = fetch_ati_loads(from_id=58, limit=30) # From Iran
    ir_to_uz_raw = fetch_ati_loads(from_id=58, to_id=14, limit=30) # Iran -> UZ

    # 3. General Uzbekistan Export & Import
    uz_exp_raw = fetch_ati_loads(from_id=14, limit=50)
    uz_imp_raw = fetch_ati_loads(to_id=14, limit=50)

    # Process and filter
    seen = set()
    category_tip = [] # Turkey, Iran, Poland
    category_china = [] # China
    category_uz_other = [] # Other UZ export/import

    all_raw_batches = [
        ("cn", cn_loads_raw + cn_to_uz_raw + uz_to_cn_raw),
        ("tip", tr_loads_raw + tr_to_uz_raw + uz_to_tr_raw + pl_loads_raw + pl_to_uz_raw + uz_to_pl_raw + ir_loads_raw + ir_to_uz_raw),
        ("uz", uz_exp_raw + uz_imp_raw)
    ]

    for batch_type, batch in all_raw_batches:
        for it in batch:
            lid = it.get("id")
            if not lid or lid in seen:
                continue
            seen.add(lid)
            
            p = parse_item(it)
            if not p:
                continue
                
            geo = p["full_geo"]
            is_cn = "китай" in geo or "china" in geo
            is_tr = "турци" in geo or "turkey" in geo
            is_pl = "польш" in geo or "poland" in geo
            is_ir = "иран" in geo or "iran" in geo
            is_uz = "узбек" in geo or "uzbek" in geo
            
            if is_cn:
                category_china.append(p)
            elif is_tr or is_pl or is_ir:
                category_tip.append(p)
            elif is_uz:
                category_uz_other.append(p)

    print(f"\n==================== КАТЕГОРИЯ: ТУРЦИЯ, ИРАН, ПОЛЬША (Найдено: {len(category_tip)}) ====================")
    for idx, c in enumerate(category_tip[:25], 1):
        print(f"{idx}. {c['from']} ➔ {c['to']} | {c['cargo']} | {c['weight']} т ({c['price']}) | На сайте: {c['days_on_site']} дн. [{c['date']}]")

    print(f"\n==================== КАТЕГОРИЯ: КИТАЙ (Найдено: {len(category_china)}) ====================")
    for idx, c in enumerate(category_china[:25], 1):
        print(f"{idx}. {c['from']} ➔ {c['to']} | {c['cargo']} | {c['weight']} т ({c['price']}) | На сайте: {c['days_on_site']} дн. [{c['date']}]")

    print(f"\n==================== ДРУГИЕ ГРУЗЫ УЗБЕКИСТАНА (Найдено: {len(category_uz_other)}) ====================")
    for idx, c in enumerate(category_uz_other[:25], 1):
        print(f"{idx}. {c['from']} ➔ {c['to']} | {c['cargo']} | {c['weight']} т ({c['price']}) | На сайте: {c['days_on_site']} дн. [{c['date']}]")

    # Save to JSON
    with open("scripts/ati_short_list.json", "w", encoding="utf-8") as f:
        json.dump({
            "category_tip": category_tip,
            "category_china": category_china,
            "category_uz_other": category_uz_other
        }, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
