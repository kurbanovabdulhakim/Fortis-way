# -*- coding: utf-8 -*-
"""
Parser for Public Telegram Cargo Channels:
- https://t.me/firm_logisticgroup
- https://t.me/YUK_BOR_PARADISE
- https://t.me/yuk_markazi0
Filters for cargo offers to/from Uzbekistan and its 12 regions (viloyats).
"""

import sys
import re
import json
import html
from datetime import datetime
from pathlib import Path
import urllib.request
import urllib.error

# Ensure UTF-8 output on Windows
if sys.stdout is not None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

CHANNELS = [
    "firm_logisticgroup",
    "YUK_BOR_PARADISE",
    "yuk_markazi0"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "ru-RU,ru;q=0.9,uz;q=0.8,en;q=0.7",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
}

# Regions of Uzbekistan and keywords
UZ_REGIONS = {
    "Ташкент": ["ташкент", "тошкент", "tashkent", "toshkent", "янгиюль", "чирчик", "алмалык", "ангрен", "бекабад", "кибрай"],
    "Фергана": ["ферган", "фаргон", "fergana", "farg'ona", "fargona", "коканд", "кукон", "qo'qon", "маргилан", "quva", "кува", "яйпан"],
    "Андижан": ["андижан", "андижон", "andijon", "andijan", "асака", "asaka", "шахрихан", "хонобод"],
    "Наманган": ["наманган", "namangan", "чуст", "chust", "учкурган", "косонсой"],
    "Самарканд": ["самарканд", "самарканд", "samarqand", "samarkand", "ургут", "urgut", "каттакурган", "пастдаргом"],
    "Бухара": ["бухар", "бухоро", "buxoro", "bukhara", "гиждуван", "g'ijduvon", "каракуль", "коган"],
    "Навои": ["навои", "навоий", "navoiy", "navoi", "заarafshan", "заравшан", "кармана", "учкудук"],
    "Кашкадарья": ["кашкадар", "кашкадарья", "qashqadaryo", "карши", "qarshi", "шахрисабз", "shahrisabz", "гузар", "мубарек"],
    "Сурхандарья": ["сурхандар", "сурхондарё", "surxondaryo", "термез", "термиз", "termez", "денау", "denov", "байсун", "шерaбад"],
    "Хорезм": ["хорезм", "xorazm", "ургенч", "urganch", "urgench", "хива", "xiva", "хазарасп"],
    "Джизак": ["джизак", "жиззах", "jizzax", "jizzakh", "заамин", "зомин", "галлаарал"],
    "Сырдарья": ["сырдар", "сирдарё", "sirdaryo", "гулистан", "guliston", "янгиер", "ширин", "бахт"],
    "Каракалпакстан": ["каракалпак", "қорақалпоқ", "qoraqalpog'iston", "нукус", "nukus", "кунград", "ходжейли", "беруни"]
}

