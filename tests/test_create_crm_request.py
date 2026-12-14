# -*- coding: utf-8 -*-
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from scripts.create_crm_request import parse_lead_text, create_crm_lead


class TestCreateCrmRequest(unittest.TestCase):
    def test_parse_lead_text_germany(self):
        text = "Ташкент - Германия, груз Текстиль 22т, 8000$ 50% аванс"
        parsed = parse_lead_text(text)
        self.assertEqual(parsed["origin"], "Ташкент")
        self.assertEqual(parsed["destination"], "Германия")
        self.assertEqual(parsed["direction"], "Ташкент → Германия")
        self.assertEqual(parsed["weight_tons"], 22.0)
        self.assertEqual(parsed["client_amount"], 8000.0)
        self.assertEqual(parsed["client_currency"], "USD")
        self.assertIn("Текстиль", parsed["cargo_name"])

    def test_parse_lead_text_multiline_turkey(self):
        text = (
            "Ташкент ➔ Текирдаг (Турция)\n"
            "Груз: Кабель\n"
            "Вес: 22 тонны\n"
            "Объём: 86 м3\n"
            "Контакт: +998 (97) 748-29-79"
        )
        parsed = parse_lead_text(text)
        self.assertEqual(parsed["origin"], "Ташкент")
        self.assertIn("Текирдаг", parsed["destination"])
        self.assertEqual(parsed["cargo_name"], "Кабель")
        self.assertEqual(parsed["weight_tons"], 22.0)
        self.assertEqual(parsed["volume_m3"], 86.0)
        self.assertEqual(parsed["client_contact_phone"], "+998 (97) 748-29-79")

    def test_create_crm_lead_fails_fast_and_saves_locally(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.db"
            conn = sqlite3.connect(db_path)
            conn.execute(
                """CREATE TABLE telegram_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    telegram_msg_id INTEGER,
                    task_text TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    result_text TEXT,
                    completed_at TEXT
                )"""
            )
            conn.commit()
            conn.close()

            mock_client = MagicMock()
            mock_client.get_me.return_value = {
                "ok": False,
                "error_code": "NO_TOKEN",
                "error": "Не задан токен авторизации MoveWise",
            }

            res = create_crm_lead("Ташкент - Москва, почта 6т", client=mock_client, db_path=str(db_path))
            self.assertFalse(res["ok"])
            self.assertTrue(res["saved_locally"])
            self.assertEqual(res["error_code"], "NO_TOKEN")

            conn = sqlite3.connect(db_path)
            row = conn.execute("SELECT status, result_text FROM telegram_tasks WHERE id = ?", (res["task_id"],)).fetchone()
            conn.close()
            self.assertEqual(row[0], "crm_failed")
            self.assertIn("NO_TOKEN", row[1])

    def test_create_crm_lead_success_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "test.db"
            conn = sqlite3.connect(db_path)
            conn.execute(
                """CREATE TABLE telegram_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    telegram_msg_id INTEGER,
                    task_text TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    result_text TEXT,
                    completed_at TEXT
                )"""
            )
            conn.commit()
            conn.close()

            mock_client = MagicMock()
            mock_client.get_me.return_value = {"ok": True, "data": {"id": 7, "name": "Абдулхаким Курбанов"}}
            mock_client.create_request.return_value = {"ok": True, "data": {"id": 105, "number": "CF-2026-0002"}}
            mock_client.set_route.return_value = {"ok": True, "data": {}}
            mock_client.update_request.return_value = {"ok": True, "data": {"id": 105, "number": "CF-2026-0002"}}

            res = create_crm_lead("Ташкент - Германия, текстиль 22т, $8000", client=mock_client, db_path=str(db_path))
            self.assertTrue(res["ok"])
            self.assertEqual(res["request_id"], 105)
            self.assertEqual(res["number"], "CF-2026-0002")
            self.assertEqual(res["url"], "https://app.movewise.ru/requests/105")
            mock_client.set_route.assert_called_once()
            mock_client.update_request.assert_called_once()


if __name__ == "__main__":
    unittest.main()
