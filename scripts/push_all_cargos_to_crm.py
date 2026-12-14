# -*- coding: utf-8 -*-
"""
Idempotent bulk ingestion of all FortisWay freight leads (work chat,
cargo_leads, and ati_loads) into MoveWise (CargoFlow) CRM with full metadata
and local SQLite SSOT synchronization.
"""

import argparse
import json
import math
import re
import sqlite3
import sys
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.config import DEFAULT_DB_PATH
from scripts.movewise_client import MoveWiseClient


def ceil_uzs_500k(amount: float, fx_rate: float = 11987.89) -> int:
    """Convert foreign currency amount to UZS and round strictly upward to 500,000 UZS."""
    if not amount or amount <= 0:
        return 0
    raw = amount * fx_rate
    return int(math.ceil(raw / 500_000.0) * 500_000)


def _norm(text: str) -> str:
    return re.sub(r"[^a-zа-яё0-9]+", " ", (text or "").lower()).strip()


def is_duplicate_request(lead: dict, existing_items: list[dict]) -> bool:
    """Return True if lead already exists in MoveWise CRM by ATI ID, direction+cargo, or title."""
    ati_id = (lead.get("ati_id") or "").strip().lower()
    lead_dir = _norm(lead.get("direction", ""))
    lead_title = _norm(lead.get("title", ""))
    lead_cargo = _norm(lead.get("cargo_name", ""))

    for ex in existing_items:
        ex_comment = (ex.get("comment") or "").lower()
        if ati_id and ati_id in ex_comment:
            return True

        ex_title = _norm(ex.get("title", ""))
        ex_dir = _norm(ex.get("direction", ""))
        ex_cargo = _norm(ex.get("cargo_name", ""))

        if lead_title and ex_title and lead_title == ex_title:
            return True
        if lead_dir and ex_dir and lead_dir == ex_dir:
            if not lead_cargo or not ex_cargo or lead_cargo == ex_cargo or lead_cargo in ex_cargo or ex_cargo in lead_cargo:
                return True
        # Overlap check for CF-2026-0007 (Тяньцзинь -> Ташкент / Юкоричирчик)
        if "тяньцзинь" in lead_dir and "тяньцзинь" in ex_dir and "ташкент" in ex_dir:
            return True
        # Overlap check for CF-2026-0002 (Навои -> Искендерун пряжа)
        if "навои" in lead_dir and "искендерун" in lead_dir and "навои" in ex_title and "искендерун" in ex_title:
            return True
    return False