# Foreign countries for Export / Import detection
FOREIGN_DESTINATIONS = {
    "Россия": ["росси", "рф", "москв", "питер", "спб", "казан", "екатеринбург", "новосибирск", "краснодар", "ростов", "самара", "уфа", "челябинск", "омск", "воронеж", "пермь", "волгоград", "саратов", "тюмень", "барнаул", "ижевск", "ульяновск", "иркутск", "владивосток", "ярославль", "ставрополь", "оренбург", "кемерово", "рязань", "астрахань", "пенза", "липецк", "тула", "киров", "чебоксары", "калининград", "брянск", "иваново", "магнитогорск", "тверь", "белгород", "сочи", "нижний новгород", "russia", "rf"],
    "Казахстан": ["казахстан", "қазоғистон", "kazakhstan", "алматы", "астана", "шымкент", "актау", "атырау", "караганда", "актюбинск", "актобе", "тараз", "павлодар", "семей", "усть-каменогорск", "кызылорда", "уральск", "костанай", "петропавловск"],
    "Кыргызстан": ["кыргызстан", "киргизия", "kyrgyzstan", "бишкек", "ош", "жалалабад"],
    "Таджикистан": ["таджикистан", "тожикистон", "tajikistan", "душанбе", "худжанд"],
    "Туркменистан": ["туркменистан", "туркманистон", "turkmenistan", "ашхабад", "туркменбаши"],
    "Турция": ["турци", "turkey", "türkiye", "стамбул", "istanbul", "анкара", "измир", "мерсин", "бурса", "трабзон"],
    "Китай": ["китай", "хитой", "china", "урумчи", "urumqi", "пекин", "гуанчжоу", "шанхай", "иу", "yiwu", "хоргос", "khorgos", "кашгар", "kashgar"],
    "Грузия": ["грузи", "georgia", "тбилиси", "батуми", "поти"],
    "Азербайджан": ["азербайджан", "azerbaijan", "баку", "baku"],
    "Беларусь": ["беларус", "belarus", "минск", "брест", "гомель", "гродно", "могилев", "витебск"],
    "Европа": ["польш", "poland", "германи", "germany", "нидерланд", "голланди", "netherlands", "литва", "латви", "эстони", "чехи", "италия", "италия", "франци"]
}

