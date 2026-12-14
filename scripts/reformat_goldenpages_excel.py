# -*- coding: utf-8 -*-
"""
Reformat and transform 'База_Перевозчиков_GoldenPages_198.xlsx' into a professional
'База перевозчиков.xlsx' on the Desktop and in the repository.

Features:
1. Complete separation of phone numbers:
   - Mobile phones separated into distinct columns with operator detection (Beeline, Ucell, Mobiuz, UzMobile, Humans, Perfectum, Oq).
   - City / Landline / "Домашние" phones separated into distinct columns with city detection (Ташкент 71/78/55, Самарканд 66, Нукус 61, Колл-центры 1331/1230).
2. Click-to-call: =HYPERLINK("tel:+998...", "📞 +998 (90) ... [Beeline]") for every single number.
3. WhatsApp in 1 click: =HYPERLINK("https://wa.me/...", "💬 WhatsApp") for all mobile phones.
4. Dedicated Sheets:
   - Sheet 1: «База перевозчиков (195)» - Полный реестр со всеми номерами в отдельных колонках.
   - Sheet 2: «📱 Только мобильные (279)» - Отсортированный реестр всех мобильных телефонов для быстрого обзвона и рассылки в WhatsApp.
   - Sheet 3: «☎️ Только городские (92)» - Реестр стационарных и офисных телефонов с разделением по городам.
5. Saved directly to:
   - C:\\Users\\user\\Desktop\\База перевозчиков.xlsx
   - documents\\Базы_клиентов_и_выставки\\База перевозчиков.xlsx
"""

import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import re
import os

INPUT_PATH = r"C:\Users\user\Desktop\База_Перевозчиков_GoldenPages_198.xlsx"
OUTPUT_DESKTOP = r"C:\Users\user\Desktop\База перевозчиков.xlsx"
OUTPUT_REPO = r"documents\Базы_клиентов_и_выставки\База перевозчиков.xlsx"

CITY_CODES = {
    '71': 'Ташкент (гор.)',
    '78': 'Ташкент (гор.)',
    '55': 'Ташкент (гор.)',
    '66': 'Самарканд (гор.)',
    '61': 'Нукус (гор.)',
    '62': 'Ургенч (гор.)',
    '65': 'Бухара (гор.)',
    '67': 'Гулистан (гор.)',
    '69': 'Наманган (гор.)',
    '70': 'Таш. обл. (гор.)',
    '72': 'Джизак (гор.)',
    '73': 'Фергана (гор.)',
    '74': 'Андижан (гор.)',
    '75': 'Карши (гор.)',
    '76': 'Термез (гор.)',
    '79': 'Навои (гор.)'
}

MOB_CODES = {
    '90': 'Beeline',
    '91': 'Beeline',
    '93': 'Ucell',
    '94': 'Ucell',
    '97': 'Mobiuz',
    '88': 'Mobiuz',
    '99': 'UzMobile',
    '95': 'UzMobile',
    '50': 'UzMobile',
    '77': 'Humans',
    '33': 'Humans',
    '98': 'Perfectum',
    '20': 'Oq',
    '92': 'Beeline/Tcell'
}

def parse_phone(p):
    p = p.strip()
    digits = re.sub(r'\D', '', p)
    if digits in ('1331', '1230'):
        return {
            'type': 'Городской',
            'sub': 'Колл-центр',
            'raw': p,
            'clean': digits,
            'tel': digits,
            'display': f'☎️ {digits} (Колл-центр)',
            'wa': None
        }
    m = re.search(r'\+?998\s*\(?(\d{2})\)?\s*(\d{3})[- ]?(\d{2})[- ]?(\d{2})', p)
    if m:
        code, p1, p2, p3 = m.groups()
        full_num = f'+998 ({code}) {p1}-{p2}-{p3}'
        clean_num = f'+998{code}{p1}{p2}{p3}'
        if code in CITY_CODES:
            return {
                'type': 'Городской',
                'sub': CITY_CODES[code],
                'raw': p,
                'clean': clean_num,
                'tel': clean_num,
                'display': f'☎️ {full_num} [{CITY_CODES[code]}]',
                'wa': None
            }
        else:
            op = MOB_CODES.get(code, 'Мобильный')
            return {
                'type': 'Мобильный',
                'sub': op,
                'raw': p,
                'clean': clean_num,
                'tel': clean_num,
                'display': f'📞 {full_num} [{op}]',
                'wa': f'https://wa.me/{clean_num.replace("+", "")}'
            }
    # fallback
    return {
        'type': 'Другой',
        'sub': 'Телефон',
        'raw': p,
        'clean': '+' + digits if not digits.startswith('+') else digits,
        'tel': '+' + digits if not digits.startswith('+') else digits,
        'display': f'📞 {p}',
        'wa': None
    }

