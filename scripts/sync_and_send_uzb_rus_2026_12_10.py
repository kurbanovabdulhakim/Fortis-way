# -*- coding: utf-8 -*-
"""
Idempotent script to save 7 selected UZB -> RUS loads (2026-12-10) into fortisway.db,
refresh web/ati_data.json and web/catalog.{json,js}, and dispatch formatted leads to Telegram.
"""

import html
import json
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.config import get_bot_config
from scripts.library_storage import LibraryStorage
from scripts.telegram_client import TelegramClient

DB_PATH = ROOT_DIR / "db" / "fortisway.db"
ATI_DATA_PATH = ROOT_DIR / "web" / "ati_data.json"
ADMIN_UID = 8930092703

NEW_LOADS = [
    {
        "ati_id": "2e61ef7c-1f29-4291-8345-21cdcf5713e7",
        "category": "Россия",
        "direction": "Экспорт (из РУз)",
        "from_location": "Ташкент",
        "to_location": "Иваново (Россия)",
        "distance_km": 3364,
        "cargo_name": "Текстиль (пачки)",
        "weight_t": 20,
        "volume_m3": 86,
        "truck_type": "закр.+терм. (возм. догруз)",
        "trucks_count": 1,
        "temp_regime": "",
        "tnved_code": "Кода пока нет",
        "documents_req": "Дополнительных документов не требуется",
        "loading_date": "2026-12-10 — 2026-12-16",
        "added_at": "2026-12-09 14:43",
        "days_on_site": 1.0,
        "days_remaining_10d": 9.0,
        "rate_info": "Скрыто (требуется вход на ATI)",
        "payment_terms": "По договорённости",
        "is_direct": 0,
        "ati_url": "https://loads.ati.su/loadinfo/2e61ef7c-1f29-4291-8345-21cdcf5713e7",
        "is_selected": 1,
    },
    {
        "ati_id": "4bf21436-ffc7-45b9-854a-9b7726eee7f1",
        "category": "Россия",
        "direction": "Экспорт (из РУз)",
        "from_location": "Ташкент",
        "to_location": "Москва (Крешкино, Россия)",
        "distance_km": 3415,
        "cargo_name": "Стройматериалы",
        "weight_t": 22,
        "volume_m3": 96,
        "truck_type": "фура-тент",
        "trucks_count": 1,
        "temp_regime": "",
        "tnved_code": "Кода пока нет",
        "documents_req": "Дополнительных документов не требуется",
        "loading_date": "2026-12-10",
        "added_at": "2026-12-10 13:51",
        "days_on_site": 0.1,
        "days_remaining_10d": 9.9,
        "rate_info": "Скрыто (требуется вход на ATI)",
        "payment_terms": "По договорённости",
        "is_direct": 0,
        "ati_url": "https://loads.ati.su/loadinfo/4bf21436-ffc7-45b9-854a-9b7726eee7f1",
        "is_selected": 1,
    },
    {
        "ati_id": "95eff184-89d0-4cc8-b30d-56b91ff621a7",
        "category": "Россия",
        "direction": "Экспорт (из РУз)",
        "from_location": "Ташкент",
        "to_location": "Растовка д. (Московская обл., Россия)",
        "distance_km": 3508,
        "cargo_name": "Оборудование и запчасти",
        "weight_t": 22,
        "volume_m3": None,
        "truck_type": "шаланда",
        "trucks_count": 1,
        "temp_regime": "",
        "tnved_code": "Кода пока нет",
        "documents_req": "Дополнительных документов не требуется",
        "loading_date": "2026-12-10",
        "added_at": "2026-12-09",
        "days_on_site": 1.0,
        "days_remaining_10d": 9.0,
        "rate_info": "Скрыто (требуется вход на ATI)",
        "payment_terms": "По договорённости",
        "is_direct": 0,
        "ati_url": "https://loads.ati.su/loadinfo/95eff184-89d0-4cc8-b30d-56b91ff621a7",
        "is_selected": 1,
    },
    {
        "ati_id": "fdd82a19-ca19-4ccc-b151-2418a93f972d",
        "category": "Россия",
        "direction": "Экспорт (из РУз)",
        "from_location": "Хорезм с. (Ханкинский р-н)",
        "to_location": "Малышево д. (Раменский г.о., МО, Россия)",
        "distance_km": 2737,
        "cargo_name": "Соль (биг-бэги, 23 шт.)",
        "weight_t": 23,
        "volume_m3": 23,
        "truck_type": "тентованный контейнер",
        "trucks_count": 1,
        "temp_regime": "",
        "tnved_code": "Кода пока нет",
        "documents_req": "Дополнительных документов не требуется",
        "loading_date": "2026-12-10 — 2026-12-20",
        "added_at": "2026-12-09 14:02",
        "days_on_site": 1.0,
        "days_remaining_10d": 9.0,
        "rate_info": "Скрыто (требуется вход на ATI)",
        "payment_terms": "По договорённости",
        "is_direct": 0,
        "ati_url": "https://loads.ati.su/loadinfo/fdd82a19-ca19-4ccc-b151-2418a93f972d",
        "is_selected": 1,
    },
    {
        "ati_id": "69d71523-116f-4a41-934d-df806bb07f70",
        "category": "Россия",
        "direction": "Экспорт (из РУз)",
        "from_location": "Ташкент",
        "to_location": "Киржач (Владимирская обл., Россия)",
        "distance_km": 3333,
        "cargo_name": "ТНП на паллетах",
        "weight_t": 21,
        "volume_m3": None,
        "truck_type": "фура-тент",
        "trucks_count": 1,
        "temp_regime": "",
        "tnved_code": "Кода пока нет",
        "documents_req": "Дополнительных документов не требуется",
        "loading_date": "2026-12-14 — 2026-12-15",
        "added_at": "2026-12-10 12:11",
        "days_on_site": 0.2,
        "days_remaining_10d": 9.8,
        "rate_info": "Скрыто (требуется вход на ATI)",
        "payment_terms": "По договорённости",
        "is_direct": 0,
        "ati_url": "https://loads.ati.su/loadinfo/69d71523-116f-4a41-934d-df806bb07f70",
        "is_selected": 1,
    },
    {
        "ati_id": "d943fddd-2976-43d3-b936-82c577b5b16c",
        "category": "Россия",
        "direction": "Экспорт (из РУз)",
        "from_location": "Ташкент",
        "to_location": "Киржач (Владимирская обл., Россия)",
        "distance_km": 3333,
        "cargo_name": "Трубы медные",
        "weight_t": 22,
        "volume_m3": None,
        "truck_type": "фура-тент",
        "trucks_count": 1,
        "temp_regime": "",
        "tnved_code": "Кода пока нет",
        "documents_req": "Дополнительных документов не требуется",
        "loading_date": "2026-12-14",
        "added_at": "2026-12-10 12:07",
        "days_on_site": 0.2,
        "days_remaining_10d": 9.8,
        "rate_info": "Скрыто (требуется вход на ATI)",
        "payment_terms": "По договорённости",
        "is_direct": 0,
        "ati_url": "https://loads.ati.su/loadinfo/d943fddd-2976-43d3-b936-82c577b5b16c",
        "is_selected": 1,
    },
    {
        "ati_id": "52a77479-8138-4d06-a4ac-fed4dcb5c427",
        "category": "Россия",
        "direction": "Экспорт (из РУз)",
        "from_location": "Ургенч",
        "to_location": "Белгород (Россия)",
        "distance_km": 2690,
        "cargo_name": "Стройматериалы",
        "weight_t": 20,
        "volume_m3": None,
        "truck_type": "фура-тент (бок. загр./выгр.)",
        "trucks_count": 1,
        "temp_regime": "",
        "tnved_code": "Кода пока нет",
        "documents_req": "Дополнительных документов не требуется",
        "loading_date": "2026-12-07 — 2026-12-16",
        "added_at": "2026-12-07",
        "days_on_site": 3.0,
        "days_remaining_10d": 7.0,
        "rate_info": "Скрыто (требуется вход на ATI)",
        "payment_terms": "По договорённости",
        "is_direct": 0,
        "ati_url": "https://loads.ati.su/loadinfo/52a77479-8138-4d06-a4ac-fed4dcb5c427",
        "is_selected": 1,
    },
]


