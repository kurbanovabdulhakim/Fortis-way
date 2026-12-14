# -*- coding: utf-8 -*-
"""
Creates the 5 China -> Uzbekistan leads in MoveWise (CargoFlow) CRM
with supplier quotes from Zark Chen and Ethan, and syncs to db/fortisway.db.
"""

import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.config import DEFAULT_DB_PATH
from scripts.movewise_client import MoveWiseClient

CHINA_5_LEADS = [
    {
        "title": "Алашанькоу → Бухара / ТНП 20т",
        "origin": "Алашанькоу (Синьцзян, Китай)",
        "destination": "Бухара (Узбекистан)",
        "direction": "Алашанькоу → Бухара",
        "cargo_name": "ТНП (генеральный груз)",
        "weight_tons": 20.0,
        "carrier_amount": 10350.0,
        "carrier_currency": "USD",
        "carrier_contact_name": "Zark Chen",
        "carrier_contact_phone": "+86 13682644426",
        "transit_days": "12-14 дней",
        "comment": (
            "Ставки поставщиков (26.11.2026):\n"
            "• Zark Chen (+86 13682644426, 13682644426@163.com): $10 350 / 13.6м тент, транзит 12-14 дней. "
            "Включено: забор до Алашанькоу, перегруз, хранение 15 дней, декларация, эл. пломбы. Свободное время 2 дня (далее $200/сутки).\n"
            "• Ethan (ethan2836380@gmail.com): $10 100 / 92 м3 22т (указал Хоргос вместо Алашанькоу), либо LTL в Ташкент 650-750 CNY/м3."
        ),
    },
    {
        "title": "Циндао → Бухара / Химия ADR 23т",
        "origin": "Циндао (Шаньдун, Китай)",
        "destination": "Бухара (Узбекистан)",
        "direction": "Циндао → Бухара",
        "cargo_name": "Хим. продукты опасные (ADR)",
        "weight_tons": 23.0,
        "carrier_amount": 15700.0,
        "carrier_currency": "USD",
        "carrier_contact_name": "Zark Chen",
        "carrier_contact_phone": "+86 13682644426",
        "transit_days": "15-20 дней",
        "comment": (
            "Ставки поставщиков (26.11.2026):\n"
            "• Zark Chen (+86 13682644426): $15 700 / 13.6м ADR тент (через Алашанькоу, растаможка в Бухаре), транзит 15-20 дней. "
            "Свободное время 2 дня (далее $200/сутки), без учета банковской комиссии.\n"
            "• Ethan (ethan2836380@gmail.com): ставку еще не дал — запросил точное описание груза и сертификаты (MSDS)."
        ),
    },
    {
        "title": "Алашанькоу → Кунград / Дизель-генератор 30т",
        "origin": "Алашанькоу (Синьцзян, Китай)",
        "destination": "Кунград (Каракалпакстан, Узбекистан)",
        "direction": "Алашанькоу → Кунград",
        "cargo_name": "Дизель-генератор (негабарит)",
        "weight_tons": 30.0,
        "carrier_amount": None,
        "carrier_currency": None,
        "carrier_contact_name": "Zark Chen / Ethan",
        "carrier_contact_phone": "+86 13682644426",
        "transit_days": "уточняется",
        "comment": (
            "Статус по поставщикам (26.11.2026):\n"
            "• Zark Chen (+86 13682644426): запросил точные габариты (ДхШхВ) и вес для расчета негабарита.\n"
            "• Ethan (ethan2836380@gmail.com): также запросил габариты генератора."
        ),
    },
    {
        "title": "Хоргос → Бухара / Оборудование и запчасти 23т",
        "origin": "Хоргос (Синьцзян, Китай)",
        "destination": "Бухара (Узбекистан)",
        "direction": "Хоргос → Бухара",
        "cargo_name": "Оборудование и запчасти",
        "weight_tons": 23.0,
        "carrier_amount": 11900.0,
        "carrier_currency": "USD",
        "carrier_contact_name": "Zark Chen",
        "carrier_contact_phone": "+86 13682644426",
        "transit_days": "12-14 дней",
        "comment": (
            "Ставки поставщиков (26.11.2026):\n"
            "• Zark Chen (+86 13682644426): $11 900 / 13.6м тент 23т, транзит 12-14 дней. "
            "Включено: перегруз, хранение 15 дней, декларация, эл. пломбы. Простой сверх 2 дней — $200/сутки.\n"
            "• Ethan (ethan2836380@gmail.com): запросил габариты оборудования."
        ),
    },
    {
        "title": "Тяньцзинь → Ташкент (Юкоричирчик) / ТНП 20т",
        "origin": "Тяньцзинь (Китай)",
        "destination": "Ташкентская обл., Юкоричирчикский р-н (Узбекистан)",
        "direction": "Тяньцзинь → Ташкент",
        "cargo_name": "ТНП (генеральный груз)",
        "weight_tons": 20.0,
        "carrier_amount": 12300.0,
        "carrier_currency": "USD",
        "carrier_contact_name": "Ethan",
        "carrier_contact_phone": "ethan2836380@gmail.com",
        "transit_days": "15-20 дней",
        "comment": (
            "Ставки поставщиков (26.11.2026):\n"
            "• Ethan (ethan2836380@gmail.com): $12 300 до Ташкента (фура 92 м3, 22 т, 5 осей), либо LTL 650-750 CNY/м3.\n"
            "• Zark Chen (+86 13682644426): дал ориентир $11 850 до Бухары (13.6м тент, через Алашанькоу, транзит 15-20 дней)."
        ),
    },
]


