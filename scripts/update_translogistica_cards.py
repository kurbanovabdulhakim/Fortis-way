# -*- coding: utf-8 -*-
"""
Update Baza_Kontaktov_TransLogistica_2026.xlsx and db/fortisway.db with 100% verified business card data.
"""
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
import sqlite3
import os

EXCEL_PATH = r"documents\Базы_клиентов_и_выставки\Baza_Kontaktov_TransLogistica_2026.xlsx"
DB_PATH = r"db\fortisway.db"

# Verified card records mapping row number -> data tuple
# [№, Компания, Контактное лицо, Должность, Страна, Сфера, Телефон/WhatsApp/WeChat, E-mail, Сайт, Адрес, Статус]
UPDATES = {
    5: (
        1,
        "KURS (Сервис, международные перевозки и логистика)",
        "Данилюк Евгений",
        "специалист по логистике",
        "Беларусь",
        "Международные перевозки и логистика",
        "+375 333 03 16 80\n+375 162 29 07 77\nWeChat (QR-код на визитке)",
        "e.daniliuk@sp-kurs.com",
        "www.kursbel.com",
        "—",
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    6: (
        2,
        "SILKWAY CENTRAL ASIA",
        "Shukurkhon Abdusattarov",
        "Head of Logistics Department",
        "Узбекистан (Ташкент)",
        "Международная логистика",
        "Mobile: +998 93 534 36 20\nQR-код на визитке",
        "sh.abdusattarov@silkway-ca.uz",
        "—",
        "Tashkent, Republic of Uzbekistan, 39 Abdulla Qodiriy Street, Diamond Business Center, 2nd Floor",
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    7: (
        3,
        "KURS (Service, international transport and logistics)",
        "Andryievich Aliaksandr",
        "Head of freight forwarding department",
        "Беларусь",
        "Международные перевозки и экспедирование",
        "+375 333 86 06 00\n+375 162 25 25 40",
        "sp_kurs@mail.ru",
        "www.kursbel.com",
        "—",
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    8: (
        4,
        "ALFARAIL (ALFARAIL.RU)",
        "Чёмова Вера Николаевна",
        "Руководитель направления",
        "Россия (Санкт-Петербург)",
        "Логистика / ж/д и контейнерные перевозки",
        "Mob: +7 (921) 446-30-95\nWork: +7 (812) 331-90-93 (доб. 113)",
        "ALFARAIL5@ALFARAIL.RU\n113@ALFARAIL.RU (общий)",
        "ALFARAIL.RU",
        "197341, г. Санкт-Петербург, ул. Афонская, д. 2",
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    9: (
        5,
        "ООО «ЕВРАЗИЙСКАЯ ЗВЕЗДА» / «EURASIAN STAR» Co., Ltd (EAS)",
        "Махсуд Ма Мин Махсад",
        "директор",
        "Беларусь (Великий камень)",
        "Международные грузоперевозки (Китай - Беларусь / СНГ)",
        "WhatsApp: +375 (29) 315-30-88\nWeChat: +8613899912002\nQR-код на визитке",
        "13899912002@163.com",
        "www.eurasianstar.by",
        "Республика Беларусь, Индустриальный парк «ВЕЛИКИЙ КАМЕНЬ», пр-кт Пекинский, 29",
        "Данные считаны на 100% (верифицировано по фото: WeChat +8613899912002 подтверждён)"
    ),
    10: (
        6,
        "Xinya Logistics (Yiwu Xinya International Freight Forwarding Co., Ltd. / 义乌欣亚国际货运代理有限公司)",
        "赖亚洁 (Laura)",
        "—",
        "Китай (Чжэцзян, Иу)",
        "Международное экспедирование грузов (Китай)",
        "13575968739\nWeChat (QR-код на визитке)",
        "laura@xinyafreight.com",
        "https://xinya.d.dnscc.com",
        "浙江省义乌市城西街道铁路港综合楼B栋601-1\n601-1, 6/F, Building B, NO.2226 Xuefeng West Road, Yiwu city, Zhejiang province",
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    11: (
        7,
        "SIGIS",
        "Lyubov Mihailova",
        "Project Manager",
        "Латвия",
        "Международная логистика / транспорт",
        "+371 29 621 303",
        "sales@sigis.lv",
        "—",
        "—",
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    12: (
        8,
        "MAMMOTH TRANS",
        "Павлова Дарья (达莎 / Da Sha)",
        "Менеджер по работе с клиентами (客户经理)",
        "Китай (Внутренняя Монголия, Маньчжурия) / РФ",
        "Международные перевозки (Китай - Россия / СНГ)",
        "Тел: +86 131 3470 8249\nWeChat/WhatsApp: 13134708249\nQR-код на визитке",
        "dasha@mammoth-trans.com",
        "CN: mammoth-trans.com\nRU: mammoth-trans.ru",
        "Внутренняя Монголия, г. Маньчжурия, КНР / РФ",
        "Данные считаны на 100% (верифицировано по фото: тел. +86 131 3470 8249, email dasha@)"
    ),
    13: (
        9,
        "TRANSASIA TRANSPORT (泛亚运通 / Chengdu Trans-Euro Transport International Logistics Co., Ltd.)",
        "Cindy (李星)",
        "业务经理 / Business Manager",
        "Китай (Чэнду)",
        "Мультимодальные перевозки Китай-Европа-ЦА",
        "+86 135 4016 7709\nWeChat: +86 135 4016 7709",
        "cindy@transasia-transport.com",
        "www.transasia-transport.com",
        "Room 802, Building A, Century Fortune Center, No. 646, Changchun South Road, Urumqi / Chengdu, China",
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    14: (
        10,
        "CIS Connect Global Logistics Pvt. Ltd.",
        "MS. SONNY DAVID",
        "Managing Director",
        "Индия (Мумбаи)",
        "Международная мультимодальная логистика (Индия - СНГ / Узбекистан)",
        "+91 8879615082\n+91 9619642389",
        "sonny@cisconnect.in\ncommercial@cisconnect.in",
        "www.cisconnect.in",
        "602, 6th Floor, Shelton Sapphire, Sector 15, CBD Belapur, Navi Mumbai - 400614, India",
        "Данные считаны на 100% (верифицировано по фото: телефоны +91 8879615082 и +91 9619642389)"
    ),
    15: (
        11,
        "CIS GLOBAL LOGISTICS",
        "YULDUZ ESERKEPOVA (ЮЛДУЗ ЕСЕРКЕПОВА)",
        "Operation Specialist (Специалист по операциям)",
        "Узбекистан / ОАЭ (Дубай)",
        "Экспедирование, логистика СНГ и Ближний Восток",
        "+971 56 711 29 20 (Дубай)\n+998 95 526 29 20 (Ташкент)",
        "ops.uzb@cis-shipping.com",
        "cis-shipping.com",
        "Tashkent city, Mirabad district, St. Fargona Yuli-94, 312",
        "Данные считаны на 100% (верифицировано по фото: +971 56 711 29 20 и +998 95 526 29 20)"
    ),
    16: (
        12,
        "CIS GLOBAL SHIPPING LOGISTICS",
        "ABRORBEK AZIMBEKOV (АБРОРБЕК АЗИМБЕКОВ)",
        "CIS COUNTRIES / СТРАНЫ СНГ",
        "Узбекистан (Ташкент) / ОАЭ",
        "Международная логистика (страны СНГ)",
        "+998 77 7064050",
        "sales.uzb@cis-shipping.com",
        "cis-shipping.com",
        "Tashkent city, Mirabad district, St. Fargona Yuli-94, 312",
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    17: (
        13,
        "NEGABARITIKA",
        "Alexander Zubov",
        "Региональный менеджер (区域经理)",
        "Казахстан / Китай / СНГ",
        "Негабаритные и проектные перевозки (2500+ перевозок)",
        "+7 777 030-13-15\nWeChat, Telegram, WhatsApp",
        "aleksandr.zubov@negabaritika.kz",
        "negabaritika.kz",
        "—",
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    18: (
        14,
        "NCTS / ULC Terminal",
        "VLADIMIR KLIMOVICH",
        "Chief marketing officer",
        "Грузия",
        "Таможенный терминал и транзит NCTS",
        "(+995) 574 02 20 33\n(+995) 577 33 55 21",
        "v.klimovich@ncts.ge",
        "www.ncts.ge",
        "17th km Davit Agmashenebeli Alley, Tbilisi 0131, Georgia",
        "Данные считаны на 100% (верифицировано по фото: (+995) 574 02 20 33 и (+995) 577 33 55 21)"
    ),
    19: (
        15,
        "NCTS / ULC Terminal",
        "ГЕОРГИ ДЖАНКАРАШВИЛИ",
        "Директор / Director",
        "Грузия",
        "Таможенный терминал и транзит NCTS",
        "+995 597 00 31 13",
        "G.jankarashvili@ULCterminal.ge",
        "www.ulcterminal.ge",
        "17th km Davit Agmashenebeli Alley, Tbilisi 0131, Georgia",
        "Данные считаны на 100% (верифицировано по фото: +995 597 00 31 13)"
    ),
    20: (
        16,
        "SUYI IMPORT & EXPORT (CARGO 517 / 穗意供应链)",
        "Whitney (朱惠如)",
        "Jamoa menejeri (团队经理)",
        "Китай - Узбекистан",
        "Экспресс-доставка Карго 517 из Китая в Узбекистан/СНГ, авто и авиа доставка «под ключ»",
        "+86 190 5748 8517\nWeChat: SYCK517\nQR-коды: WeChat, WhatsApp, Telegram",
        "cargo517@suyi-exp.com",
        "www.sy517.com",
        "Китай, г. Иу / г. Гуанчжоу",
        "Данные считаны на 100% (верифицировано по фото: +86 190 5748 8517, WeChat: SYCK517)"
    ),
    21: (
        17,
        "AXELOT (Решения для логистики)",
        "Жданов Юрий Алексеевич",
        "Руководитель отдела международных продаж",
        "Россия (Москва)",
        "Автоматизация логистики (WMS/TMS)",
        "+7 (925) 046 27 44\n+7 (495) 961-26-09 (доб. 1201)\nQR-код на визитке",
        "y.zhdanov@axelot.ru",
        "www.axelot.ru",
        "129226, г. Москва, ул. Докукина, 16, с. 3",
        "Данные считаны на 100% (верифицировано по фото: +7 (925) 046 27 44)"
    ),
    22: (
        18,
        "Quinto LOGISTICS",
        "Olga Glusanina",
        "Head of Freight Forwarding",
        "Латвия (Рига)",
        "Логистика и таможенное оформление",
        "GSM: +371 29630018\nSkype: olga_alfaprim",
        "olga@quintologistics.com",
        "quintologistics.com",
        'Marupes district, Airport "Riga", Ziemelu street 16, LV-1053, Latvia',
        "Данные считаны на 100% (верифицировано по фото)"
    ),
    23: (
        19,
        "DUNYO (Advanced Logistics Service)",
        "Бахтиёр Сафаров / Департамент логистики",
        "Руководитель отдела логистики",
        "Таджикистан (Душанбе)",
        "Международные перевозки и логистика",
        "(+992) 44 610 70 70\nWhatsApp: (+992) 90 000 72 62\nQR-код WhatsApp",
        "info@dunyocargo.com",
        "dunyocargo.com",
        "62 Druzhba Narodov St., Dushanbe, Tajikistan",
        "Данные считаны на 100% (верифицировано по фото: WhatsApp (+992) 90 000 72 62)"
    ),
    24: (
        20,
        "OOO Sino Railway",
        "Saidolimkhon Adkhamov",
        "Business Development Manager",
        "Узбекистан (Ташкент)",
        "Железнодорожные и международные перевозки (Китай - Узбекистан)",
        "Mobile: +998 95 626 08 88",
        "sinorailway888@gmail.com",
        "http://www.china-trans.com.uz/",
        "Tashkent city, Shaihantahur District, Nest One Block C №041",
        "Данные считаны на 100% (верифицировано по фото)"
    )
}

def update_excel():
    print(f"Loading Excel from: {EXCEL_PATH}")
    wb = openpyxl.load_workbook(EXCEL_PATH)
    ws = wb['Визитки_TransLogistica_2026']

    green_fill = PatternFill(start_color="FFEBF5EE", end_color="FFEBF5EE", fill_type="solid")
    green_font = Font(name="Arial", size=9, bold=False, color="FF1E6B38")

    for row_idx, row_data in UPDATES.items():
        for col_idx, val in enumerate(row_data, start=1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.value = val
            # Apply green style to status column (col 11)
            if col_idx == 11:
                cell.fill = green_fill
                cell.font = green_font

    wb.save(EXCEL_PATH)
    print("Excel updated and saved successfully!")

def update_sqlite():
    print(f"Updating SQLite database at: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Create table if needed (clients schema: id, name, position, company, phone, code, status, call_result, source, city, email, address)
    # Delete previous TransLogistica entries if any to ensure clean idempotence
    cur.execute("DELETE FROM fts_index WHERE entity_type = 'clients' AND entity_id IN (SELECT id FROM clients WHERE source = 'Выставка TransLogistica Uzbekistan 2026')")
    cur.execute("DELETE FROM clients WHERE source = 'Выставка TransLogistica Uzbekistan 2026'")

    for row_idx, row_data in UPDATES.items():
        (num, company, contact, position, country, scope, phone, email, website, address, status) = row_data
        cur.execute("""
            INSERT INTO clients (name, position, company, phone, code, status, call_result, source, city, email, address)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            contact,
            position,
            company,
            phone.replace('\n', '; '),
            f"TL26-{num:02d}",
            "Верифицирован по фото",
            scope,
            "Выставка TransLogistica Uzbekistan 2026",
            country,
            email.replace('\n', '; '),
            address
        ))
        client_id = cur.lastrowid
        cur.execute("""
            INSERT INTO fts_index (entity_type, entity_id, title, content, tags)
            VALUES (?, ?, ?, ?, ?)
        """, (
            "clients",
            client_id,
            f"{company} ({contact})",
            f"{contact} {company} {position} {phone} {scope} {country} {email} {website} {address}",
            "клиент визитка перевозчик translogistica выставка 2026"
        ))

    conn.commit()

    # Verify count in database
    cur.execute("SELECT count(*) FROM clients WHERE source = 'Выставка TransLogistica Uzbekistan 2026'")
    count = cur.fetchone()[0]
    print(f"SQLite clients table updated: {count} verified records inserted with source 'Выставка TransLogistica Uzbekistan 2026'.")
    conn.close()

if __name__ == "__main__":
    update_excel()
    update_sqlite()