def format_lead(x: dict) -> str:
    e = html.escape
    vol = f"{x['volume_m3']} м3" if x.get("volume_m3") else "не указан"
    temp = f" ({x['temp_regime']})" if x.get("temp_regime") else ""
    tnved = x.get("tnved_code") or "Кода пока нет"
    docs = x.get("documents_req") or "Дополнительных документов не требуется"

    return "\n".join([
        f"<b>Маршрут:</b> {e(x['from_location'])} — {e(x['to_location'])}",
        f"<b>Груз:</b> {e(x['cargo_name'])}",
        f"<b>Вес / Объём:</b> {e(str(x['weight_t']))} т / {e(vol)}",
        f"<b>Транспорт:</b> {e(str(x['trucks_count']))} авто, {e(x['truck_type'])}{e(temp)}",
        f"<b>Код ТН ВЭД:</b> {e(tnved)}",
        f"<b>Документы:</b> {e(docs)}",
        f"<b>Погрузка:</b> {e(x['loading_date'])}",
    ])


def upsert_loads(conn: sqlite3.Connection) -> None:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    sql = """
        INSERT INTO ati_loads (
            ati_id, category, direction, from_location, to_location, distance_km,
            cargo_name, weight_t, volume_m3, truck_type, trucks_count, temp_regime,
            tnved_code, documents_req, loading_date, added_at, days_on_site,
            days_remaining_10d, rate_info, payment_terms, is_direct, ati_url,
            is_selected, updated_at
        ) VALUES (
            :ati_id, :category, :direction, :from_location, :to_location, :distance_km,
            :cargo_name, :weight_t, :volume_m3, :truck_type, :trucks_count, :temp_regime,
            :tnved_code, :documents_req, :loading_date, :added_at, :days_on_site,
            :days_remaining_10d, :rate_info, :payment_terms, :is_direct, :ati_url,
            :is_selected, :updated_at
        )
        ON CONFLICT(ati_id) DO UPDATE SET
            category=excluded.category,
            direction=excluded.direction,
            from_location=excluded.from_location,
            to_location=excluded.to_location,
            distance_km=excluded.distance_km,
            cargo_name=excluded.cargo_name,
            weight_t=excluded.weight_t,
            volume_m3=excluded.volume_m3,
            truck_type=excluded.truck_type,
            trucks_count=excluded.trucks_count,
            temp_regime=excluded.temp_regime,
            tnved_code=excluded.tnved_code,
            documents_req=excluded.documents_req,
            loading_date=excluded.loading_date,
            added_at=excluded.added_at,
            days_on_site=excluded.days_on_site,
            days_remaining_10d=excluded.days_remaining_10d,
            rate_info=excluded.rate_info,
            payment_terms=excluded.payment_terms,
            is_direct=excluded.is_direct,
            ati_url=excluded.ati_url,
            is_selected=excluded.is_selected,
            updated_at=excluded.updated_at
    """
    for item in NEW_LOADS:
        row = dict(item)
        row["updated_at"] = now_str
        conn.execute(sql, row)
    conn.commit()


