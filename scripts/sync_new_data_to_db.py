# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path

DB_PATH = Path(r"c:\Users\user\Fortis-way\db\fortisway.db")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# 1. Update company_knowledge with official requisites
cur.execute("""
INSERT OR REPLACE INTO company_knowledge (section, key_name, value_text, details_json)
VALUES (
    'Реквизиты',
    'bank_requisites_2026',
    'ООО «FORTISWAY», ИНН 313334329, ОКЭД 49410 (Грузоперевозки автотранспортом). Юр. адрес: г. Ташкент, Яшнабадский район, МСГ Тойтепа, ул. Садика Азимова, 3-й проезд, д. 20. Р/с: 20208000607538177001 в АКИБ «Ipak Yo’li», Чиланзарский филиал, МФО 01067. Директор: Юнусов Азизхон Рашитхонович. Тел: +998 93 555 51 11, +998 93 555 11 21.',
    '{"inn": "313334329", "oked": "49410", "account": "20208000607538177001", "bank": "АКИБ Ipak Yoli Чиланзарский ф-л", "mfo": "01067", "director": "Юнусов Азизхон Рашитхонович", "phones": ["+998 93 555 51 11", "+998 93 555 11 21"]}'
)
""")

# 2. Update documents_registry with new contract and plan
new_docs = [
    (
        "Договоры",
        "Договор перевозки FORTISWAY — AYTASLAR",
        "documents/Договоры/Договор_FORTISWAY_AYTASLAR.docx",
        "docx",
        45.0,
        "Договор на транспортно-экспедиционное обслуживание с международным турецким перевозчиком AYTASLAR."
    ),
    (
        "Схемы погрузки",
        "План погрузки оборудования 1ST ALTERNATIVE",
        "documents/Схемы_погрузки/1ST ALTERNATIVE.pdf",
        "pdf",
        294.5,
        "Схема и технический план размещения груза в полуприцепе (1st alternative)."
    )
]

for doc in new_docs:
    cur.execute("""
    INSERT OR REPLACE INTO documents_registry (category, title, file_path, file_format, file_size_kb, description)
    VALUES (?, ?, ?, ?, ?, ?)
    """, doc)

# 3. Update tariffs_routes with active routes and inquiries from today
new_routes = [
    (
        "Ташкент — Хайротон (нейтралка, Афганистан)",
        16500000.0,
        "UZS",
        0.0,
        16500000.0,
        15675000.0,
        "Зерно насыпью / мешки (партия 50 машин)",
        "Зерновоз спецтехника / термо-фура герметичная",
        "2-3 дня",
        "Таргет клиента: $620-$650 за рейс. Предложение перевозчика: 16.5 млн сум/борт (11 машин готово к подаче).",
        "Telegram @hermes_0078bot"
    ),
    (
        "Хоргос (Китай) — Ташкент (стандарт)",
        6800.0,
        "USD",
        0.0,
        6800.0,
        6460.0,
        "Генеральные грузы (18-22 т)",
        "Тент 92–96–105 куб (3 авто)",
        "5-7 дней",
        "Погрузка Хоргос, выгрузка Ташкент. Ставка $6 800 за борт.",
        "Telegram @hermes_0078bot"
    ),
    (
        "Хоргос (Китай) — Ташкент (тяжеловес)",
        8000.0,
        "USD",
        0.0,
        8000.0,
        7600.0,
        "Тяжеловесный груз (28 т)",
        "Спецтранспорт 6 осей, 105 куб",
        "5-7 дней",
        "Погрузка Хоргос, выгрузка Ташкент. Ставка $8 000.",
        "Telegram @hermes_0078bot"
    ),
    (
        "Ташкент — Германия (Борхен/город)",
        8000.0,
        "USD",
        0.0,
        8000.0,
        7600.0,
        "Текстиль (22 тонны)",
        "Тент непромокаемый",
        "14-18 дней",
        "Ставка $8 000, условие оплаты: 50% аванс.",
        "Telegram @hermes_0078bot"
    ),
    (
        "EXW Наманган — Минск (Беларусь)",
        None,
        "USD",
        0.0,
        None,
        None,
        "Постельное белье 100% хлопок (3 поддона, 2478 кг, 10.44 м3, ТН ВЭД 6302310009)",
        "Догруз / тент",
        "7-10 дней",
        "Запрос ставки на экспорт. Сертификат СТ-1 от поставщика.",
        "Telegram @hermes_0078bot"
    ),
    (
        "Ташкент — Москва (Химки)",
        None,
        "USD",
        0.0,
        None,
        None,
        "Почта (6-8 тонн)",
        "Рефрижератор",
        "5-7 дней",
        "Погрузка Сергели, затаможка Северный вокзал, выезд Яллама, выгрузка/растаможка в г. Химки.",
        "Telegram @hermes_0078bot"
    ),
    (
        "Ташкент — Текирдаг (Турция)",
        None,
        "USD",
        0.0,
        None,
        None,
        "Кабель (22 тонны)",
        "1 тент",
        "10-14 дней",
        "Растаможка Текирдаг. Оплата: перечисление (безнал). Контакт: +998977482979.",
        "Telegram @hermes_0078bot"
    )
]

for r in new_routes:
    cur.execute("""
    INSERT INTO tariffs_routes (route_name, rate, currency, vat_percent, rate_with_vat, rate_with_discount_5pct, cargo_type, vehicle_type, transit_days, conditions, source_doc)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, r)

# 4. Insert tasks into telegram_tasks
tasks = [
    ("Зерно Ташкент - Хайротон (50 машин): согласование ставки 650$ vs 16.5 млн сум с клиентом и автопарком", "completed"),
    ("Просчет ставки EXW Наманган - Минск на постельное белье (3 паллета, 2.5т)", "pending"),
    ("Поиск рефрижератора Ташкент - Москва (Химки) под почту 6-8т", "pending"),
    ("Подбор тента Ташкент - Текирдаг под кабель 22т по безналу", "pending"),
    ("Согласование тента Ташкент - Германия под текстиль 22т ($8000, 50% аванс)", "pending")
]

for t, st in tasks:
    cur.execute("""
    INSERT INTO telegram_tasks (created_at, task_text, status, result_text, completed_at)
    VALUES (datetime('now', 'localtime'), ?, ?, ?, CASE WHEN ? = 'completed' THEN datetime('now', 'localtime') ELSE NULL END)
    """, (t, st, "Обработано из чата" if st == "completed" else None, st))

conn.commit()
print("Successfully synced all new data into db/fortisway.db!")

cur.execute("SELECT COUNT(*) FROM tariffs_routes")
print("Total routes in tariffs_routes:", cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM documents_registry")
print("Total documents in documents_registry:", cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM company_knowledge")
print("Total records in company_knowledge:", cur.fetchone()[0])
cur.execute("SELECT COUNT(*) FROM telegram_tasks")
print("Total tasks in telegram_tasks:", cur.fetchone()[0])

conn.close()
