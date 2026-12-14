# -*- coding: utf-8 -*-
import unittest
from pathlib import Path

from scripts.push_all_cargos_to_crm import (
    ceil_uzs_500k,
    is_duplicate_request,
    load_ati_leads,
    load_chat_and_db_leads,
)

DB_PATH = Path(__file__).resolve().parent.parent / "db" / "fortisway.db"


class TestPushAllCargosToCrm(unittest.TestCase):
    def test_ceil_uzs_500k(self):
        self.assertEqual(ceil_uzs_500k(4500.0, 11987.89), 54_000_000)
        self.assertEqual(ceil_uzs_500k(4200.0, 11987.89), 50_500_000)
        self.assertEqual(ceil_uzs_500k(0.0, 11987.89), 0)

    def test_is_duplicate_request(self):
        existing = [
            {
                "number": "CF-2026-0007",
                "title": "Тяньцзинь → Ташкент (Юкоричирчик) / ТНП 20т",
                "direction": "Тяньцзинь → Ташкент",
                "cargo_name": "ТНП (генеральный груз)",
                "comment": "ATI: 785b0df7-e1ab-452a-9250-a29a60653f58",
            },
            {
                "number": "CF-2026-0002",
                "title": "Навои — Искендерун, Турция",
                "direction": "Навои — Искендерун (Турция)",
                "cargo_name": "Пряжа",
                "comment": "",
            },
        ]
        self.assertTrue(
            is_duplicate_request(
                {
                    "title": "Тяньцзинь (Китай) → Юкоричирчикский р-н / ТНП 20т",
                    "direction": "Тяньцзинь → Ташкент",
                    "cargo_name": "ТНП",
                    "ati_id": "785b0df7-e1ab-452a-9250-a29a60653f58",
                },
                existing,
            )
        )
        self.assertFalse(
            is_duplicate_request(
                {
                    "title": "Ташкент → Борхен (Германия) / Бытовая химия",
                    "direction": "Ташкент → Борхен (Германия)",
                    "cargo_name": "Бытовая химия",
                    "ati_id": None,
                },
                existing,
            )
        )

    def test_loaders_return_structured_leads(self):
        chat_leads = load_chat_and_db_leads(DB_PATH)
        ati_leads = load_ati_leads(DB_PATH)
        self.assertGreaterEqual(len(chat_leads), 18)
        self.assertGreaterEqual(len(ati_leads), 25)
        for item in chat_leads + ati_leads:
            self.assertTrue(item.get("title"))
            self.assertTrue(item.get("origin"))
            self.assertTrue(item.get("destination"))
            self.assertTrue(item.get("direction"))


if __name__ == "__main__":
    unittest.main()