def main():
    print("Reading input file:", INPUT_PATH)
    in_wb = openpyxl.load_workbook(INPUT_PATH, data_only=True)
    in_ws = in_wb.active

    # Read all companies
    companies = []
    for r in range(2, in_ws.max_row + 1):
        num = in_ws.cell(r, 1).value
        name = in_ws.cell(r, 2).value
        city = in_ws.cell(r, 3).value
        phones_raw = str(in_ws.cell(r, 4).value or "")
        email = str(in_ws.cell(r, 5).value or "").strip()

        if not name:
            continue

        parts = [p.strip() for p in phones_raw.split(',') if p.strip()]
        parsed_phones = [parse_phone(p) for p in parts]
        mobiles = [p for p in parsed_phones if p['type'] == 'Мобильный']
        cities = [p for p in parsed_phones if p['type'] == 'Городской']

        companies.append({
            'num': num,
            'name': name,
            'city': city or "Ташкент",
            'email': email,
            'mobiles': mobiles,
            'cities': cities,
            'all_phones': parsed_phones
        })

    print(f"Loaded {len(companies)} companies.")

    # Create new clean workbook
    out_wb = openpyxl.Workbook()
    # Remove default sheet
    default_sheet = out_wb.active

    # Styling building blocks
    font_header = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    font_bold = Font(name="Calibri", size=10, bold=True, color="212529")
    font_regular = Font(name="Calibri", size=10, color="212529")
    font_muted = Font(name="Calibri", size=10, color="888888")
    font_tel_link = Font(name="Calibri", size=10, bold=True, color="004B87", underline="single")
    font_wa_link = Font(name="Calibri", size=10, bold=True, color="157347", underline="single")
    font_email_link = Font(name="Calibri", size=10, color="0A58CA", underline="single")

    fill_white = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    fill_zebra = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

    border_side = Side(border_style="thin", color="E2E8F0")
    data_border = Border(left=border_side, right=border_side, top=border_side, bottom=border_side)

    # -------------------------------------------------------------
    # SHEET 1: «База перевозчиков (195)»
    # -------------------------------------------------------------
    ws1 = out_wb.create_sheet(title="База перевозчиков (195)")

    HEADERS1 = [
        ("№", 6, "1B365D"),
        ("Компания", 36, "1B365D"),
        ("Город / Регион", 22, "1B365D"),
        ("📱 Мобильный 1 (1 клик)", 30, "0F4C81"),
        ("📱 Мобильный 2 (1 клик)", 30, "0F4C81"),
        ("📱 Мобильный 3 (1 клик)", 30, "0F4C81"),
        ("📱 Мобильный 4 (1 клик)", 30, "0F4C81"),
        ("☎️ Городской 1 (1 клик)", 32, "005F73"),
        ("☎️ Городской 2 (1 клик)", 32, "005F73"),
        ("☎️ Городской 3 / Колл-центр", 32, "005F73"),
        ("💬 WhatsApp (1 клик)", 22, "198754"),
        ("Email", 28, "343A40"),
        ("✉️ Написать (1 клик)", 20, "343A40")
    ]

    ws1.row_dimensions[1].height = 30
    for col_idx, (htext, width, bg_color) in enumerate(HEADERS1, start=1):
        c = ws1.cell(1, col_idx)
        c.value = htext
        c.fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type="solid")
        c.font = font_header
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(top=Side(style="medium", color="1B365D"), bottom=Side(style="medium", color="1B365D"))
        ws1.column_dimensions[get_column_letter(col_idx)].width = width

    for idx, comp in enumerate(companies, start=1):
        r = 1 + idx
        ws1.row_dimensions[r].height = 24
        row_fill = fill_zebra if idx % 2 == 1 else fill_white

        def set_c1(c_idx, val, font, align):
            cell = ws1.cell(r, c_idx)
            cell.value = val
            cell.font = font
            cell.alignment = align
            cell.fill = row_fill
            cell.border = data_border
            return cell

        set_c1(1, comp['num'], font_bold, Alignment(horizontal="center", vertical="center"))
        set_c1(2, comp['name'], font_bold, Alignment(horizontal="left", vertical="center", wrap_text=True))
        set_c1(3, comp['city'], font_regular, Alignment(horizontal="left", vertical="center"))

        # Mobiles 1..4
        for m_idx in range(4):
            col_target = 4 + m_idx
            if m_idx < len(comp['mobiles']):
                m_info = comp['mobiles'][m_idx]
                val = f'=HYPERLINK("tel:{m_info["tel"]}", "{m_info["display"]}")'
                set_c1(col_target, val, font_tel_link, Alignment(horizontal="left", vertical="center"))
            else:
                set_c1(col_target, "—", font_muted, Alignment(horizontal="center", vertical="center"))

        # Cities 1..3
        for c_pos in range(3):
            col_target = 8 + c_pos
            if c_pos < len(comp['cities']):
                c_info = comp['cities'][c_pos]
                val = f'=HYPERLINK("tel:{c_info["tel"]}", "{c_info["display"]}")'
                set_c1(col_target, val, font_tel_link, Alignment(horizontal="left", vertical="center"))
            else:
                set_c1(col_target, "—", font_muted, Alignment(horizontal="center", vertical="center"))

        # WhatsApp (on first mobile)
        if comp['mobiles'] and comp['mobiles'][0]['wa']:
            wa_info = comp['mobiles'][0]
            val = f'=HYPERLINK("{wa_info["wa"]}", "💬 WhatsApp")'
            set_c1(11, val, font_wa_link, Alignment(horizontal="center", vertical="center"))
        else:
            set_c1(11, "—", font_muted, Alignment(horizontal="center", vertical="center"))

        # Email
        if comp['email']:
            set_c1(12, comp['email'], font_regular, Alignment(horizontal="left", vertical="center"))
            val_mail = f'=HYPERLINK("mailto:{comp["email"]}", "✉️ Написать")'
            set_c1(13, val_mail, font_email_link, Alignment(horizontal="center", vertical="center"))
        else:
            set_c1(12, "—", font_muted, Alignment(horizontal="center", vertical="center"))
            set_c1(13, "—", font_muted, Alignment(horizontal="center", vertical="center"))

    ws1.freeze_panes = "C2"

    # -------------------------------------------------------------
    # SHEET 2: «📱 Только мобильные (279)»
    # -------------------------------------------------------------
    ws2 = out_wb.create_sheet(title="📱 Только мобильные (279)")

    HEADERS2 = [
        ("№", 6, "0F4C81"),
        ("Компания", 38, "0F4C81"),
        ("Город / Регион", 22, "0F4C81"),
        ("Оператор связи", 18, "0F4C81"),
        ("📱 Мобильный телефон (Звонок в 1 клик)", 32, "0F4C81"),
        ("💬 WhatsApp (1 клик)", 24, "198754"),
        ("Email", 28, "343A40"),
        ("✉️ Написать в 1 клик", 20, "343A40")
    ]

    ws2.row_dimensions[1].height = 30
    for col_idx, (htext, width, bg_color) in enumerate(HEADERS2, start=1):
        c = ws2.cell(1, col_idx)
        c.value = htext
        c.fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type="solid")
        c.font = font_header
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(top=Side(style="medium", color="0F4C81"), bottom=Side(style="medium", color="0F4C81"))
        ws2.column_dimensions[get_column_letter(col_idx)].width = width

    mob_row_idx = 1
    for comp in companies:
        for m_info in comp['mobiles']:
            mob_row_idx += 1
            ws2.row_dimensions[mob_row_idx].height = 24
            row_fill = fill_zebra if mob_row_idx % 2 == 1 else fill_white

            def set_c2(c_idx, val, font, align):
                cell = ws2.cell(mob_row_idx, c_idx)
                cell.value = val
                cell.font = font
                cell.alignment = align
                cell.fill = row_fill
                cell.border = data_border
                return cell

            set_c2(1, mob_row_idx - 1, font_bold, Alignment(horizontal="center", vertical="center"))
            set_c2(2, comp['name'], font_bold, Alignment(horizontal="left", vertical="center"))
            set_c2(3, comp['city'], font_regular, Alignment(horizontal="left", vertical="center"))
            set_c2(4, m_info['sub'], font_regular, Alignment(horizontal="center", vertical="center"))

            val_tel = f'=HYPERLINK("tel:{m_info["tel"]}", "{m_info["display"]}")'
            set_c2(5, val_tel, font_tel_link, Alignment(horizontal="left", vertical="center"))

            if m_info['wa']:
                val_wa = f'=HYPERLINK("{m_info["wa"]}", "💬 Написать в WhatsApp")'
                set_c2(6, val_wa, font_wa_link, Alignment(horizontal="center", vertical="center"))
            else:
                set_c2(6, "—", font_muted, Alignment(horizontal="center", vertical="center"))

            if comp['email']:
                set_c2(7, comp['email'], font_regular, Alignment(horizontal="left", vertical="center"))
                val_mail = f'=HYPERLINK("mailto:{comp["email"]}", "✉️ Написать")'
                set_c2(8, val_mail, font_email_link, Alignment(horizontal="center", vertical="center"))
            else:
                set_c2(7, "—", font_muted, Alignment(horizontal="center", vertical="center"))
                set_c2(8, "—", font_muted, Alignment(horizontal="center", vertical="center"))

    ws2.freeze_panes = "C2"

    # -------------------------------------------------------------
    # SHEET 3: «☎️ Только городские (92)»
    # -------------------------------------------------------------
    ws3 = out_wb.create_sheet(title="☎️ Только городские (92)")

    HEADERS3 = [
        ("№", 6, "005F73"),
        ("Компания", 38, "005F73"),
        ("Регион / Город", 22, "005F73"),
        ("Тип номера / Сеть", 24, "005F73"),
        ("☎️ Городской / Офисный телефон (1 клик)", 34, "005F73"),
        ("Email", 28, "343A40"),
        ("✉️ Написать в 1 клик", 20, "343A40")
    ]

    ws3.row_dimensions[1].height = 30
    for col_idx, (htext, width, bg_color) in enumerate(HEADERS3, start=1):
        c = ws3.cell(1, col_idx)
        c.value = htext
        c.fill = PatternFill(start_color=bg_color, end_color=bg_color, fill_type="solid")
        c.font = font_header
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = Border(top=Side(style="medium", color="005F73"), bottom=Side(style="medium", color="005F73"))
        ws3.column_dimensions[get_column_letter(col_idx)].width = width

    city_row_idx = 1
    for comp in companies:
        for c_info in comp['cities']:
            city_row_idx += 1
            ws3.row_dimensions[city_row_idx].height = 24
            row_fill = fill_zebra if city_row_idx % 2 == 1 else fill_white

            def set_c3(c_idx, val, font, align):
                cell = ws3.cell(city_row_idx, c_idx)
                cell.value = val
                cell.font = font
                cell.alignment = align
                cell.fill = row_fill
                cell.border = data_border
                return cell

            set_c3(1, city_row_idx - 1, font_bold, Alignment(horizontal="center", vertical="center"))
            set_c3(2, comp['name'], font_bold, Alignment(horizontal="left", vertical="center"))
            set_c3(3, comp['city'], font_regular, Alignment(horizontal="left", vertical="center"))
            set_c3(4, c_info['sub'], font_regular, Alignment(horizontal="center", vertical="center"))

            val_tel = f'=HYPERLINK("tel:{c_info["tel"]}", "{c_info["display"]}")'
            set_c3(5, val_tel, font_tel_link, Alignment(horizontal="left", vertical="center"))

            if comp['email']:
                set_c3(6, comp['email'], font_regular, Alignment(horizontal="left", vertical="center"))
                val_mail = f'=HYPERLINK("mailto:{comp["email"]}", "✉️ Написать")'
                set_c3(7, val_mail, font_email_link, Alignment(horizontal="center", vertical="center"))
            else:
                set_c3(6, "—", font_muted, Alignment(horizontal="center", vertical="center"))
                set_c3(7, "—", font_muted, Alignment(horizontal="center", vertical="center"))

    ws3.freeze_panes = "C2"

    # Remove initial empty sheet
    out_wb.remove(default_sheet)

    # Save to Desktop and Repository
    print("Saving to Desktop:", OUTPUT_DESKTOP)
    out_wb.save(OUTPUT_DESKTOP)

    print("Saving to Repository:", OUTPUT_REPO)
    os.makedirs(os.path.dirname(OUTPUT_REPO), exist_ok=True)
    out_wb.save(OUTPUT_REPO)

    print("SUCCESS! File perfectly generated and saved to both locations.")

if __name__ == "__main__":
    main()
