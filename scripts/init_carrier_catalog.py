# -*- coding: utf-8 -*-
"""
Initializes and seeds the `carrier_catalog` table in db/fortisway.db
from База перевозчиков.xlsx (idempotent).
"""

import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.config import DEFAULT_DB_PATH
from scripts.whatsapp_broadcast import load_contacts_from_excel


def init_carrier_catalog(db_path: Path = DEFAULT_DB_PATH) -> dict:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS carrier_catalog (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            contact_name TEXT,
            phone_digits TEXT NOT NULL UNIQUE,
            region_category TEXT NOT NULL DEFAULT 'UNCLASSIFIED',
            services TEXT DEFAULT '',
            vehicle_types TEXT DEFAULT '',
            whatsapp_status TEXT DEFAULT 'pending',
            notes TEXT DEFAULT '',
            updated_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
        """
    )
    cur.execute("CREATE INDEX IF NOT EXISTS idx_carrier_region ON carrier_catalog(region_category)")

    contacts = load_contacts_from_excel()
    inserted = 0
    for c in contacts:
        cur.execute(
            """
            INSERT OR IGNORE INTO carrier_catalog (company, contact_name, phone_digits, region_category)
            VALUES (?, ?, ?, 'UNCLASSIFIED')
            """,
            (c["company"] or c["name"], c["name"], c["digits"]),
        )
        if cur.rowcount > 0:
            inserted += 1

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM carrier_catalog")
    total = cur.fetchone()[0]
    conn.close()
    return {"inserted": inserted, "total": total}


if __name__ == "__main__":
    res = init_carrier_catalog()
    print(f"Carrier catalog initialized: +{res['inserted']} new, total={res['total']}")
