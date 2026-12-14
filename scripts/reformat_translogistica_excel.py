# -*- coding: utf-8 -*-
"""
Reformat and upgrade Baza_Kontaktov_TransLogistica_2026.xlsx with:
- Dedicated columns: Mobile Phone, Extra Mobile, Landline/Office Phone, WhatsApp, WeChat/Telegram
- One-click click-to-call hyperlinks (=HYPERLINK("tel:+...", "📞 +..."))
- One-click WhatsApp links (=HYPERLINK("https://wa.me/...", "💬 +..."))
- One-click Email and Website links
- Professional visual styling with FortisWay navy & teal headers, alternating zebra fills, crisp borders
- Updated formulas for stats and 'Сводка_по_странам'
"""

import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import os

EXCEL_PATH = r"documents\Базы_клиентов_и_выставки\Baza_Kontaktov_TransLogistica_2026.xlsx"

RECORDS = [
    {
        "num": 1,
        "company": "KURS (Сервис, международные перевозки и логистика)",
        "contact": "Данилюк Евгений",
        "position": "специалист по логистике",
        "country": "Беларусь",
        "sphere": "Международные перевозки и логистика",
        "mob_tel": "+375333031680",
        "mob_display": "📞 +375 33 303-16-80 (МТС Беларусь)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": "+375162290777",
        "work_display": "☎️ +375 162 29-07-77 (Офис Брест)",
        "wa_link": None,
        "wa_display": "—",
        "other_comms": "WeChat (QR-код на визитке)",
        "email": "e.daniliuk@sp-kurs.com",
        "website": "www.kursbel.com",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 2,
        "company": "SILKWAY CENTRAL ASIA",
        "contact": "Shukurkhon Abdusattarov",
        "position": "Head of Logistics Department",
        "country": "Узбекистан (Ташкент)",
        "sphere": "Международная логистика",
        "mob_tel": "+998935343620",
        "mob_display": "📞 +998 93 534-36-20 (Ташкент, Ucell)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/998935343620",
        "wa_display": "💬 +998 93 534-36-20",
        "other_comms": "QR-код на визитке (vCard)",
        "email": "sh.abdusattarov@silkway-ca.uz",
        "website": "—",
        "address": "Tashkent, Republic of Uzbekistan, 39 Abdulla Qodiriy Street, Diamond Business Center, 2nd Floor",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 3,
        "company": "KURS (Service, international transport and logistics)",
        "contact": "Andryievich Aliaksandr",
        "position": "Head of freight forwarding department",
        "country": "Беларусь",
        "sphere": "Международные перевозки и экспедирование",
        "mob_tel": "+375333860600",
        "mob_display": "📞 +375 33 386-06-00 (МТС Беларусь)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": "+375162252540",
        "work_display": "☎️ +375 162 25-25-40 (Офис Брест)",
        "wa_link": None,
        "wa_display": "—",
        "other_comms": "—",
        "email": "sp_kurs@mail.ru",
        "website": "www.kursbel.com",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 4,
        "company": "ALFARAIL (ALFARAIL.RU)",
        "contact": "Чёмова Вера Николаевна",
        "position": "Руководитель направления",
        "country": "Россия (Санкт-Петербург)",
        "sphere": "Логистика / ж/д и контейнерные перевозки",
        "mob_tel": "+79214463095",
        "mob_display": "📞 +7 (921) 446-30-95 (СПб, МегаФон)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": "+78123319093",
        "work_display": "☎️ +7 (812) 331-90-93 (доб. 113, СПб)",
        "wa_link": "https://wa.me/79214463095",
        "wa_display": "💬 +7 (921) 446-30-95",
        "other_comms": "—",
        "email": "ALFARAIL5@ALFARAIL.RU\n113@ALFARAIL.RU (общий)",
        "website": "ALFARAIL.RU",
        "address": "197341, г. Санкт-Петербург, ул. Афонская, д. 2",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 5,
        "company": "ООО «ЕВРАЗИЙСКАЯ ЗВЕЗДА» / «EURASIAN STAR» Co., Ltd (EAS)",
        "contact": "Махсуд Ма Мин Махсад",
        "position": "директор",
        "country": "Беларусь (Великий камень)",
        "sphere": "Международные грузоперевозки (Китай - Беларусь / СНГ)",
        "mob_tel": "+375293153088",
        "mob_display": "📞 +375 (29) 315-30-88 (Беларусь А1)",
        "mob2_tel": "+8613899912002",
        "mob2_display": "📞 +86 138 9991 2002 (Китай)",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/375293153088",
        "wa_display": "💬 +375 (29) 315-30-88",
        "other_comms": "WeChat ID: +8613899912002 (QR-код)",
        "email": "13899912002@163.com",
        "website": "www.eurasianstar.by",
        "address": "Республика Беларусь, Индустриальный парк «ВЕЛИКИЙ КАМЕНЬ», пр-кт Пекинский, 29",
        "status": "Данные считаны на 100% (верифицировано по фото: WeChat +8613899912002 подтверждён)"
    },
    {
        "num": 6,
        "company": "Xinya Logistics (Yiwu Xinya International Freight Forwarding Co., Ltd. / 义乌欣亚国际货运代理有限公司)",
        "contact": "赖亚洁 (Laura)",
        "position": "—",
        "country": "Китай (Чжэцзян, Иу)",
        "sphere": "Международное экспедирование грузов (Китай)",
        "mob_tel": "+8613575968739",
        "mob_display": "📞 +86 135 7596 8739 (Китай, Иу)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": None,
        "wa_display": "—",
        "other_comms": "WeChat (QR-код на визитке / 13575968739)",
        "email": "laura@xinyafreight.com",
        "website": "https://xinya.d.dnscc.com",
        "address": "浙江省义乌市城西街道铁路港综合楼B栋601-1\n601-1, 6/F, Building B, NO.2226 Xuefeng West Road, Yiwu city, Zhejiang province",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 7,
        "company": "SIGIS",
        "contact": "Lyubov Mihailova",
        "position": "Project Manager",
        "country": "Латвия",
        "sphere": "Международная логистика / транспорт",
        "mob_tel": "+37129621303",
        "mob_display": "📞 +371 29 621 303 (Латвия, Рига)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/37129621303",
        "wa_display": "💬 +371 29 621 303",
        "other_comms": "—",
        "email": "sales@sigis.lv",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 8,
        "company": "MAMMOTH TRANS",
        "contact": "Павлова Дарья (达莎 / Da Sha)",
        "position": "Менеджер по работе с клиентами (客户经理)",
        "country": "Китай (Внутренняя Монголия, Маньчжурия) / РФ",
        "sphere": "Международные перевозки (Китай - Россия / СНГ)",
        "mob_tel": "+8613134708249",
        "mob_display": "📞 +86 131 3470 8249 (Китай, Маньчжурия)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/8613134708249",
        "wa_display": "💬 +86 131 3470 8249",
        "other_comms": "WeChat: 13134708249 (QR-код)",
        "email": "dasha@mammoth-trans.com",
        "website": "CN: mammoth-trans.com\nRU: mammoth-trans.ru",
        "address": "Внутренняя Монголия, г. Маньчжурия, КНР / РФ",
        "status": "Данные считаны на 100% (верифицировано по фото: тел. +86 131 3470 8249, email dasha@)"
    },
    {
        "num": 9,
        "company": "TRANSASIA TRANSPORT (泛亚运通 / Chengdu Trans-Euro Transport International Logistics Co., Ltd.)",
        "contact": "Cindy (李星)",
        "position": "业务经理 / Business Manager",
        "country": "Китай (Чэнду)",
        "sphere": "Мультимодальные перевозки Китай-Европа-ЦА",
        "mob_tel": "+8613540167709",
        "mob_display": "📞 +86 135 4016 7709 (Китай, Чэнду)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": None,
        "wa_display": "—",
        "other_comms": "WeChat: +86 135 4016 7709",
        "email": "cindy@transasia-transport.com",
        "website": "www.transasia-transport.com",
        "address": "Room 802, Building A, Century Fortune Center, No. 646, Changchun South Road, Urumqi / Chengdu, China",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 10,
        "company": "CIS Connect Global Logistics Pvt. Ltd.",
        "contact": "MS. SONNY DAVID",
        "position": "Managing Director",
        "country": "Индия (Мумбаи)",
        "sphere": "Международная мультимодальная логистика (Индия - СНГ / Узбекистан)",
        "mob_tel": "+918879615082",
        "mob_display": "📞 +91 88796 15082 (Индия, Мумбаи)",
        "mob2_tel": "+919619642389",
        "mob2_display": "📞 +91 96196 42389 (Индия, Мумбаи)",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/918879615082",
        "wa_display": "💬 +91 88796 15082",
        "other_comms": "—",
        "email": "sonny@cisconnect.in\ncommercial@cisconnect.in",
        "website": "www.cisconnect.in",
        "address": "602, 6th Floor, Shelton Sapphire, Sector 15, CBD Belapur, Navi Mumbai - 400614, India",
        "status": "Данные считаны на 100% (верифицировано по фото: телефоны +91 8879615082 и +91 9619642389)"
    },
    {
        "num": 11,
        "company": "CIS GLOBAL LOGISTICS",
        "contact": "YULDUZ ESERKEPOVA (ЮЛДУЗ ЕСЕРКЕПОВА)",
        "position": "—",
        "country": "Узбекистан / ОАЭ (Дубай)",
        "sphere": "Международная логистика (ОАЭ / СНГ)",
        "mob_tel": "+971567112920",
        "mob_display": "📞 +971 56 711 29 20 (ОАЭ, Дубай)",
        "mob2_tel": "+998955262920",
        "mob2_display": "📞 +998 95 526 29 20 (Ташкент, Uztelecom)",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/971567112920",
        "wa_display": "💬 +971 56 711 29 20",
        "other_comms": "—",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 12,
        "company": "CIS GLOBAL SHIPPING LOGISTICS",
        "contact": "ABRORBEK AZIMBEKOV (АБРОРБЕК АЗИМБЕКОВ)",
        "position": "—",
        "country": "Узбекистан (Ташкент) / ОАЭ",
        "sphere": "Международная морская и мультимодальная логистика",
        "mob_tel": "+998777064050",
        "mob_display": "📞 +998 77 706-40-50 (Ташкент, Humans)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/998777064050",
        "wa_display": "💬 +998 77 706-40-50",
        "other_comms": "—",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 13,
        "company": "NEGABARITIKA",
        "contact": "Alexander Zubov",
        "position": "—",
        "country": "Казахстан / Китай / СНГ",
        "sphere": "Негабаритные и тяжеловесные перевозки",
        "mob_tel": "+77770301315",
        "mob_display": "📞 +7 (777) 030-13-15 (Казахстан, Beeline)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/77770301315",
        "wa_display": "💬 +7 (777) 030-13-15",
        "other_comms": "WeChat, Telegram (+7 777 030-13-15)",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 14,
        "company": "NCTS / ULC Terminal",
        "contact": "VLADIMIR KLIMOVICH",
        "position": "—",
        "country": "Грузия",
        "sphere": "Терминальные услуги / экспедирование (Грузия)",
        "mob_tel": "+995574022033",
        "mob_display": "📞 +995 574 02 20 33 (Грузия, Magti)",
        "mob2_tel": "+995577335521",
        "mob2_display": "📞 +995 577 33 55 21 (Грузия, Magti)",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/995574022033",
        "wa_display": "💬 +995 574 02 20 33",
        "other_comms": "—",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 15,
        "company": "NCTS / ULC Terminal",
        "contact": "ГЕОРГИ ДЖАНКАРАШВИЛИ",
        "position": "—",
        "country": "Грузия",
        "sphere": "Терминальные услуги / экспедирование (Грузия)",
        "mob_tel": "+995597003113",
        "mob_display": "📞 +995 597 00 31 13 (Грузия, Silknet)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/995597003113",
        "wa_display": "💬 +995 597 00 31 13",
        "other_comms": "—",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 16,
        "company": "SUYI IMPORT & EXPORT (CARGO 517 / 穗意供应链)",
        "contact": "Whitney (朱惠如)",
        "position": "—",
        "country": "Китай - Узбекистан",
        "sphere": "Международные грузоперевозки Китай-Узбекистан",
        "mob_tel": "+8619057488517",
        "mob_display": "📞 +86 190 5748 8517 (Китай)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/8619057488517",
        "wa_display": "💬 +86 190 5748 8517",
        "other_comms": "WeChat ID: SYCK517 (QR-коды TG, WA, WeChat)",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 17,
        "company": "AXELOT (Решения для логистики)",
        "contact": "Жданов Юрий Алексеевич",
        "position": "—",
        "country": "Россия (Москва)",
        "sphere": "Автоматизация логистики / WMS / TMS",
        "mob_tel": "+79250462744",
        "mob_display": "📞 +7 (925) 046-27-44 (Москва, МегаФон)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": "+74959612609",
        "work_display": "☎️ +7 (495) 961-26-09 (доб. 1201, Москва)",
        "wa_link": "https://wa.me/79250462744",
        "wa_display": "💬 +7 (925) 046-27-44",
        "other_comms": "QR-код на визитке",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 18,
        "company": "Quinto LOGISTICS",
        "contact": "Olga Glusanina",
        "position": "—",
        "country": "Латвия (Рига)",
        "sphere": "Международная логистика (Балтия / Европа)",
        "mob_tel": "+37129630018",
        "mob_display": "📞 +371 29 630 018 (Латвия, Рига)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/37129630018",
        "wa_display": "💬 +371 29 630 018",
        "other_comms": "Skype: olga_alfaprim",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 19,
        "company": "DUNYO (Advanced Logistics Service)",
        "contact": "Бахтиёр Сафаров / Департамент логистики",
        "position": "—",
        "country": "Таджикистан (Душанбе)",
        "sphere": "Международные перевозки (Таджикистан / СНГ)",
        "mob_tel": "+992900007262",
        "mob_display": "📞 +992 90 000-72-62 (Таджикистан, МегаФон)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": "+992446107070",
        "work_display": "☎️ +992 44 610-70-70 (Офис Душанбе)",
        "wa_link": "https://wa.me/992900007262",
        "wa_display": "💬 +992 90 000-72-62",
        "other_comms": "QR-код WhatsApp",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    },
    {
        "num": 20,
        "company": "OOO Sino Railway",
        "contact": "Saidolimkhon Adkhamov",
        "position": "—",
        "country": "Узбекистан (Ташкент)",
        "sphere": "Ж/д логистика (Узбекистан - Китай / СНГ)",
        "mob_tel": "+998956260888",
        "mob_display": "📞 +998 95 626-08-88 (Ташкент, Uztelecom)",
        "mob2_tel": None,
        "mob2_display": "—",
        "work_tel": None,
        "work_display": "—",
        "wa_link": "https://wa.me/998956260888",
        "wa_display": "💬 +998 95 626-08-88",
        "other_comms": "—",
        "email": "—",
        "website": "—",
        "address": "—",
        "status": "Данные считаны на 100% (верифицировано по фото)"
    }
]