def clean_html(raw_html: str) -> str:
    """Cleans HTML tags and decodes entities."""
    text = re.sub(r'<br\s*/?>', '\n', raw_html, flags=re.IGNORECASE)
    text = re.sub(r'</p>', '\n', text, flags=re.IGNORECASE)
    text = re.sub(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', r'\2 (\1)', text, flags=re.DOTALL)
    text = re.sub(r'<[^>]+>', '', text)
    return html.unescape(text).strip()

def fetch_channel_posts(channel: str, limit_pages: int = 2) -> list[dict]:
    """Fetches public channel posts from t.me/s/<channel>."""
    posts = []
    base_url = f"https://t.me/s/{channel}"
    current_url = base_url
    
    for page in range(limit_pages):
        try:
            req = urllib.request.Request(current_url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as resp:
                raw_html = resp.read().decode("utf-8", errors="replace")
        except Exception as e:
            print(f"[!] Ошибка загрузки {current_url}: {e}")
            break

        # Find all message blocks
        # Pattern matches: <div class="tgme_widget_message_wrap js-widget_message_wrap" ...>
        # Each message has data-post="channel/id"
        msg_blocks = re.findall(
            r'(<div class="tgme_widget_message\s+[^"]*js-widget_message"[^>]*data-post="([^"]+)"[^>]*>.*?</div>\s*<!-- /.tgme_widget_message -->)',
            raw_html,
            re.DOTALL
        )
        
        page_posts = []
        for full_block, post_id in msg_blocks:
            # Extract datetime
            time_match = re.search(r'<time[^>]*datetime="([^"]+)"[^>]*>([^<]+)</time>', full_block)
            post_time = time_match.group(1) if time_match else ""
            
            # Extract text
            text_match = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', full_block, re.DOTALL)
            if not text_match:
                continue
            
            raw_text = text_match.group(1)
            clean_txt = clean_html(raw_text)
            if not clean_txt or len(clean_txt) < 15:
                continue
                
            views_match = re.search(r'<span class="tgme_widget_message_views"[^>]*>([^<]+)</span>', full_block)
            views = views_match.group(1) if views_match else ""

            page_posts.append({
                "channel": channel,
                "post_id": post_id,
                "link": f"https://t.me/{post_id}",
                "datetime": post_time,
                "views": views,
                "text": clean_txt
            })
            
        posts.extend(page_posts)
        
        # Check for previous page link (href="?before=...")
        before_match = re.search(r'<a\s+class="tme_messages_more[^"]*"\s+href="([^"]+)"', raw_html)
        if before_match and page < limit_pages - 1:
            next_param = before_match.group(1)
            current_url = f"https://t.me{next_param}" if next_param.startswith("/") else f"https://t.me/s/{channel}{next_param}"
        else:
            break

    # Deduplicate by post_id
    seen = set()
    unique_posts = []
    for p in posts:
        if p["post_id"] not in seen:
            seen.add(p["post_id"])
            unique_posts.append(p)
    return unique_posts

def analyze_post(post: dict) -> dict:
    """Analyzes text to classify cargo route, direction, regions, and contact details."""
    text = post["text"]
    lower = text.lower()
    
    # 1. Identify Uzbekistan regions
    detected_regions = []
    for reg, keywords in UZ_REGIONS.items():
        if any(re.search(r'\b' + re.escape(kw), lower) for kw in keywords):
            detected_regions.append(reg)

    has_uzbekistan = bool(detected_regions) or ("узбекистан" in lower) or ("ўзбекистон" in lower) or ("uzbekistan" in lower) or ("uzb" in lower)

    # 2. Identify Foreign destinations
    detected_foreign = []
    for country, keywords in FOREIGN_DESTINATIONS.items():
        if any(re.search(r'\b' + re.escape(kw), lower) for kw in keywords):
            detected_foreign.append(country)

    # 3. Determine Direction
    direction = "OTHER"
    if has_uzbekistan and detected_foreign:
        # Determine whether Export or Import by checking arrow/preposition patterns
        # e.g. "Ташкент -> Москва" or "из Ташкента в Москву" -> EXPORT
        # e.g. "Москва -> Ташкент" or "из Москвы в Ташкент" -> IMPORT
        is_export_pattern = bool(re.search(r'(ташкент|узбекистан|самарканд|ферган|андижан|наманган|бухар)\s*(?:[-–—>→]|до|в|ga)\s*(?:росси|москв|казах|алмат|турци|китай|питер)', lower))
        is_import_pattern = bool(re.search(r'(москв|росси|казах|алмат|турци|китай|питер|екатеринбург|краснодар)\s*(?:[-–—>→]|до|в|ga)\s*(?:ташкент|узбекистан|самарканд|ферган|андижан|наманган|бухар)', lower))
        
        if is_export_pattern and not is_import_pattern:
            direction = "ЭКСПОРТ (из Узб)"
        elif is_import_pattern and not is_export_pattern:
            direction = "ИМПОРТ (в Узб)"
        else:
            direction = "МЕЖДУНАРОДНЫЙ (Узбекистан ⇄ Зарубежье)"
    elif has_uzbekistan and len(detected_regions) >= 2:
        direction = "ВНУТРЕННИЙ (по Узбекистану)"
    elif has_uzbekistan:
        direction = "УЗБЕКИСТАН (направление уточняется)"

    # 4. Extract Contact Phone Numbers
    phone_matches = re.findall(r'(?:\+?998[\s\-]?)?(?:\(?\d{2}\)?[\s\-]?)?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}', text)
    valid_phones = []
    for ph in phone_matches:
        digits = re.sub(r'\D', '', ph)
        if len(digits) in (9, 11, 12):
            valid_phones.append(ph.strip())
            
    # Extract @usernames
    usernames = re.findall(r'@[A-Za-z0-9_]{4,32}', text)

    # 5. Extract Truck / Transport Type
    truck_types = []
    truck_keywords = {
        "Тент / Фура": ["тент", "фура", "мега", "сцепка", "штора", "тентли"],
        "Рефрижератор": ["реф", "рефрижератор", "изотерм", "термос", "музлатгич", "ref"],
        "Бортовой / Открытый": ["борт", "открытый", "длинномер", "шаланда", "бортовой"],
        "Автовоз": ["автовоз", "машинавоз"],
        "Трал / Негабарит": ["трал", "негабарит", "площадка"],
        "Зерновоз / Самосвал": ["зерновоз", "самосвал"],
        "Малотоннажный (Газель/Isuzu)": ["газель", "isuzu", "исузу", "портер", "лабо", "соболь", "labo", "sprinter", "спринтер"]
    }
    for t_name, t_kws in truck_keywords.items():
        if any(kw in lower for kw in t_kws):
            truck_types.append(t_name)

    # 6. Extract Weight / Volume
    weight_match = re.search(r'(\d+(?:[.,]\d+)?\s*(?:т|тн|тонн|ton|tn|кг|kg))\b', lower)
    weight = weight_match.group(1) if weight_match else ""

    volume_match = re.search(r'(\d+\s*(?:м3|м³|куб|кубов|m3))\b', lower)
    volume = volume_match.group(1) if volume_match else ""

    return {
        **post,
        "is_uzbekistan_related": has_uzbekistan,
        "direction": direction,
        "regions": detected_regions,
        "foreign": detected_foreign,
        "truck_types": truck_types,
        "weight": weight,
        "volume": volume,
        "phones": list(set(valid_phones))[:3],
        "usernames": list(set(usernames))[:3]
    }

def main():
    print(f"[*] Сканирование 3-х каналов Telegram на грузы для Узбекистана...")
    all_analyzed = []
    channel_stats = {}

    for ch in CHANNELS:
        print(f"\n--- Канал: @{ch} ---")
        posts = fetch_channel_posts(ch, limit_pages=3)
        print(f"  Загружено постов: {len(posts)}")
        
        uz_count = 0
        export_count = 0
        import_count = 0
        domestic_count = 0
        
        for p in posts:
            analyzed = analyze_post(p)
            if analyzed["is_uzbekistan_related"]:
                all_analyzed.append(analyzed)
                uz_count += 1
                if "ЭКСПОРТ" in analyzed["direction"]:
                    export_count += 1
                elif "ИМПОРТ" in analyzed["direction"]:
                    import_count += 1
                elif "ВНУТРЕННИЙ" in analyzed["direction"]:
                    domestic_count += 1
                    
        channel_stats[ch] = {
            "total_fetched": len(posts),
            "uz_related": uz_count,
            "export": export_count,
            "import": import_count,
            "domestic": domestic_count
        }
        print(f"  Связано с Узбекистаном: {uz_count} (Экспорт: {export_count}, Импорт: {import_count}, Внутри: {domestic_count})")

    # Sort posts by datetime descending
    all_analyzed.sort(key=lambda x: x["datetime"], reverse=True)

    # Save to JSON
    output_dir = Path("generated/telegram_monitoring")
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "latest_cargo_uzbekistan.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "channel_stats": channel_stats,
            "total_uz_cargos": len(all_analyzed),
            "cargos": all_analyzed
        }, f, ensure_ascii=False, indent=2)
    print(f"\n[+] Результаты сохранены в: {json_path}")

    # Summary of findings
    print("\n==================== НАЙДЕННЫЕ АКТУАЛЬНЫЕ ГРУЗЫ ====================")
    print(f"Всего заявок по Узбекистану: {len(all_analyzed)}")
    for i, c in enumerate(all_analyzed[:20], 1):
        regs = ", ".join(c["regions"]) if c["regions"] else "Общий Узб"
        frg = ", ".join(c["foreign"]) if c["foreign"] else "-"
        trucks = ", ".join(c["truck_types"]) if c["truck_types"] else "Любой/Не указан"
        contacts = " | ".join(c["phones"] + c["usernames"]) or "В посте"
        first_line = c["text"].split("\n")[0][:90]
        
        print(f"\n#{i} [{c['channel']}] {c['direction']}")
        print(f"  Дата: {c['datetime'][:16]} | Просмотров: {c['views']}")
        print(f"  Регионы: {regs} <--> {frg}")
        print(f"  Транспорт: {trucks} | Вес: {c['weight']} {c['volume']}")
        print(f"  Контакты: {contacts}")
        print(f"  Текст: {first_line}...")
        print(f"  Ссылка: {c['link']}")

if __name__ == "__main__":
    main()