def write_ati_data_json(conn: sqlite3.Connection) -> int:
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT ati_id, category, direction, from_location, to_location, distance_km,
               cargo_name, weight_t, volume_m3, truck_type, trucks_count, temp_regime,
               tnved_code, documents_req, loading_date, added_at, days_on_site,
               days_remaining_10d, rate_info, payment_terms, is_direct, ati_url,
               is_selected, updated_at
        FROM ati_loads
        ORDER BY id DESC
        """
    ).fetchall()
    loads = [dict(r) for r in rows]
    payload = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total": len(loads),
        "selected_count": sum(1 for x in loads if x.get("is_selected")),
        "loads": loads,
    }
    ATI_DATA_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(loads)


def main() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        upsert_loads(conn)
        total = write_ati_data_json(conn)
    print(f"DB & web/ati_data.json updated. Total loads: {total}")

    LibraryStorage(DB_PATH).export_catalog_json(str(ROOT_DIR / "web" / "catalog.json"))
    print("web/catalog.json & web/catalog.js exported.")

    client = TelegramClient(get_bot_config()["bot_token"])
    hdr = client.send_message(ADMIN_UID, "<b>Новые грузы: Узбекистан — Россия</b>", parse_mode="HTML")
    print(f"Header msg_id={hdr.get('result', {}).get('message_id')}")

    for item in NEW_LOADS:
        resp = client.send_message(ADMIN_UID, format_lead(item), parse_mode="HTML")
        print(f"Sent {item['ati_id']} msg_id={resp.get('result', {}).get('message_id')}")
        time.sleep(0.15)


if __name__ == "__main__":
    main()
