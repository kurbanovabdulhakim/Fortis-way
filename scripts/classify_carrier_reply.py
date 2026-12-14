# -*- coding: utf-8 -*-
"""
Classifies carrier WhatsApp replies into 6 strict categories:
- UZBEKISTAN (only domestic Uzbekistan)
- CHINA (only China routes)
- CIS (only CIS / Russia / Kazakhstan / Belarus)
- EUROPE (only Europe routes)
- TURKEY (only Turkey routes)
- INTERNATIONAL_ALL (all international / multi-region: CIS + China + Europe + Turkey, etc.)
Updates `carrier_catalog` in db/fortisway.db.
"""

import argparse
import re
import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.config import DEFAULT_DB_PATH


def classify_carrier_reply(text: str) -> dict:
    low = (text or "").lower()

    has_china = any(k in low for k in ["китай", "china", "хоргос", "урумчи", "шанхай", "гуанчжоу", "пекин"])
    has_cis = any(k in low for k in ["снг", "росси", "рф", "москв", "казахстан", "беларус", "кыргыз", "таджик"])
    has_europe = any(k in low for k in ["европ", "германи", "польш", "нидерланд", "литв", "латви", "итали", "франц", "ес"])
    has_turkey = any(k in low for k in ["турци", "стамбул", "мерсин", "адана", "измир", "dilovasi", "текирдаг"])
    has_intl = any(k in low for k in ["международ", "все направ", "везде", "по всему миру", "любые страны"])
    has_uz = any(k in low for k in ["узбекистан", "ташкент", "по городу", "по республике", "внутри руз", "местн"])

    active_regions = sum([has_china, has_cis, has_europe, has_turkey])

    # Determine category
    if has_intl or active_regions >= 2:
        category = "INTERNATIONAL_ALL"
    elif has_china:
        category = "CHINA"
    elif has_cis:
        category = "CIS"
    elif has_europe:
        category = "EUROPE"
    elif has_turkey:
        category = "TURKEY"
    elif has_uz:
        category = "UZBEKISTAN"
    else:
        category = "UNCLASSIFIED"

    # Extract service/vehicle types mentioned
    services = []
    for label, stems in [
        ("Тент", ["тент", "штор", "фура"]),
        ("Рефрижератор", ["реф", "термо", "изотерм"]),
        ("Контейнер", ["контейнер", "40hc", "20dc", "кп"]),
        ("Ж/Д", ["ж/д", "жд", "вагон", "платформ"]),
        ("Сборные/Догруз", ["сборн", "догруз", "консолид", "ltl"]),
        ("Трал/Негабарит", ["трал", "негабарит", "мега"]),
        ("Зерновоз/Самосвал", ["зерновоз", "самосвал"]),
    ]:
        if any(s in low for s in stems):
            services.append(label)

    return {
        "region_category": category,
        "services": ", ".join(services),
    }


def update_carrier_in_db(phone_digits: str, reply_text: str, db_path: Path = DEFAULT_DB_PATH) -> dict:
    digits = re.sub(r"\D", "", phone_digits or "")
    if len(digits) == 9:
        digits = "998" + digits
    parsed = classify_carrier_reply(reply_text)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE carrier_catalog
        SET region_category = ?, services = ?, whatsapp_status = 'qualified',
            notes = ?, updated_at = datetime('now', 'localtime')
        WHERE phone_digits = ?
        """,
        (parsed["region_category"], parsed["services"], reply_text[:500], digits),
    )
    updated = cur.rowcount
    conn.commit()
    conn.close()
    return {"phone_digits": digits, "updated": updated, **parsed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Classify a carrier reply and update carrier_catalog.")
    parser.add_argument("--phone", required=True, help="Carrier phone number")
    parser.add_argument("--reply", required=True, help="Carrier reply text")
    args = parser.parse_args()
    print(update_carrier_in_db(args.phone, args.reply))
