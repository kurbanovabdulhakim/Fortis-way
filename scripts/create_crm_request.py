# -*- coding: utf-8 -*-
"""
Autonomous Lead Parser and MoveWise (CargoFlow) CRM Request Builder.
Parses free-form freight leads, persists them locally in db/fortisway.db first,
and pushes them to MoveWise CRM with fail-fast error handling.
"""

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.config import DEFAULT_DB_PATH
from scripts.movewise_client import MoveWiseClient


def parse_lead_text(text: str) -> dict:
    """Extracts route, cargo, weight, volume, price, currency, and phone from free-form text."""
    raw = (text or "").strip()
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    first_line = lines[0] if lines else ""

    # 1. Extract route (Origin -> Destination)
    origin = ""
    destination = ""
    route_match = re.search(
        r"([А-ЯЁA-Z][А-ЯЁа-яёa-zA-Z0-9\s\(\).]+?)\s*(?:➔|➜|->|—|–|-)\s*([А-ЯЁA-Z][А-ЯЁа-яёa-zA-Z0-9\s\(\).]+?)(?:,|;|\n|$)",
        first_line,
    )
    if route_match:
        origin = route_match.group(1).strip()
        destination = route_match.group(2).strip()

    direction = f"{origin} → {destination}" if origin and destination else (first_line[:80] or "Новая заявка")

    # 2. Extract cargo name
    cargo_name = ""
    m_cargo = re.search(r"(?:груз|товар)\s*[:\-]?\s*([^\n,;]+)", raw, re.IGNORECASE)
    if m_cargo:
        cargo_name = re.sub(r"\s+\d+(?:[.,]\d+)?\s*(?:т|тонн|кг|м3|куб).*$", "", m_cargo.group(1), flags=re.IGNORECASE).strip()
    elif "," in first_line:
        parts = [p.strip() for p in first_line.split(",")]
        if len(parts) > 1:
            cargo_name = re.sub(r"\s+\d+(?:[.,]\d+)?\s*(?:т|тонн|кг|м3|куб).*$", "", parts[1], flags=re.IGNORECASE).strip()

    # 3. Extract weight in tons
    weight_tons = None
    m_weight = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:т(?![а-яё])|тонн[аы]?)", raw, re.IGNORECASE)
    if m_weight:
        weight_tons = float(m_weight.group(1).replace(",", "."))

    # 4. Extract volume in m3
    volume_m3 = None
    m_vol = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:м3|м³|куб(?:а|ов)?)", raw, re.IGNORECASE)
    if m_vol:
        volume_m3 = float(m_vol.group(1).replace(",", "."))

    # 5. Extract price and currency
    client_amount = None
    client_currency = "USD"
    m_price_usd = re.search(r"(?:\$\s*(\d[\d\s]*)|(\d[\d\s]*)\s*\$|(\d[\d\s]*)\s*usd)", raw, re.IGNORECASE)
    m_price_eur = re.search(r"(?:€\s*(\d[\d\s]*)|(\d[\d\s]*)\s*(?:€|eur|евро))", raw, re.IGNORECASE)
    m_price_uzs = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:млн\s*сум|сум|uzs)", raw, re.IGNORECASE)

    if m_price_usd:
        val = next(g for g in m_price_usd.groups() if g is not None)
        client_amount = float(re.sub(r"\s+", "", val))
        client_currency = "USD"
    elif m_price_eur:
        val = next(g for g in m_price_eur.groups() if g is not None)
        client_amount = float(re.sub(r"\s+", "", val))
        client_currency = "EUR"
    elif m_price_uzs:
        val = float(m_price_uzs.group(1).replace(",", "."))
        if "млн" in raw[m_price_uzs.start():m_price_uzs.end()].lower():
            val *= 1_000_000
        client_amount = val
        client_currency = "UZS"

    # 6. Extract phone number
    client_contact_phone = ""
    m_phone = re.search(r"(\+?\d[\d\s\-\(\)]{8,18}\d)", raw)
    if m_phone:
        client_contact_phone = m_phone.group(1).strip()

    title = direction if not cargo_name else f"{direction} / {cargo_name}"

    return {
        "title": title[:120],
        "origin": origin,
        "destination": destination,
        "direction": direction,
        "cargo_name": cargo_name,
        "weight_tons": weight_tons,
        "volume_m3": volume_m3,
        "client_amount": client_amount,
        "client_currency": client_currency,
        "client_contact_phone": client_contact_phone,
        "comment": raw,
    }