def main():
    crm = MoveWiseClient()
    me = crm.get_me()
    if not me.get("ok"):
        print("CRM Auth Error:", me)
        sys.exit(1)

    responsible_id = me["data"].get("id")
    existing = crm.list_requests(limit=50)
    existing_dirs = {
        (it.get("direction") or "").strip().lower()
        for it in (existing.get("data", {}).get("items", []) if existing.get("ok") else [])
    }

    conn = sqlite3.connect(DEFAULT_DB_PATH)
    cur = conn.cursor()

    created_summary = []
    for lead in CHINA_5_LEADS:
        if lead["direction"].lower() in existing_dirs:
            print(f"[SKIP] Already exists in CRM: {lead['direction']}")
            continue

        cr = crm.create_request(title=lead["title"])
        if not cr.get("ok"):
            print(f"[ERR] Failed creating {lead['title']}: {cr}")
            continue

        req_id = cr["data"]["id"]
        req_num = cr["data"].get("number") or req_id

        # Set route points
        crm.set_route(
            req_id,
            [
                {"kind": "loading", "address": lead["origin"]},
                {"kind": "unloading", "address": lead["destination"]},
            ],
        )

        # Patch full fields + carrier quote
        patch_payload = {
            "title": lead["title"],
            "direction": lead["direction"],
            "cargo_name": lead["cargo_name"],
            "weight_tons": lead["weight_tons"],
            "carrier_amount": lead["carrier_amount"],
            "carrier_currency": lead["carrier_currency"],
            "carrier_contact_name": lead["carrier_contact_name"],
            "carrier_contact_phone": lead["carrier_contact_phone"],
            "responsible_user_id": responsible_id,
            "priority": "normal",
            "comment": lead["comment"],
        }
        pr = crm.update_request(req_id, patch_payload)
        url = f"https://app.movewise.ru/requests/{req_id}"
        print(f"[OK] {req_num} | {lead['title']} | carrier_amount={lead['carrier_amount']} | {url} | patch_ok={pr.get('ok')}")
        created_summary.append((req_num, lead["title"], lead["carrier_amount"], url))

        # Sync into local db/fortisway.db (tariffs_routes)
        cur.execute(
            """
            INSERT INTO tariffs_routes (route_name, rate, currency, vat_percent, rate_with_vat, rate_with_discount_5pct, cargo_type, vehicle_type, transit_days, conditions, source_doc)
            VALUES (?, ?, ?, 0.0, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                lead["direction"],
                lead["carrier_amount"],
                lead["carrier_currency"] or "USD",
                lead["carrier_amount"],
                lead["carrier_amount"],
                f"{lead['cargo_name']} ({lead['weight_tons']} т)",
                "Тент 13.6м / 92 м3",
                lead["transit_days"],
                lead["comment"],
                f"MoveWise CRM {req_num}",
            ),
        )

    conn.commit()
    conn.close()
    print(f"\nDone! Created {len(created_summary)} requests in MoveWise CRM.")


if __name__ == "__main__":
    main()
