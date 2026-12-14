# -*- coding: utf-8 -*-
"""
ATI.SU Cargo Search Script:
Filters:
1. Directions related to Uzbekistan (Export / Import), China, Turkey, Iran, Poland.
2. Weight: strictly >= 18 tons.
3. Date limit: <= 10 days on site (after 2026-11-16).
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
NOW = datetime(2026, 11, 26, 10, 50, 0, tzinfo=timezone.utc)
MAX_DAYS = 10
CUTOFF_DATE = NOW - timedelta(days=MAX_DAYS)

# Country IDs on ATI.SU
COUNTRIES = {
    "Узбекистан": 14,
    "Китай": 50,
    "Турция": 33,
    "Иран": 58,
    "Польша": 28
}

def search_ati(from_id=None, to_id=None, max_pages=3):
    """Searches ATI.SU loads by country IDs."""
    all_loads = []
    
    for page in range(1, max_pages + 1):
        flt = {
            "weight": {"from": 18} # Pre-filter by >= 18 tons if supported, or filter locally
        }
        if from_id:
            flt["from"] = {"id": str(from_id), "type": 0}
        if to_id:
            flt["to"] = {"id": str(to_id), "type": 0}
            
        payload = {
            "page": page,
            "items_per_page": 50,
            "filter": flt
        }
        
        try:
            req = urllib.request.Request(SEARCH_URL, data=json.dumps(payload).encode('utf-8'), headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                loads = data.get("loads", [])
                if not loads:
                    break
                all_loads.extend(loads)
                total_items = data.get("totalItems", 0)
                if len(all_loads) >= total_items:
                    break
        except Exception as e:
            print(f"Error on page {page} (from={from_id}, to={to_id}): {e}")
            break
            
    return all_loads

def parse_load_item(item):
    """Extracts and verifies load attributes against criteria."""
    # Weight check
    load_info = item.get("load", {})
    weight = load_info.get("weight") or 0
    if weight < 18:
        return None
        
    # Date check (<= 10 days)
    # Check changeDate and addDate
    date_str = item.get("changeDate") or item.get("addDate")
    if date_str:
        try:
            # Format: "2026-11-25T08:47:22.8418547Z"
            dt_clean = date_str.split(".")[0].replace("Z", "")
            item_dt = datetime.fromisoformat(dt_clean).replace(tzinfo=timezone.utc)
            days_old = (NOW - item_dt).total_seconds() / 86400.0
            if days_old > MAX_DAYS:
                return None
        except Exception:
            days_old = 0
    else:
        days_old = 0
        
    # Geo locations
    loading = item.get("loading", {})
    unloading = item.get("unloading", {})
    
    loc_from = loading.get("location", {})
    from_city = loc_from.get("city") or ""
    from_region = loc_from.get("region") or ""
    from_country = loc_from.get("fullGeoName", "")
    
    loc_to = unloading.get("location", {})
    to_city = loc_to.get("city") or ""
    to_region = loc_to.get("region") or ""
    to_country = loc_to.get("fullGeoName", "")
    
    route_origin = f"{from_city} ({from_region})" if from_region and from_region != from_city else from_city or from_country
    route_dest = f"{to_city} ({to_region})" if to_region and to_region != to_city else to_city or to_country

    cargo_name = load_info.get("cargoType") or "Груз"
    truck_info = item.get("truck", {})
    truck_type = truck_info.get("carType") or ""
    rate_info = item.get("rate", {})
    price = rate_info.get("price") or ""
    currency = rate_info.get("currency") or ""
    price_str = f"{price} {currency}".strip() if price else "Договорная"

    # Identify category
    full_text = f"{from_country} {to_country} {from_city} {to_city}".lower()
    
    is_china = "китай" in full_text or "china" in full_text
    is_turkey = "турци" in full_text or "turkey" in full_text
    is_iran = "иран" in full_text or "iran" in full_text
    is_poland = "польш" in full_text or "poland" in full_text
    is_uzbekistan = "узбекистан" in full_text or "uzbekistan" in full_text

    cat = "ДРУГИЕ МЕЖДУНАРОДНЫЕ (Узбекистан)"
    if is_china:
        cat = "КИТАЙ 🇨🇳"
    elif is_turkey:
        cat = "ТУРЦИЯ 🇹🇷"
    elif is_iran:
        cat = "ИРАН 🇮🇷"
    elif is_poland:
        cat = "ПОЛЬША 🇵🇱"

    return {
        "id": item.get("id"),
        "category": cat,
        "from": route_origin,
        "to": route_dest,
        "full_from": from_country,
        "full_to": to_country,
        "cargo": cargo_name,
        "weight": weight,
        "volume": load_info.get("volume"),
        "truck": truck_type,
        "price": price_str,
        "days_on_site": round(days_old, 1),
        "change_date": date_str[:10] if date_str else "",
        "ati_link": f"https://loads.ati.su/#?loadId={item.get('id')}"
    }

def main():
    print(f"[*] Сбор грузов с ATI.SU (Дата проверки: {NOW.strftime('%Y-%m-%d %H:%M')})...")
    print(f"[*] Критерии: Вес >= 18 тонн, Стоит на сайте <= 10 дней (не ранее {CUTOFF_DATE.strftime('%Y-%m-%d')}).\n")
    
    all_raw = []
    
    # 1. Export from Uzbekistan
    print("1. Поиск: ЭКСПОРТ из Узбекистана (from: UZ)...")
    uz_export = search_ati(from_id=COUNTRIES["Узбекистан"], max_pages=4)
    print(f"   Найдено сырых заявок: {len(uz_export)}")
    all_raw.extend(uz_export)
    
    # 2. Import into Uzbekistan
    print("2. Поиск: ИМПОРТ в Узбекистан (to: UZ)...")
    uz_import = search_ati(to_id=COUNTRIES["Узбекистан"], max_pages=4)
    print(f"   Найдено сырых заявок: {len(uz_import)}")
    all_raw.extend(uz_import)
    
    # 3. China <-> All
    print("3. Поиск: КИТАЙ (from: China)...")
    cn_loads = search_ati(from_id=COUNTRIES["Китай"], max_pages=2)
    print(f"   Найдено сырых заявок: {len(cn_loads)}")
    all_raw.extend(cn_loads)

    # 4. Turkey <-> All
    print("4. Поиск: ТУРЦИЯ (from: Turkey)...")
    tr_loads = search_ati(from_id=COUNTRIES["Турция"], max_pages=2)
    print(f"   Найдено сырых заявок: {len(tr_loads)}")
    all_raw.extend(tr_loads)

    # 5. Poland <-> All
    print("5. Поиск: ПОЛЬША (from: Poland)...")
    pl_loads = search_ati(from_id=COUNTRIES["Польша"], max_pages=2)
    print(f"   Найдено сырых заявок: {len(pl_loads)}")
    all_raw.extend(pl_loads)

    # 6. Iran <-> All
    print("6. Поиск: ИРАН (from: Iran)...")
    ir_loads = search_ati(from_id=COUNTRIES["Иран"], max_pages=2)
    print(f"   Найдено сырых заявок: {len(ir_loads)}")
    all_raw.extend(ir_loads)

    # Deduplicate by load ID
    seen_ids = set()
    filtered_loads = []
    for item in all_raw:
        lid = item.get("id")
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        
        parsed = parse_load_item(item)
        if parsed:
            filtered_loads.append(parsed)

    print(f"\n[+] ИТОГО отфильтровано подходящих грузов (>=18 т, <=10 дней): {len(filtered_loads)}")
    
    # Save to JSON
    with open("scripts/ati_filtered_cargos.json", "w", encoding="utf-8") as f:
        json.dump(filtered_loads, f, ensure_ascii=False, indent=2)

    # Group by category
    categories = {}
    for fl in filtered_loads:
        cat = fl["category"]
        categories.setdefault(cat, []).append(fl)

    for cat_name, items in categories.items():
        print(f"\n==================== {cat_name} ({len(items)} грузов) ====================")
        for idx, it in enumerate(items, 1):
            print(f"{idx}. {it['from']} ➔ {it['to']} | {it['cargo']} | {it['weight']} т | Стоит: {it['days_on_site']} дн. ({it['change_date']})")

if __name__ == "__main__":
    main()
