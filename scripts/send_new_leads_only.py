# -*- coding: utf-8 -*-
"""
Sends ONLY newly discovered loads (passed or configured) to Telegram under 'Новые грузы'.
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


def format_lead(x: dict) -> str:
    e = html.escape
    vol = f"{x['volume_m3']} м3" if x.get("volume_m3") else "не указан"
    temp = f" ({x['temp_regime']})" if x.get("temp_regime") else ""
    return "\n".join([
        f"<b>Маршрут:</b> {e(x['from_location'])} — {e(x['to_location'])}",
        f"<b>Груз:</b> {e(x['cargo_name'])}",
        f"<b>Вес / Объём:</b> {e(str(x['weight_t']))} т / {e(vol)}",
        f"<b>Транспорт:</b> {e(str(x['trucks_count']))} авто, {e(x['truck_type'])}{e(temp)}",
        f"<b>Код ТН ВЭД:</b> {e(x['tnved_code'])}",
        f"<b>Документы:</b> {e(x['documents_req'])}",
        f"<b>Погрузка:</b> {e(x['loading_date'])}",
    ])


def main():
    new_ids = {
        "911fac06-b56b-480f-b37e-ce33b702c9d4",  # Андижан -> Догубаязит (Турция), Перец 24т
        "bb7a8572-8b69-4a2f-bc50-40ee41b102fc",  # Алашанькоу (Китай) -> Муйнак, ТНП 21т
    }
    data = json.loads((ROOT_DIR / "web" / "ati_data.json").read_text(encoding="utf-8"))
    targets = [x for x in data["loads"] if x["ati_id"] in new_ids]

    client = TelegramClient(get_bot_config()["bot_token"])
    uid = 8930092703

    client.send_message(uid, "<b>Новые грузы</b>", parse_mode="HTML")
    for x in targets:
        r = client.send_message(uid, format_lead(x), parse_mode="HTML")
        print(f"NEW {x['ati_id']} msg_id={r.get('result', {}).get('message_id')}")
        time.sleep(0.15)


if __name__ == "__main__":
    main()
