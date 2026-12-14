# -*- coding: utf-8 -*-
"""
Sends Turkey <-> Uzbekistan leads to Telegram clearly separated into:
- Новые грузы
- Обновлённые данные грузов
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
    data = json.loads((ROOT_DIR / "web" / "ati_data.json").read_text(encoding="utf-8"))
    by_key = {}
    for x in data["loads"]:
        by_key[x["ati_id"]] = x
        if "YUJ2299" in x.get("ati_url", ""):
            by_key["YUJ2299"] = x
        if "CDV1212" in x.get("ati_url", ""):
            by_key["CDV1212"] = x

    client = TelegramClient(get_bot_config()["bot_token"])
    uid = 8930092703

    # Clean up previous ungrouped batch (386..391)
    for old_id in range(386, 392):
        client._call_api("deleteMessage", {"chat_id": uid, "message_id": old_id})

    # 1. Новые грузы
    client.send_message(uid, "<b>Новые грузы</b>", parse_mode="HTML")
    for aid in ["SHM31337", "JKY36148"]:
        if aid in by_key:
            r = client.send_message(uid, format_lead(by_key[aid]), parse_mode="HTML")
            print(f"NEW {aid} msg_id={r.get('result', {}).get('message_id')}")
            time.sleep(0.15)

    # 2. Обновлённые данные грузов
    client.send_message(uid, "<b>Обновлённые данные грузов</b>", parse_mode="HTML")
    for aid in ["YUJ2299", "CDV1212"]:
        if aid in by_key:
            r = client.send_message(uid, format_lead(by_key[aid]), parse_mode="HTML")
            print(f"UPD {aid} msg_id={r.get('result', {}).get('message_id')}")
            time.sleep(0.15)

    # 3. Ставки и контакты
    notes = "\n".join([
        "<b>Ставки и прямые контакты (для прозвона):</b>",
        "1. <b>Мерсин — Ташкент (#SHM31337):</b> Запрос ставки (нал / безнал с НДС, без НДС)",
        "2. <b>Бурса — Ташкент (#JKY36148):</b> 820 000 RUB (нал / без НДС, на выгр.) | ВЕРНЫЙ ПУТЬ ООО, +79619905350",
        "3. <b>Бурса — Ташкент (#YUJ2299):</b> Запрос ставки (комбо, прям. дог.) | ИП Убровка О.В., +375296078950",
        "4. <b>Навои — Искендерун (#CDV1212):</b> Запрос ставки (нал через 1 б/д, Иран/РФ с пломбой) | Зияев Диёр, +998917770311",
    ])
    rn = client.send_message(uid, notes, parse_mode="HTML")
    print(f"Notes msg_id={rn.get('result', {}).get('message_id')}")


if __name__ == "__main__":
    main()
