# -*- coding: utf-8 -*-
"""
Universal WhatsApp Bulk Broadcast & Automation CLI for FortisWay Logistics.
Reuses safe Win32 Desktop primitives from whatsapp_human_operator.py.
Features:
- Dynamic contact loading from db/fortisway.db, Excel ("База перевозчиков.xlsx"), or JSON/TXT.
- Campaign deduplication log (logs/whatsapp_campaigns.jsonl) so no number is messaged twice.
- Strict --dry-run default, --limit, and human-like --delay pacing.
"""

import argparse
import json
import os
import random
import re
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.config import DEFAULT_DB_PATH
from scripts.whatsapp_human_operator import (
    activate_whatsapp,
    attach_to_desktop,
    click_coords,
    is_not_registered_modal_present,
    paste_text,
    send_key,
)

CAMPAIGN_LOG = PROJECT_ROOT / "logs" / "whatsapp_campaigns.jsonl"
DESKTOP_EXCEL = Path(r"C:\Users\user\Desktop\База перевозчиков.xlsx")
REPO_EXCEL = PROJECT_ROOT / "documents" / "Базы_клиентов_и_выставки" / "База перевозчиков.xlsx"


def normalize_phone_digits(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 9:
        digits = "998" + digits
    return digits


def load_sent_phones(campaign: str) -> set[str]:
    sent = set()
    if not CAMPAIGN_LOG.exists():
        return sent
    for line in CAMPAIGN_LOG.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
            if rec.get("campaign") == campaign and rec.get("status") in ("SENT_SUCCESS", "NOT_ON_WHATSAPP"):
                sent.add(rec.get("digits", ""))
        except Exception:
            continue
    return sent


def log_campaign_event(campaign: str, digits: str, name: str, status: str):
    CAMPAIGN_LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now().isoformat(),
        "campaign": campaign,
        "digits": digits,
        "name": name,
        "status": status,
    }
    with open(CAMPAIGN_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def load_contacts_from_db(limit: int = 500) -> list[dict]:
    conn = sqlite3.connect(DEFAULT_DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name, company, phone FROM clients WHERE phone IS NOT NULL AND phone != '' LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    seen = set()
    contacts = []
    for name, company, phone in rows:
        for part in re.split(r"[,;/\n]+", str(phone)):
            digits = normalize_phone_digits(part)
            if len(digits) >= 11 and digits not in seen:
                seen.add(digits)
                contacts.append({"name": (name or company or "Коллега").strip(), "company": company or "", "digits": digits})
    return contacts


def load_contacts_from_excel(excel_path: Path | None = None) -> list[dict]:
    import openpyxl

    if excel_path is None:
        excel_path = DESKTOP_EXCEL if DESKTOP_EXCEL.exists() else REPO_EXCEL
    if not excel_path.exists():
        raise FileNotFoundError(f"Файл не найден: {excel_path}")
    wb = openpyxl.load_workbook(excel_path, read_only=True, data_only=False)
    sheet_name = next((s for s in wb.sheetnames if "мобильные" in s.lower()), wb.sheetnames[0])
    ws = wb[sheet_name]
    seen = set()
    contacts = []
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i == 0 or not row:
            continue
        company = str(row[1] or "").strip() if len(row) > 1 else ""
        raw_phone = ""
        for cell in row:
            s = str(cell or "")
            m = re.search(r"tel:\+?(\d{9,15})", s)
            if m:
                raw_phone = m.group(1)
                break
        if not raw_phone:
            for cell in row:
                d = normalize_phone_digits(str(cell or ""))
                if len(d) >= 11:
                    raw_phone = d
                    break
        digits = normalize_phone_digits(raw_phone)
        if len(digits) >= 11 and digits not in seen:
            seen.add(digits)
            contacts.append({"name": company or "Коллега", "company": company, "digits": digits})
    wb.close()
    return contacts


def build_text_plan(campaign: str, contacts: list[dict], template: str) -> Path:
    """Writes a human-readable textual dispatch plan before sending."""
    plan_path = PROJECT_ROOT / "logs" / f"whatsapp_plan_{campaign}.txt"
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    blocks = []
    for idx, c in enumerate(contacts, 1):
        msg = template.replace("{name}", c["name"])
        blocks.append(f"=== [{idx}] +{c['digits']} | {c['name']} ===\n{msg}\n")
    plan_path.write_text("\n".join(blocks), encoding="utf-8")
    return plan_path


def send_whatsapp_message(digits: str, text: str, campaign: str, name: str) -> str:
    import pyperclip
    import win32gui

    attach_to_desktop()
    wa_hwnd = activate_whatsapp()
    if not wa_hwnd:
        return "NO_WHATSAPP_WINDOW"

    # Human-like step 1: copy phone from plan, open chat
    pyperclip.copy(f"+{digits}")
    time.sleep(random.uniform(0.4, 0.8))
    os.startfile(f"whatsapp://send?phone={digits}")
    time.sleep(random.uniform(2.5, 3.5))
    activate_whatsapp(wa_hwnd)
    time.sleep(random.uniform(0.5, 0.9))

    if is_not_registered_modal_present():
        send_key(0x0D)
        time.sleep(random.uniform(0.5, 0.9))
        log_campaign_event(campaign, digits, name, "NOT_ON_WHATSAPP")
        return "NOT_ON_WHATSAPP"

    # Human-like step 2: focus input, copy text from plan (Ctrl+C -> Ctrl+V), pause, send
    rect = win32gui.GetWindowRect(wa_hwnd)
    input_x = rect[0] + int((rect[2] - rect[0]) * 0.55)
    input_y = rect[3] - 45
    click_coords(input_x, input_y)
    time.sleep(random.uniform(0.5, 0.9))

    paste_text(text)
    time.sleep(random.uniform(1.0, 2.0))
    send_key(0x0D)
    time.sleep(random.uniform(1.4, 2.2))
    log_campaign_event(campaign, digits, name, "SENT_SUCCESS")
    return "SENT_SUCCESS"


def main():
    parser = argparse.ArgumentParser(description="FortisWay Universal WhatsApp Bulk Broadcast CLI")
    parser.add_argument("--source", choices=["excel", "db", "phones"], default="excel", help="Contact source")
    parser.add_argument("--phones", default="", help="Comma-separated phones when --source=phones")
    parser.add_argument("--campaign", default=f"campaign_{datetime.now().strftime('%Y%m%d')}", help="Campaign ID for deduplication")
    parser.add_argument("--message", default="", help="Message template (supports {name})")
    parser.add_argument("--message-file", default="", help="Path to UTF-8 text file with message template")
    parser.add_argument("--limit", type=int, default=20, help="Max messages to send in one batch")
    parser.add_argument("--delay", type=float, default=4.5, help="Delay in seconds between messages")
    parser.add_argument("--send", action="store_true", help="Actually send messages (default is dry-run)")
    args = parser.parse_args()

    template = args.message
    if args.message_file:
        template = Path(args.message_file).read_text(encoding="utf-8").strip()
    if not template:
        template = (
            "Здравствуйте!\n"
            "Меня зовут Абдулхаким, компания FortisWay Logistics (Ташкент).\n"
            "Подскажите, пожалуйста, есть ли у вас свободные машины и какие актуальные ставки на международные рейсы?"
        )

    if args.source == "excel":
        all_contacts = load_contacts_from_excel()
    elif args.source == "db":
        all_contacts = load_contacts_from_db(limit=1000)
    else:
        all_contacts = [
            {"name": "Коллега", "company": "", "digits": normalize_phone_digits(p)}
            for p in args.phones.split(",")
            if len(normalize_phone_digits(p)) >= 11
        ]

    already_sent = load_sent_phones(args.campaign)
    pending = [c for c in all_contacts if c["digits"] not in already_sent][: args.limit]
    plan_file = build_text_plan(args.campaign, pending, template)

    print(json.dumps({
        "mode": "SEND" if args.send else "DRY_RUN",
        "campaign": args.campaign,
        "plan_file": str(plan_file),
        "source": args.source,
        "total_loaded": len(all_contacts),
        "already_processed": len(already_sent),
        "batch_to_process": len(pending),
        "sample_contacts": pending[:5],
        "message_preview": template[:160],
    }, ensure_ascii=False, indent=2))

    if not args.send:
        return

    sent_ok = 0
    skipped = 0
    for idx, c in enumerate(pending, 1):
        msg = template.replace("{name}", c["name"])
        status = send_whatsapp_message(c["digits"], msg, args.campaign, c["name"])
        print(f"[{idx}/{len(pending)}] +{c['digits']} ({c['name']}) -> {status}")
        if status == "NO_WHATSAPP_WINDOW":
            print("[!] Окно WhatsApp Desktop не найдено. Остановка без зависания.")
            sys.exit(2)
        if status == "SENT_SUCCESS":
            sent_ok += 1
        else:
            skipped += 1
        if idx < len(pending):
            time.sleep(args.delay)

    print(f"Готово: отправлено {sent_ok}, пропущено (нет в WA) {skipped}.")


if __name__ == "__main__":
    main()
