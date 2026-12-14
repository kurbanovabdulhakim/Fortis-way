# -*- coding: utf-8 -*-
"""
Sends today's (2026-12-09) selected NEW leads to Telegram in clean bold-label HTML format:
1. Новые грузы: Турция / Иран / Польша — Узбекистан (non-food only: 9 leads)
2. Новые грузы: Китай — Узбекистан (all 3 new leads)
"""

import html
import json
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.config import get_bot_config
from scripts.telegram_client import TelegramClient

TIP_IDS = [
    "dd4d3fdb-2c78-4f4c-b403-e9526e8cea06",  # Гебзе -> Ташкент (сырье)
    "8aa83439-61a9-4aa1-9fbd-bbe63dae3313",  # Стамбул -> Ахангаран (медный катод)
    "a829e12d-3df1-4665-a0e9-6365150d0b69",  # Ахангаран -> Стамбул (кабель)
    "cccf5703-e586-43a2-bf89-b6feba56aed6",  # Мосина -> Ташкент (Парфюмерия)
    "0fa46ee2-38a3-4701-b5eb-728a6b2ea5da",  # Лодзь -> Бекабад (Бытовая химия)
    "9c4272e0-644d-4ffb-a0ec-1927a5ddc879",  # Сважендз -> Ташкент (Хозтовары)
    "0ebf9167-f08c-4320-ad58-59560aa74ddf",  # Гданьск -> Ташкент (Парфюмерия)
    "811f1b34-8174-4349-83aa-f5994a06f1f3",  # Тегеран -> Ташкент (Посуда)
    "fc4f031c-f8f5-4337-8da3-66c362cf5d67",  # Бухара -> Серахс (40' контейнер)
]

CHINA_IDS = [
    "f1658a4b-cc85-45b2-ae9f-7fc98df782ef",  # Алашанькоу -> Ташкент (Оборудование)
    "51d6041b-4f6f-4fc3-b74c-2b00299154b6",  # Тачэн -> Ташкент (Бытовая техника)
    "b200911f-d27a-4166-9bc1-b825b3612f89",  # Алашань-Цзоци -> Ташкент (Запчасти)
]

TNVED_OVERRIDES = {
    "8aa83439-61a9-4aa1-9fbd-bbe63dae3313": "7403 11",
    "a829e12d-3df1-4665-a0e9-6365150d0b69": "8544",
    "cccf5703-e586-43a2-bf89-b6feba56aed6": "3303 / 3304",
    "0fa46ee2-38a3-4701-b5eb-728a6b2ea5da": "3402",
    "9c4272e0-644d-4ffb-a0ec-1927a5ddc879": "3924 / 7323",
    "0ebf9167-f08c-4320-ad58-59560aa74ddf": "3303 / 3304",
    "811f1b34-8174-4349-83aa-f5994a06f1f3": "6911 / 7013",
    "b200911f-d27a-4166-9bc1-b825b3612f89": "8483 / 8708",
}

TRUCK_OVERRIDES = {
    "fc4f031c-f8f5-4337-8da3-66c362cf5d67": "контейнеровоз (40' контейнер)",
    "b200911f-d27a-4166-9bc1-b825b3612f89": "паровоз / сцепка (130 м3)",
}


def format_lead(x: dict) -> str:
    e = html.escape
    aid = x["ati_id"]
    vol = f"{x['volume_m3']} м3" if x.get("volume_m3") else "не указан"
    temp = f" ({x['temp_regime']})" if x.get("temp_regime") else ""
    truck = TRUCK_OVERRIDES.get(aid, x["truck_type"])
    tnved = TNVED_OVERRIDES.get(aid, x.get("tnved_code") or "Кода пока нет")
    docs = x.get("documents_req") or "Дополнительных документов не требуется"

    return "\n".join([
        f"<b>Маршрут:</b> {e(x['from_location'])} — {e(x['to_location'])}",
        f"<b>Груз:</b> {e(x['cargo_name'])}",
        f"<b>Вес / Объём:</b> {e(str(x['weight_t']))} т / {e(vol)}",
        f"<b>Транспорт:</b> {e(str(x['trucks_count']))} авто, {e(truck)}{e(temp)}",
        f"<b>Код ТН ВЭД:</b> {e(tnved)}",
        f"<b>Документы:</b> {e(docs)}",
        f"<b>Погрузка:</b> {e(x['loading_date'])}",
    ])


def main():
    data = json.loads((ROOT_DIR / "web" / "ati_data.json").read_text(encoding="utf-8"))
    by_id = {x["ati_id"]: x for x in data["loads"]}

    client = TelegramClient(get_bot_config()["bot_token"])
    uid = 8930092703

    client.send_message(uid, "<b>Новые грузы: Турция / Иран / Польша — Узбекистан</b>", parse_mode="HTML")
    for aid in TIP_IDS:
        if aid in by_id:
            r = client.send_message(uid, format_lead(by_id[aid]), parse_mode="HTML")
            print(f"TIP {aid} msg_id={r.get('result', {}).get('message_id')}")
            time.sleep(0.15)

    client.send_message(uid, "<b>Новые грузы: Китай — Узбекистан</b>", parse_mode="HTML")
    for aid in CHINA_IDS:
        if aid in by_id:
            r = client.send_message(uid, format_lead(by_id[aid]), parse_mode="HTML")
            print(f"CN  {aid} msg_id={r.get('result', {}).get('message_id')}")
            time.sleep(0.15)


if __name__ == "__main__":
    main()
