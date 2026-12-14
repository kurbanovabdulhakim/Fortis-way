# -*- coding: utf-8 -*-
import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.classify_carrier_reply import classify_carrier_reply, update_carrier_in_db
from scripts.route_lead_to_carriers import detect_lead_region, get_matching_carriers, format_lead_for_carriers


class TestCarrierRouting(unittest.TestCase):
    def test_classify_six_categories(self):
        self.assertEqual(classify_carrier_reply("Работаем только по Узбекистану, тенты")["region_category"], "UZBEKISTAN")
        self.assertEqual(classify_carrier_reply("Только Китай - Хоргос, Шанхай, контейнеры")["region_category"], "CHINA")
        self.assertEqual(classify_carrier_reply("Возим по СНГ, Россия и Казахстан, рефы")["region_category"], "CIS")
        self.assertEqual(classify_carrier_reply("Возим только в Европу, Германия и Польша, тенты")["region_category"], "EUROPE")
        self.assertEqual(classify_carrier_reply("Только Турция — Стамбул, Мерсин")["region_category"], "TURKEY")
        self.assertEqual(classify_carrier_reply("Работаем на международном уровне: Китай, СНГ, Европа, Турция")["region_category"], "INTERNATIONAL_ALL")

    def test_targeted_routing_selects_only_matching_carriers(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "test.db"
            conn = sqlite3.connect(db)
            conn.execute(
                """CREATE TABLE carrier_catalog (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company TEXT NOT NULL,
                    contact_name TEXT,
                    phone_digits TEXT NOT NULL UNIQUE,
                    region_category TEXT NOT NULL DEFAULT 'UNCLASSIFIED',
                    services TEXT DEFAULT '',
                    vehicle_types TEXT DEFAULT '',
                    whatsapp_status TEXT DEFAULT 'pending',
                    notes TEXT DEFAULT '',
                    updated_at TEXT
                )"""
            )
            conn.executemany(
                "INSERT INTO carrier_catalog (company, contact_name, phone_digits, region_category) VALUES (?, ?, ?, ?)",
                [
                    ("UzLocal", "Ali", "998901111111", "UZBEKISTAN"),
                    ("ChinaExpress", "Li", "998902222222", "CHINA"),
                    ("CisTrans", "Ivan", "998903333333", "CIS"),
                    ("EuroLine", "Hans", "998905555555", "EUROPE"),
                    ("TurkTrans", "Mehmet", "998906666666", "TURKEY"),
                    ("GlobalWay", "Max", "998904444444", "INTERNATIONAL_ALL"),
                ],
            )
            conn.commit()
            conn.close()

            region = detect_lead_region("Шанхай - Ташкент, оборудование 20т")
            self.assertEqual(region, "CHINA")
            matched = get_matching_carriers(region, db_path=db)
            companies = {m["company"] for m in matched}
            self.assertEqual(companies, {"ChinaExpress", "GlobalWay"})

            self.assertEqual(detect_lead_region("Ташкент - Берлин (Германия), 20т"), "EUROPE")
            self.assertEqual({m["company"] for m in get_matching_carriers("EUROPE", db_path=db)}, {"EuroLine", "GlobalWay"})

            self.assertEqual(detect_lead_region("Ташкент - Стамбул (Турция), кабель 22т"), "TURKEY")
            self.assertEqual({m["company"] for m in get_matching_carriers("TURKEY", db_path=db)}, {"TurkTrans", "GlobalWay"})

            update_carrier_in_db("998901111111", "Теперь возим и по СНГ и в Китай и в Европу, тент", db_path=db)
            matched_after = get_matching_carriers("CHINA", db_path=db)
            self.assertIn("UzLocal", {m["company"] for m in matched_after})

    def test_format_lead_for_carriers(self):
        msg = format_lead_for_carriers("Ташкент - Германия, груз Текстиль 22т")
        self.assertIn("Ташкент → Германия", msg)
        self.assertIn("Текстиль", msg)
        self.assertIn("22.0 т", msg)


if __name__ == "__main__":
    unittest.main()
