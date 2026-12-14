# -*- coding: utf-8 -*-
"""
Smart Lead Formatter & Targeted Carrier Router.
Parses an incoming freight lead, formats it cleanly for WhatsApp dispatch,
and selects matching carriers from `carrier_catalog` by region category.
"""

import argparse
import json
import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.config import DEFAULT_DB_PATH
from scripts.create_crm_request import parse_lead_text


def detect_lead_region(lead_text: str) -> str:
    low = (lead_text or "").lower()
    if any(k in low for k in ["китай", "хоргос", "коргас", "шанхай", "урумчи", "циндао", "тяньцзинь", "кашгар", "алашанькоу", "маньчжур", "china"]):
        return "CHINA"
    if any(k in low for k in ["турц", "стамбул", "мерсин", "адана", "текирдаг", "dilovasi", "измир"]):
        return "TURKEY"
    if any(k in low for k in ["герман", "польш", "европ", "нидерланд", "литв", "латви", "борхен", "итали"]):
        return "EUROPE"
    if any(k in low for k in ["москв", "росси", "рф", "казах", "алмат", "минск", "беларус", "бишкек", "душанб"]):
        return "CIS"
    if any(k in low for k in ["андижан", "ферган", "самарканд", "бухар", "наманган", "нукус"]) and "ташкент" in low:
        return "UZBEKISTAN"
    return "INTERNATIONAL_ALL"


def get_matching_carriers(region: str, db_path: Path = DEFAULT_DB_PATH) -> list[dict]:
    if region in ("CHINA", "CIS", "EUROPE", "TURKEY", "UZBEKISTAN"):
        allowed = (region, "INTERNATIONAL_ALL")
    else:
        allowed = ("INTERNATIONAL_ALL",)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    placeholders = ",".join("?" for _ in allowed)
    cur.execute(
        f"""
        SELECT company, contact_name, phone_digits, region_category, services
        FROM carrier_catalog
        WHERE region_category IN ({placeholders})
        ORDER BY region_category, company
        """,
        allowed,
    )
    rows = cur.fetchall()
    conn.close()
    return [
        {
            "company": r[0],
            "contact_name": r[1],
            "phone_digits": r[2],
            "region_category": r[3],
            "services": r[4],
        }
        for r in rows
    ]


def format_lead_for_carriers(lead_text: str) -> str:
    parsed = parse_lead_text(lead_text)
    lines = [
        "Здравствуйте, {name}!",
        "",
        "Меня зовут Абдулхаким, FortisWay Logistics (Ташкент). Нужен расчёт ставки по актуальному грузу:",
        f"• Маршрут: {parsed.get('direction')}",
    ]
    if parsed.get("cargo_name"):
        lines.append(f"• Груз: {parsed['cargo_name']}")
    if parsed.get("weight_tons"):
        lines.append(f"• Вес: {parsed['weight_tons']} т")
    if parsed.get("volume_m3"):
        lines.append(f"• Объём: {parsed['volume_m3']} м³")
    lines.extend([
        "",
        "Подскажите, пожалуйста, вашу ставку, сроки доставки и наличие свободной машины.",
        "С уважением, Абдулхаким (+998 93 555-22-62).",
    ])
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Route a freight lead to matching carriers from catalog.")
    parser.add_argument("--lead", required=True, help="Lead text")
    args = parser.parse_args()
    region = detect_lead_region(args.lead)
    carriers = get_matching_carriers(region)
    msg = format_lead_for_carriers(args.lead)
    print(json.dumps({
        "detected_region": region,
        "matching_carriers_count": len(carriers),
        "matching_carriers": carriers[:10],
        "formatted_message": msg,
    }, ensure_ascii=False, indent=2))