def load_chat_and_db_leads(db_path: Path = DEFAULT_DB_PATH) -> list[dict]:
    """Build normalized lead list from cargo_leads and the forwarded Telegram work chat."""
    leads = [
        {
            "title": "Даньян / Нанкин → Ахангаран / Фибровые барабаны 6.1т (1 авто)",
            "origin": "Даньян / Нанкин (Китай, FCA Danyang Shengjiang)",
            "destination": "Ахангаран (Ташкентская обл., Узбекистан)",
            "direction": "Даньян / Нанкин → Ахангаран",
            "cargo_name": "Фибровые барабаны с ПЭ вкладышами (250 к-тов / 1000 шт., ТН ВЭД 4819100000 / 3923210000)",
            "weight_tons": 6.1,
            "volume_m3": 64.0,
            "vehicle_type": "Тент полуприцеп 13.6м (внутр. высота >= 2.70м)",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "cargo_lead_id": 6,
            "comment": (
                "Запрос 09-197 (Декабрь 2026, FCA Danyang Shengjiang). "
                "Габариты блока: 11.55x2.20x2.55 м, 3 яруса (2550 мм). "
                "Беречь от влаги, сверху не грузить, у двери закрепить ремнями/упором. "
                "Включить экспортную декларацию КНР. Ориентир рынка: $11 500 – $13 000."
            ),
        },
        {
            "title": "Нанкин / Сучжоу / Сюйчжоу → Ахангаран / Фибровые барабаны 4x40'HC",
            "origin": "Нанкин / Сучжоу / Сюйчжоу (Китай)",
            "destination": "Ахангаран (Ташкентская обл., Узбекистан)",
            "direction": "Нанкин / Сучжоу → Ахангаран",
            "cargo_name": "Фибровые барабаны с ПЭ вкладышами (1000 к-тов, 4x40'HC, ТН ВЭД 4819100000 / 3923210000)",
            "weight_tons": 24.4,
            "volume_m3": 256.0,
            "vehicle_type": "4 x 40' HC (строго High Cube, проём двери >= 2580 мм)",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "cargo_lead_id": 7,
            "comment": (
                "Запрос 09-197 (Декабрь 2026, ж/д или мультимодал). "
                "Станции: Suzhou West (30527), Xuzhou Tongshan (16628), Nanjing Yaohua Men (30284). "
                "Обычный 40' не подходит! Включить экспортную декларацию КНР. "
                "Ориентир ж/д: $4 800 – $5 800 за 40'HC ($19 200 – $23 200 за 4 конт.)."
            ),
        },
        {
            "title": "Слуцк (Беларусь) → Ташкент / Сухое молоко",
            "origin": "Слуцк (Беларусь)",
            "destination": "Ташкент (Узбекистан)",
            "direction": "Слуцк → Ташкент",
            "cargo_name": "Сухое молоко (режим 0+/+20°C)",
            "weight_tons": 20.0,
            "volume_m3": 86.0,
            "vehicle_type": "Рефрижератор / изотерм (0..+20°C)",
            "carrier_amount": 6000.0,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": (
                "Из рабочего чата (09.12.2026): груз готов. "
                "Ставка: $6 000 безнал (≈ 72 000 000 сум по курсу ЦБ с округлением вверх до 500к)."
            ),
        },
        {
            "title": "Ташкент → Борхен (Германия) / Бытовая химия (3 авто)",
            "origin": "Ташкент (Узбекистан)",
            "destination": "Борхен (Германия)",
            "direction": "Ташкент → Борхен (Германия)",
            "cargo_name": "Бытовая химия (без ADR, 29-30 паллет)",
            "weight_tons": 22.0,
            "volume_m3": 90.0,
            "vehicle_type": "3 x водонепроницаемый тент или изотерм/реф",
            "carrier_amount": 11000.0,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: требуется 3 водонепроницаемых тента/рефа. В чате озвучен низкий порог перевозчиков $11 000 за авто.",
        },
        {
            "title": "Фергана → Польша / Цветы 10т (2 рефа)",
            "origin": "Фергана (Узбекистан)",
            "destination": "Польша",
            "direction": "Фергана → Польша",
            "cargo_name": "Цветы",
            "weight_tons": 10.0,
            "volume_m3": 86.0,
            "vehicle_type": "2 x Рефрижератор (+2°C)",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: 2 рефа +2°C, оплата наличными. Ориентир ставки: $7 500 – $9 000 (в чате потолок до $11 000).",
        },
        {
            "title": "Самарканд → Гамбург (Германия) / Сухофрукты 20т",
            "origin": "Самарканд (Узбекистан)",
            "destination": "Гамбург (Германия)",
            "direction": "Самарканд → Гамбург",
            "cargo_name": "Сухофрукты",
            "weight_tons": 20.0,
            "volume_m3": 86.0,
            "vehicle_type": "Рефрижератор (без температурного режима)",
            "carrier_amount": 9500.0,
            "carrier_currency": "EUR",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: нетто-ставки перевозчиков €9 500 + пломба и €10 800 (100% предоплата). Клиенту с маржой: €10 000 – €11 300.",
        },
        {
            "title": "Ташкент → Гамбург (Германия) / Сухофрукты 20т",
            "origin": "Ташкент (Узбекистан)",
            "destination": "Гамбург (Германия)",
            "direction": "Ташкент → Гамбург",
            "cargo_name": "Сухофрукты",
            "weight_tons": 20.0,
            "volume_m3": 86.0,
            "vehicle_type": "Рефрижератор (без температурного режима)",
            "carrier_amount": 9500.0,
            "carrier_currency": "EUR",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: нетто-ставки перевозчиков €9 500 + пломба и €10 800 (100% предоплата). Клиенту с маржой: €10 000 – €11 300.",
        },
        {
            "title": "Самарканд → Амстердам (Нидерланды) / Сухофрукты 20т",
            "origin": "Самарканд (Узбекистан)",
            "destination": "Амстердам (Нидерланды)",
            "direction": "Самарканд → Амстердам",
            "cargo_name": "Сухофрукты",
            "weight_tons": 20.0,
            "volume_m3": 86.0,
            "vehicle_type": "Рефрижератор (+8..+10°C)",
            "carrier_amount": 9500.0,
            "carrier_currency": "EUR",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: нетто-ставки перевозчиков €9 500 + пломба и €10 800 (100% предоплата). Клиенту с маржой: €10 000 – €11 300.",
        },
        {
            "title": "Ташкент → Минск / Садовая мебель из ротанга",
            "origin": "Ташкент (Узбекистан)",
            "destination": "Минск (Беларусь)",
            "direction": "Ташкент → Минск",
            "cargo_name": "Садовая мебель из ротанга (3-4 т)",
            "weight_tons": 4.0,
            "volume_m3": 90.0,
            "vehicle_type": "Тент 90 м3, 1 авто",
            "carrier_amount": 3100.0,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: ориентир клиента до $3 100 (≈ 37 500 000 сум).",
        },
        {
            "title": "Андижан (Шахрихан) → Вильнюс (Литва) / Полотенца",
            "origin": "Андижанская обл., Шахриханский р-н, МСГ Бустон, ул. Тошкент-уш йули 37 (171604)",
            "destination": "Вильнюс (Литва, транзит)",
            "direction": "Андижан → Вильнюс",
            "cargo_name": "Полотенца махровые и вафельные (ТН ВЭД 6302600000, 6302910000)",
            "weight_tons": 20.0,
            "volume_m3": 90.0,
            "vehicle_type": "Фура-тент",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: транзитный груз. Ориентир ставки: $6 500 – $7 800.",
        },
        {
            "title": "Ахангаран → Подольск (РФ) / Сухофрукты 21т",
            "origin": "Ахангаран (Ташкентская обл., Узбекистан)",
            "destination": "Подольск (Московская обл., РФ)",
            "direction": "Ахангаран → Подольск",
            "cargo_name": "Сухофрукты",
            "weight_tons": 21.0,
            "volume_m3": 90.0,
            "vehicle_type": "Тент",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: груз готов, оплата перечислением (безнал). Ориентир ставки: $4 000 – $4 800.",
        },
        {
            "title": "Шымкент (КЗ) → Чирчик / Алюминиевые столбы (3 фуры)",
            "origin": "Шымкент (Казахстан)",
            "destination": "Чирчик (Ташкентская обл., Узбекистан)",
            "direction": "Шымкент → Чирчик",
            "cargo_name": "Алюминиевые столбы (навалом)",
            "weight_tons": 22.0,
            "volume_m3": 86.0,
            "vehicle_type": "3 x фуры",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: погрузка навалом (укладка друг на друга), 22 т брутто на каждую из 3 фур. Ориентир: $600 – $850 за фуру.",
        },
        {
            "title": "Ташкент → Текирдаг (Турция) / Кабель 22т",
            "origin": "Ташкент (Узбекистан)",
            "destination": "Текирдаг (Турция)",
            "direction": "Ташкент → Текирдаг",
            "cargo_name": "Кабель",
            "weight_tons": 22.0,
            "volume_m3": 86.0,
            "vehicle_type": "1 тент",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": "Заказчик (чат)",
            "carrier_contact_phone": "+998977482979",
            "comment": "Растаможка Текирдаг, оплата перечислением (безнал). Ориентир ставки: $4 600 – $5 300.",
        },
        {
            "title": "Ташкент → Германия / Текстиль 22т",
            "origin": "Ташкент (Узбекистан)",
            "destination": "Германия",
            "direction": "Ташкент → Германия",
            "cargo_name": "Текстиль",
            "weight_tons": 22.0,
            "volume_m3": 90.0,
            "vehicle_type": "Тент",
            "carrier_amount": 8000.0,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Из рабочего чата: $8 000, 50% аванс (≈ 96 000 000 сум).",
        },
        {
            "title": "EXW Наманган → Минск / Постельное бельё (3 поддона)",
            "origin": "Наманган (Узбекистан, EXW)",
            "destination": "Минск (Беларусь)",
            "direction": "Наманган → Минск",
            "cargo_name": "Комплекты постельного белья 100% хлопок (ТН ВЭД 6302310009)",
            "weight_tons": 2.48,
            "volume_m3": 10.44,
            "vehicle_type": "Догруз / тент (3 поддона 1.23x1.23x2.3 м)",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Сертификат СТ-1 предоставляется поставщиком. Ориентир догруза: $1 200 – $1 600.",
        },
        {
            "title": "Ташкент (Сергели) → Москва (Химки) / Почта 6-8т",
            "origin": "Ташкент, Сергели (затаможка Северный вокзал, выезд Яллама)",
            "destination": "Химки (Московская обл., РФ)",
            "direction": "Ташкент → Москва (Химки)",
            "cargo_name": "Почта (6-8 тонн)",
            "weight_tons": 8.0,
            "volume_m3": 60.0,
            "vehicle_type": "Рефрижератор",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Выгрузка и растаможка в одном месте в г. Химки. Ориентир: $2 800 – $3 500 (догруз) / $4 200 – $4 800 (целая).",
        },
        {
            "title": "Хоргос → Ташкент / Генгруз 18-22т (3 авто)",
            "origin": "Хоргос (Китай)",
            "destination": "Ташкент (Узбекистан)",
            "direction": "Хоргос → Ташкент (3 авто)",
            "cargo_name": "Генеральные грузы (18-22 т)",
            "weight_tons": 22.0,
            "volume_m3": 105.0,
            "vehicle_type": "3 x тент 92-96-105 м3",
            "carrier_amount": 6800.0,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "cargo_lead_id": 3,
            "comment": "Таргет клиента: $6 800. Предложено клиенту с маржой $300: $8 500 (≈ 102 000 000 сум).",
        },
        {
            "title": "Хоргос → Ташкент / Тяжеловес 28т (6 осей)",
            "origin": "Хоргос (Китай)",
            "destination": "Ташкент (Узбекистан)",
            "direction": "Хоргос → Ташкент (28т)",
            "cargo_name": "Тяжеловесный груз (28 тонн)",
            "weight_tons": 28.0,
            "volume_m3": 105.0,
            "vehicle_type": "Спецтранспорт 6 осей, 105 м3",
            "carrier_amount": 8000.0,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "cargo_lead_id": 4,
            "comment": "Таргет клиента: $8 000. Предложено клиенту с маржой $300: $9 200 (≈ 110 500 000 сум).",
        },
        {
            "title": "Ташкент → Хайротон (нейтралка) / Зерно (50 авто)",
            "origin": "Ташкент (Узбекистан)",
            "destination": "Хайротон (граница Афганистана, нейтралка)",
            "direction": "Ташкент → Хайротон",
            "cargo_name": "Зерно (партия 50 машин)",
            "weight_tons": 22.0,
            "volume_m3": 86.0,
            "vehicle_type": "Зерновоз / герметичная термо-фура",
            "carrier_amount": 650.0,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Таргет клиента: $620 – $650 за рейс (16.5 млн сум).",
        },
        {
            "title": "Ташкент → Баку / Изоляция до 6т",
            "origin": "Ташкент (Узбекистан)",
            "destination": "Баку (Азербайджан)",
            "direction": "Ташкент → Баку",
            "cargo_name": "Изоляция",
            "weight_tons": 6.0,
            "volume_m3": 120.0,
            "vehicle_type": "Паравоз",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "cargo_lead_id": 1,
            "comment": "Груз готов, оплата наличными в среду.",
        },
        {
            "title": "Ташкент → Челябинск / Изоляция до 6т (120 м3)",
            "origin": "Ташкент (Узбекистан)",
            "destination": "Челябинск (РФ)",
            "direction": "Ташкент → Челябинск",
            "cargo_name": "Изоляция",
            "weight_tons": 6.0,
            "volume_m3": 120.0,
            "vehicle_type": "Паравоз",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "cargo_lead_id": 2,
            "comment": "Груз готов, растаможка Екатеринбург.",
        },
        {
            "title": "Турция (Мерсин/Измир/Адана/Хатай/Бурса) → РФ / Цитрусы (реф)",
            "origin": "Мерсин / Измир / Адана / Хатай / Бурса (Турция)",
            "destination": "Краснодар / Москва / СПб / Екатеринбург / Новосибирск (РФ)",
            "direction": "Турция → РФ (Цитрусы)",
            "cargo_name": "Цитрусы (1-2 авто в неделю на маршрут)",
            "weight_tons": 21.0,
            "volume_m3": 86.0,
            "vehicle_type": "Рефрижератор",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Регулярная загрузка 1-2 авто/нед. Ориентиры: Краснодар $3 200–4 000; Москва/СПб $4 800–5 800; Екб/Нск $6 500–8 200.",
        },
    ]
    return leads