def _save_local_task(db_path: str, task_text: str, status: str, result_text: str = "") -> int | None:
    path = Path(db_path)
    if not path.exists():
        return None
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO telegram_tasks (created_at, task_text, status, result_text, completed_at)
        VALUES (datetime('now', 'localtime'), ?, ?, ?, CASE WHEN ? = 'completed' THEN datetime('now', 'localtime') ELSE NULL END)
        """,
        (task_text, status, result_text, status),
    )
    task_id = cur.lastrowid
    conn.commit()
    conn.close()
    return task_id


def _update_local_task(db_path: str, task_id: int | None, status: str, result_text: str):
    if not task_id:
        return
    path = Path(db_path)
    if not path.exists():
        return
    conn = sqlite3.connect(path)
    conn.execute(
        """
        UPDATE telegram_tasks
        SET status = ?, result_text = ?, completed_at = CASE WHEN ? = 'completed' THEN datetime('now', 'localtime') ELSE NULL END
        WHERE id = ?
        """,
        (status, result_text, status, task_id),
    )
    conn.commit()
    conn.close()


def create_crm_lead(
    raw_lead: str | dict,
    client: MoveWiseClient | None = None,
    db_path: str | None = None,
) -> dict:
    """
    Creates a MoveWise CRM request from raw text or parsed dict.
    Always saves locally first and fails fast on API errors.
    """
    db = str(db_path or DEFAULT_DB_PATH)
    parsed = parse_lead_text(raw_lead) if isinstance(raw_lead, str) else dict(raw_lead)
    raw_text = raw_lead if isinstance(raw_lead, str) else parsed.get("comment", parsed.get("title", ""))

    # 1. Always persist locally first so data is never lost
    task_id = _save_local_task(db, f"[CRM Лид] {raw_text}", status="pending")

    crm = client or MoveWiseClient()

    # 2. Verify auth & resolve responsible_user_id (Abdulkhakim Kurbanov)
    me_res = crm.get_me()
    if not me_res.get("ok"):
        err_code = me_res.get("error_code", "AUTH_ERROR")
        err_msg = me_res.get("error", "Ошибка авторизации в MoveWise")
        _update_local_task(db, task_id, "crm_failed", f"{err_code}: {err_msg}")
        return {
            "ok": False,
            "saved_locally": task_id is not None,
            "task_id": task_id,
            "error_code": err_code,
            "error": err_msg,
            "parsed": parsed,
        }

    responsible_id = me_res.get("data", {}).get("id")

    # 3. Create request
    create_res = crm.create_request(title=parsed["title"])
    if not create_res.get("ok"):
        err_code = create_res.get("error_code", "CREATE_ERROR")
        err_msg = create_res.get("error", "Не удалось создать заявку")
        _update_local_task(db, task_id, "crm_failed", f"{err_code}: {err_msg}")
        return {
            "ok": False,
            "saved_locally": task_id is not None,
            "task_id": task_id,
            "error_code": err_code,
            "error": err_msg,
            "parsed": parsed,
        }

    req_data = create_res.get("data", {})
    req_id = req_data.get("id")
    req_number = req_data.get("number") or f"ID-{req_id}"

    # 4. Set route points if origin or destination parsed
    points = []
    if parsed.get("origin"):
        points.append({"kind": "loading", "address": parsed["origin"]})
    if parsed.get("destination"):
        points.append({"kind": "unloading", "address": parsed["destination"]})
    if points and req_id:
        route_res = crm.set_route(req_id, points)
        if not route_res.get("ok"):
            print(f"[!] Предупреждение: маршрут для {req_number} не записан: {route_res.get('error')}")

    # 5. Patch full request details
    update_payload = {
        "title": parsed["title"],
        "direction": parsed["direction"],
        "cargo_name": parsed.get("cargo_name") or None,
        "weight_tons": parsed.get("weight_tons"),
        "volume_m3": parsed.get("volume_m3"),
        "client_amount": parsed.get("client_amount"),
        "client_currency": parsed.get("client_currency") if parsed.get("client_amount") else None,
        "client_contact_phone": parsed.get("client_contact_phone") or None,
        "responsible_user_id": responsible_id,
        "priority": "normal",
        "comment": parsed.get("comment"),
    }
    if req_id:
        patch_res = crm.update_request(req_id, update_payload)
        if not patch_res.get("ok"):
            print(f"[!] Предупреждение: часть полей для {req_number} не обновлена: {patch_res.get('error')}")

    url = f"https://app.movewise.ru/requests/{req_id}"
    _update_local_task(db, task_id, "completed", f"CRM {req_number} ({url})")

    return {
        "ok": True,
        "request_id": req_id,
        "number": req_number,
        "url": url,
        "task_id": task_id,
        "parsed": parsed,
    }


def main():
    parser = argparse.ArgumentParser(description="Create a MoveWise CRM request from a freight lead.")
    parser.add_argument("--text", required=True, help="Lead text (route, cargo, weight, rate)")
    parser.add_argument("--json", action="store_true", help="Output JSON result")
    args = parser.parse_args()

    res = create_crm_lead(args.text)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        if res["ok"]:
            print(f"Создана заявка {res['number']}: {res['url']}")
        else:
            print(f"Ошибка CRM [{res['error_code']}]: {res['error']} (сохранено локально, task_id={res['task_id']})")
            sys.exit(1)


if __name__ == "__main__":
    main()
