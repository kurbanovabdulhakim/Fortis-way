# -*- coding: utf-8 -*-
"""
Autonomous RFQ Email Sender for FortisWay Logistics (VK WorkMail SMTP).
Sends personalized greetings and China -> Uzbekistan freight rate inquiries.
"""

import argparse
import os
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.config import load_env

RECIPIENTS = [
    {"name": "Sales Team", "email": "sales10@da-shantai.com", "company": "Da-Shantai"},
    {"name": "InfoTrans Team", "email": "info@onwardtrans.com", "company": "Onward Trans"},
    {"name": "Ethan", "email": "ethan2836380@gmail.com", "company": "Transasia"},
    {"name": "Zark Chen", "email": "h419724472@gmail.com", "company": ""},
]

CHINA_CARGOS_5 = [
    "1) Alashankou (Xinjiang, China) -> Bukhara (Uzbekistan) | General Cargo (ТНП), 20 tons, standard truck/tent",
    "2) Qingdao (Shandong, China) -> Bukhara (Uzbekistan) | Chemical products (hazardous / ADR), 23 tons",
    "3) Alashankou (Xinjiang, China) -> Kungrad (Karakalpakstan, Uzbekistan) | Diesel generator, 30 tons",
    "4) Khorgos (Xinjiang, China) -> Bukhara (Uzbekistan) | Equipment & spare parts, 23 tons",
    "5) Tianjin (China) -> Tashkent region (Yukorichirchik, Uzbekistan) | General Cargo (ТНП), 20 tons",
]


def build_email_body(recipient_name: str) -> str:
    cargos_block = "\n".join(CHINA_CARGOS_5)
    return (
        f"Dear {recipient_name},\n\n"
        "Hope you are having a great day!\n"
        "My name is Abdulkhakim Kurbanov, Logistics Manager at FortisWay Logistics (Tashkent, Uzbekistan).\n\n"
        "We currently have 5 active shipments from China to Uzbekistan and would like to request your best rates, "
        "transit times, and available transport options (truck / rail / multimodal) for the following loads:\n\n"
        f"{cargos_block}\n\n"
        "Please let us know your competitive quotation and payment terms for each route.\n\n"
        "Best regards,\n"
        "Abdulkhakim Kurbanov\n"
        "Logistics Manager | FortisWay Logistics\n"
        "Tel / Telegram / WhatsApp: +998 (93) 555-22-62\n"
        "Email: a.kurbanov@fortisway.uz\n"
        "Website: fortisway.uz\n"
    )


def send_rfq_emails(dry_run: bool = True) -> list[dict]:
    env = load_env()
    smtp_host = os.environ.get("SMTP_HOST") or env.get("SMTP_HOST") or "smtp.mail.ru"
    smtp_port = int(os.environ.get("SMTP_PORT") or env.get("SMTP_PORT") or "465")
    smtp_user = os.environ.get("SMTP_USER") or env.get("SMTP_USER") or "a.kurbanov@fortisway.uz"
    smtp_pass = os.environ.get("SMTP_PASSWORD") or env.get("SMTP_PASSWORD") or ""

    subject = "Rate Request (RFQ): 5 Shipments China -> Uzbekistan | FortisWay Logistics"
    results = []

    if dry_run:
        for r in RECIPIENTS:
            results.append({
                "email": r["email"],
                "status": "DRY_RUN",
                "subject": subject,
                "preview": build_email_body(r["name"])[:160],
            })
        return results

    if not smtp_pass:
        return [{"status": "ERROR", "error": "SMTP_PASSWORD not configured in .env"}]

    ctx = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp_host, smtp_port, context=ctx, timeout=15) as server:
        server.login(smtp_user, smtp_pass)
        for r in RECIPIENTS:
            msg = EmailMessage()
            msg["From"] = f"Abdulkhakim Kurbanov <{smtp_user}>"
            msg["To"] = r["email"]
            msg["Subject"] = subject
            msg.set_content(build_email_body(r["name"]))
            server.send_message(msg)
            results.append({"email": r["email"], "status": "SENT"})

    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--send", action="store_true", help="Actually send emails via SMTP")
    args = parser.parse_args()
    res = send_rfq_emails(dry_run=not args.send)
    for item in res:
        print(item)