def load_ati_leads(db_path: Path = DEFAULT_DB_PATH) -> list[dict]:
    """Load all ati_loads from SQLite plus the 4 archived 26.11 ATI leads."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM ati_loads ORDER BY id ASC").fetchall()
    conn.close()

    leads = []
    for r in rows:
        direction = f"{r['from_location']} → {r['to_location']}"
        title = f"{r['from_location']} → {r['to_location']} / {r['cargo_name']} {r['weight_t']}т"
        comment = (
            f"Источник: ATI.SU ({r['category']}, {r['direction']})\n"
            f"Расстояние: {r['distance_km']} км | Транспорт: {r['truck_type']} ({r['trucks_count']} авто)\n"
            f"Темп. режим: {r['temp_regime'] or 'нет'} | ТН ВЭД: {r['tnved_code']}\n"
            f"Погрузка: {r['loading_date']} | Ставка: {r['rate_info']} | Оплата: {r['payment_terms']}\n"
            f"Документы: {r['documents_req']}\n"
            f"ATI ID: {r['ati_id']} | Ссылка: {r['ati_url']}"
        )
        leads.append(
            {
                "title": title[:180],
                "origin": r["from_location"],
                "destination": r["to_location"],
                "direction": direction,
                "cargo_name": f"{r['cargo_name']} (ТН ВЭД {r['tnved_code']})",
                "weight_tons": float(r["weight_t"] or 20.0),
                "volume_m3": float(r["volume_m3"] or 0.0),
                "vehicle_type": r["truck_type"],
                "carrier_amount": None,
                "carrier_currency": "USD",
                "carrier_contact_name": None,
                "carrier_contact_phone": None,
                "ati_id": r["ati_id"],
                "comment": comment,
            }
        )

    # 4 archived ATI.SU leads from 26.11.2026 (not in current ati_loads 10-day window)
    archived_26 = [
        {
            "title": "Стамбул (Турция) → Ташкент / Мармелад 22т",
            "origin": "Стамбул (Турция)",
            "destination": "Ташкент (Узбекистан)",
            "direction": "Стамбул → Ташкент",
            "cargo_name": "Мармелад (ТН ВЭД 2007 / 1704)",
            "weight_tons": 22.0,
            "volume_m3": 86.0,
            "vehicle_type": "Фура-реф",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Архив ATI.SU (26.11.2026): 22 т / 86 м3, 1 фура-реф. Ориентир ставки: $7 800 – $9 200.",
        },
        {
            "title": "Бурса (Турция) → Ташкент / Кетчуп 21.7т",
            "origin": "Бурса (Турция)",
            "destination": "Ташкент (Узбекистан)",
            "direction": "Бурса → Ташкент (Кетчуп)",
            "cargo_name": "Кетчуп (ТН ВЭД 2103 20)",
            "weight_tons": 21.7,
            "volume_m3": 82.0,
            "vehicle_type": "Фура-тент / фура-реф / изотерм",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Архив ATI.SU (26.11.2026): 21.7 т / 82 м3. Ориентир ставки: $6 500 – $7 800.",
        },
        {
            "title": "Самарканд → Измир (Турция) / Фрукты 22т",
            "origin": "Самарканд (Узбекистан)",
            "destination": "Измир (Турция)",
            "direction": "Самарканд → Измир",
            "cargo_name": "Фрукты (ТН ВЭД 0808 / 0810)",
            "weight_tons": 22.0,
            "volume_m3": 86.0,
            "vehicle_type": "Фура-тент",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Архив ATI.SU (26.11.2026): 22 т, 1 фура-тент. Ориентир ставки: $4 500 – $5 200.",
        },
        {
            "title": "Измир (Турция) → Ташкент / Хашбраун 18т",
            "origin": "Измир (Турция)",
            "destination": "Ташкент (Узбекистан)",
            "direction": "Измир → Ташкент",
            "cargo_name": "Хашбраун (ТН ВЭД 2004 10)",
            "weight_tons": 18.0,
            "volume_m3": 82.0,
            "vehicle_type": "Фура-реф (-18..-20°C)",
            "carrier_amount": None,
            "carrier_currency": "USD",
            "carrier_contact_name": None,
            "carrier_contact_phone": None,
            "comment": "Архив ATI.SU (26.11.2026): 18 т, фура-реф (-18..-20°C). Ориентир ставки: $7 800 – $9 200.",
        },
    ]
    return leads + archived_26


def push_leads(
    scope: str = "all",
    dry_run: bool = False,
    limit: Optional[int] = None,
    db_path: Path = DEFAULT_DB_PATH,
) -> dict:
    """Push selected leads to MoveWise CRM and sync CF-2026-XXXX back to fortisway.db."""
    crm = MoveWiseClient()
    me = crm.get_me()
    if not me.get("ok"):
        return {"ok": False, "error": f"CRM Auth Error: {me}"}

    responsible_id = me["data"].get("id")
    existing_resp = crm.list_requests(limit=200)
    existing_items = existing_resp.get("data", {}).get("items", []) if existing_resp.get("ok") else []

    candidates: list[dict] = []
    if scope in ("chat", "all"):
        candidates.extend(load_chat_and_db_leads(db_path))
    if scope in ("ati", "all"):
        candidates.extend(load_ati_leads(db_path))

    if limit is not None and limit > 0:
        candidates = candidates[:limit]

    created, skipped, errors = [], [], []
    conn = sqlite3.connect(db_path) if not dry_run else None

    for lead in candidates:
        if is_duplicate_request(lead, existing_items):
            skipped.append(lead["title"])
            continue

        if dry_run:
            created.append({"number": "DRY-RUN", "title": lead["title"]})
            existing_items.append(lead)
            continue

        cr = crm.create_request(title=lead["title"])
        if not cr.get("ok"):
            errors.append({"title": lead["title"], "error": cr})
            continue

        req_id = cr["data"]["id"]
        req_num = cr["data"].get("number") or req_id

        crm.set_route(
            req_id,
            [
                {"kind": "loading", "address": lead["origin"]},
                {"kind": "unloading", "address": lead["destination"]},
            ],
        )

        patch_payload = {
            "title": lead["title"],
            "direction": lead["direction"],
            "cargo_name": lead["cargo_name"],
            "weight_tons": lead["weight_tons"],
            "responsible_user_id": responsible_id,
            "priority": "normal",
            "comment": lead["comment"],
        }
        if lead.get("carrier_amount") is not None:
            patch_payload["carrier_amount"] = lead["carrier_amount"]
            patch_payload["carrier_currency"] = lead.get("carrier_currency") or "USD"
        if lead.get("carrier_contact_name"):
            patch_payload["carrier_contact_name"] = lead["carrier_contact_name"]
        if lead.get("carrier_contact_phone"):
            patch_payload["carrier_contact_phone"] = lead["carrier_contact_phone"]

        pr = crm.update_request(req_id, patch_payload)
        url = f"https://app.movewise.ru/requests/{req_id}"
        created.append({"number": req_num, "title": lead["title"], "url": url, "patch_ok": pr.get("ok")})
        existing_items.append({"number": req_num, **lead})

        if conn is not None:
            cur = conn.cursor()
            if lead.get("cargo_lead_id"):
                cur.execute(
                    "UPDATE cargo_leads SET notes = COALESCE(notes, '') || ? WHERE id = ? AND COALESCE(notes, '') NOT LIKE ?",
                    (f" | CargoFlow: {req_num}", lead["cargo_lead_id"], f"%{req_num}%"),
                )
            cur.execute(
                """
                INSERT INTO tariffs_routes (route_name, rate, currency, vat_percent, rate_with_vat, rate_with_discount_5pct, cargo_type, vehicle_type, transit_days, conditions, source_doc)
                VALUES (?, ?, ?, 0.0, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    lead["direction"],
                    lead.get("carrier_amount"),
                    lead.get("carrier_currency") or "USD",
                    lead.get("carrier_amount"),
                    lead.get("carrier_amount"),
                    f"{lead['cargo_name']} ({lead['weight_tons']} т)",
                    lead.get("vehicle_type") or "",
                    "уточняется",
                    lead["comment"],
                    f"MoveWise CRM {req_num}",
                ),
            )
            conn.commit()

    if conn is not None:
        conn.close()

    return {
        "ok": len(errors) == 0,
        "dry_run": dry_run,
        "scope": scope,
        "created_count": len(created),
        "skipped_count": len(skipped),
        "error_count": len(errors),
        "created": created,
        "skipped": skipped,
        "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser(description="Bulk push FortisWay cargo leads to MoveWise CRM")
    parser.add_argument("--scope", choices=["chat", "ati", "all"], default="all")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    res = push_leads(scope=args.scope, dry_run=args.dry_run, limit=args.limit)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Scope: {res.get('scope')} | dry_run={res.get('dry_run')}")
        print(f"Created: {res.get('created_count')} | Skipped: {res.get('skipped_count')} | Errors: {res.get('error_count')}")
        for c_item in res.get("created", []):
            print(f"  + {c_item['number']} | {c_item['title']}")
        for s_item in res.get("skipped", []):
            print(f"  = [SKIP] {s_item}")
        for e_item in res.get("errors", []):
            print(f"  ! [ERR] {e_item['title']}: {e_item['error']}")
    sys.exit(0 if res.get("ok") else 1)


if __name__ == "__main__":
    main()