def main():
    wb = openpyxl.load_workbook(EXCEL_PATH)
    ws = wb["Визитки_TransLogistica_2026"]
    
    # Unmerge any old merges in rows 2, 3
    for mr in list(ws.merged_cells.ranges):
        if mr.min_row in (2, 3):
            ws.unmerge_cells(str(mr))

    # Clear old data in rows 4..30
    for r in range(4, 35):
        for c in range(1, 20):
            ws.cell(r, c).value = None
            ws.cell(r, c).fill = PatternFill(fill_type=None)
            ws.cell(r, c).border = Border()

    # 1. Row 2: Title Banner (A2:O2)
    ws.merge_cells("A2:O2")
    title_cell = ws.cell(2, 1)
    title_cell.value = "БАЗА КОНТАКТОВ ПЕРЕВОЗЧИКОВ — ВЫСТАВКА TRANSLOGISTICA UZBEKISTAN 2026"
    title_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    title_font = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    title_align = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 34

    for col in range(1, 16):
        c = ws.cell(2, col)
        c.fill = title_fill
        c.font = title_font
        c.alignment = title_align

    # 2. Row 3: Stats Summary Bar
    # A3:E3: Label 1
    # F3: CountA
    # G3:H3: Label 2
    # I3: CountIf fully parsed
    # J3:K3: Label 3
    # L3: CountIf needs check
    # M3:O3: Nav link
    ws.merge_cells("A3:E3")
    ws.cell(3, 1).value = "Дата сбора визиток: 10.11.2026  |  Всего контактов в базе:"
    ws.cell(3, 6).value = "=COUNTA(B5:B24)"

    ws.merge_cells("G3:H3")
    ws.cell(3, 7).value = "Считаны полностью:"
    ws.cell(3, 9).value = '=COUNTIF(O5:O24, "Данные считаны*")'

    ws.merge_cells("J3:K3")
    ws.cell(3, 10).value = "Требуют уточнения:"
    ws.cell(3, 12).value = '=COUNTIF(O5:O24, "Требует уточнения*")'

    ws.merge_cells("M3:O3")
    ws.cell(3, 13).value = "📊 См. вкладку «Сводка_по_странам»"

    stats_fill = PatternFill(start_color="E9ECEF", end_color="E9ECEF", fill_type="solid")
    stats_font = Font(name="Calibri", size=10, bold=True, color="333333")
    stats_num_font = Font(name="Calibri", size=10, bold=True, color="004B87")
    ws.row_dimensions[3].height = 24

    thin_border_side = Side(border_style="thin", color="CCCCCC")
    thin_border = Border(left=thin_border_side, right=thin_border_side, top=thin_border_side, bottom=thin_border_side)

    for col in range(1, 16):
        c = ws.cell(3, col)
        c.fill = stats_fill
        c.border = thin_border
        if col in (6, 9, 12):
            c.font = stats_num_font
            c.alignment = Alignment(horizontal="center", vertical="center")
        else:
            c.font = stats_font
            c.alignment = Alignment(horizontal="center", vertical="center")

    # 3. Row 4: Column Headers
    HEADERS = [
        ("№", 5, "1B365D"),
        ("Компания / Бренд", 34, "1B365D"),
        ("Контактное лицо (ФИО / Имя)", 28, "1B365D"),
        ("Должность", 26, "1B365D"),
        ("Страна / Регион", 22, "1B365D"),
        ("Сфера деятельности / Направления", 36, "1B365D"),
        ("📱 Мобильный (1 клик)", 28, "0F4C81"),
        ("📱 Доп. мобильный", 24, "0F4C81"),
        ("☎️ Городской / Офис (1 клик)", 28, "005F73"),
        ("💬 WhatsApp (1 клик)", 22, "198754"),
        ("🌐 WeChat / Telegram / Связь", 30, "495057"),
        ("E-mail", 30, "1B365D"),
        ("Веб-сайт", 22, "1B365D"),
        ("Адрес офиса", 45, "1B365D"),
        ("Статус / Примечания", 35, "1B365D"),
    ]

    ws.row_dimensions[4].height = 32

    for col_idx, (header_text, col_width, bg_color) in enumerate(HEADERS, start=1):
        c = ws.cell(4, col_idx)
        c.value = header_text
        c.fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type="solid")
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(
            left=Side(border_style="thin", color="FFFFFF"),
            right=Side(border_style="thin", color="FFFFFF"),
            top=Side(border_style="medium", color="1B365D"),
            bottom=Side(border_style="medium", color="1B365D")
        )
        ws.column_dimensions[get_column_letter(col_idx)].width = col_width

    # Fonts & Fills for Data
    font_regular = Font(name="Calibri", size=10, color="212529")
    font_bold = Font(name="Calibri", size=10, bold=True, color="212529")
    font_tel_link = Font(name="Calibri", size=10, bold=True, color="004B87", underline="single")
    font_wa_link = Font(name="Calibri", size=10, bold=True, color="157347", underline="single")
    font_email_link = Font(name="Calibri", size=10, color="0A58CA", underline="single")
    font_web_link = Font(name="Calibri", size=10, color="0A58CA", underline="single")
    font_muted = Font(name="Calibri", size=10, color="888888")

    fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

    data_border_side = Side(border_style="thin", color="E2E8F0")
    data_border = Border(left=data_border_side, right=data_border_side, top=data_border_side, bottom=data_border_side)

    # 4. Populate Rows 5 to 24
    for idx, rec in enumerate(RECORDS):
        r = 5 + idx
        ws.row_dimensions[r].height = 26
        row_fill = fill_zebra if idx % 2 == 1 else fill_white

        # Helper to set cell
        def set_val(c_idx, val, font, align):
            cell = ws.cell(r, c_idx)
            cell.value = val
            cell.font = font
            cell.alignment = align
            cell.fill = row_fill
            cell.border = data_border
            return cell

        # 1. №
        set_val(1, rec["num"], font_bold, Alignment(horizontal="center", vertical="center"))

        # 2. Компания
        set_val(2, rec["company"], font_bold, Alignment(horizontal="left", vertical="center", wrap_text=True))

        # 3. Контакт
        set_val(3, rec["contact"], font_regular, Alignment(horizontal="left", vertical="center", wrap_text=True))

        # 4. Должность
        set_val(4, rec["position"], font_regular, Alignment(horizontal="left", vertical="center", wrap_text=True))

        # 5. Страна
        set_val(5, rec["country"], font_regular, Alignment(horizontal="left", vertical="center", wrap_text=True))

        # 6. Сфера
        set_val(6, rec["sphere"], font_regular, Alignment(horizontal="left", vertical="center", wrap_text=True))

        # 7. 📱 Мобильный (1 клик)
        if rec["mob_tel"]:
            val = f'=HYPERLINK("tel:{rec["mob_tel"]}", "{rec["mob_display"]}")'
            set_val(7, val, font_tel_link, Alignment(horizontal="left", vertical="center"))
        else:
            set_val(7, "—", font_muted, Alignment(horizontal="center", vertical="center"))

        # 8. 📱 Доп. мобильный
        if rec["mob2_tel"]:
            val = f'=HYPERLINK("tel:{rec["mob2_tel"]}", "{rec["mob2_display"]}")'
            set_val(8, val, font_tel_link, Alignment(horizontal="left", vertical="center"))
        else:
            set_val(8, "—", font_muted, Alignment(horizontal="center", vertical="center"))

        # 9. ☎️ Городской / Офис (1 клик)
        if rec["work_tel"]:
            val = f'=HYPERLINK("tel:{rec["work_tel"]}", "{rec["work_display"]}")'
            set_val(9, val, font_tel_link, Alignment(horizontal="left", vertical="center"))
        else:
            set_val(9, "—", font_muted, Alignment(horizontal="center", vertical="center"))

        # 10. 💬 WhatsApp (1 клик)
        if rec["wa_link"]:
            val = f'=HYPERLINK("{rec["wa_link"]}", "{rec["wa_display"]}")'
            set_val(10, val, font_wa_link, Alignment(horizontal="left", vertical="center"))
        else:
            set_val(10, "—", font_muted, Alignment(horizontal="center", vertical="center"))

        # 11. 🌐 WeChat / Telegram
        set_val(11, rec["other_comms"], font_regular if rec["other_comms"] != "—" else font_muted,
                Alignment(horizontal="left" if rec["other_comms"] != "—" else "center", vertical="center", wrap_text=True))

        # 12. E-mail
        if rec["email"] and rec["email"] != "—":
            if "\n" not in rec["email"]:
                val = f'=HYPERLINK("mailto:{rec["email"]}", "{rec["email"]}")'
                set_val(12, val, font_email_link, Alignment(horizontal="left", vertical="center"))
            else:
                set_val(12, rec["email"], font_regular, Alignment(horizontal="left", vertical="center", wrap_text=True))
        else:
            set_val(12, "—", font_muted, Alignment(horizontal="center", vertical="center"))

        # 13. Веб-сайт
        if rec["website"] and rec["website"] != "—":
            if "\n" not in rec["website"]:
                url = rec["website"] if rec["website"].startswith("http") else f"https://{rec['website']}"
                val = f'=HYPERLINK("{url}", "{rec["website"]}")'
                set_val(13, val, font_web_link, Alignment(horizontal="left", vertical="center"))
            else:
                set_val(13, rec["website"], font_regular, Alignment(horizontal="left", vertical="center", wrap_text=True))
        else:
            set_val(13, "—", font_muted, Alignment(horizontal="center", vertical="center"))

        # 14. Адрес
        set_val(14, rec["address"], font_regular if rec["address"] != "—" else font_muted,
                Alignment(horizontal="left" if rec["address"] != "—" else "center", vertical="center", wrap_text=True))

        # 15. Статус / Примечания
        set_val(15, rec["status"], font_regular, Alignment(horizontal="left", vertical="center", wrap_text=True))

    # Enable freeze panes at row 5, col C (so headers and company are always visible!)
    ws.freeze_panes = "C5"

    # 5. Update Sheet 2: 'Сводка_по_странам'
    if "Сводка_по_странам" in wb.sheetnames:
        ws2 = wb["Сводка_по_странам"]
        # Update formulas with new column letters:
        # Status column is now O (15), Email is L (12), Website is M (13)
        ws2.cell(5, 2).value = "=COUNTA(Визитки_TransLogistica_2026!B5:B24)"
        ws2.cell(6, 2).value = '=COUNTIF(Визитки_TransLogistica_2026!O5:O24,"Данные считаны*")'
        ws2.cell(7, 2).value = '=COUNTIF(Визитки_TransLogistica_2026!O5:O24,"Требует уточнения*")'
        ws2.cell(8, 2).value = '=COUNTIF(Визитки_TransLogistica_2026!L5:L24,"*@*")'
        ws2.cell(9, 2).value = '=COUNTA(Визитки_TransLogistica_2026!M5:M24)-COUNTIF(Визитки_TransLogistica_2026!M5:M24,"—")'

    wb.save(EXCEL_PATH)
    print("Successfully updated and saved Baza_Kontaktov_TransLogistica_2026.xlsx!")

if __name__ == "__main__":
    main()
