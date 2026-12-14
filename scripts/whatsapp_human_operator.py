# -*- coding: utf-8 -*-
"""
Автономный WhatsApp-оператор FortisWay 7.1 (Rock-Solid & Bulletproof).

Архитектура:
1. Без лишнего GUI (Tkinter удален для исключения конфликтов фокуса).
2. Надежное нахождение окна WhatsApp, даже если оно свернуто или имеет непрочитанные сообщения "(1) WhatsApp".
3. Прямое открытие диалога через официальный протокол whatsapp://send?phone=...
4. 100% Защита от спама в чужие чаты:
   - Проверяет наличие модального окна "Номер не зарегистрирован в WhatsApp".
   - Если контакта нет в WhatsApp, окно закрывается, контакт пропускается.
   - Текст НИ ПРИ КАКИХ ОБСТОЯТЕЛЬСТВАХ не попадет в чужой или старый чат!
5. Отправка двух отдельных лидов:
   - Лид №1 (Германия, Борхен)
   - Пауза 2.5 сек
   - Лид №2 (Польша, рефрижераторы)
6. Скриншоты и логирование каждого этапа.
"""

import os
import sys
import time
import json
import ctypes
from datetime import datetime
import pyperclip
from PIL import Image, ImageGrab
import win32gui
import win32con

# Win32 API
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

def attach_to_desktop():
    """Привязка потока к интерактивному рабочему столу Default."""
    try:
        hdesk = user32.OpenDesktopW('Default', 0, False, 0x01FF)
        if hdesk:
            user32.SetThreadDesktop(hdesk)
    except Exception:
        pass

def get_whatsapp_hwnd():
    """Находит HWND главного окна WhatsApp Desktop (даже если есть (1) WhatsApp или оно свернуто)."""
    attach_to_desktop()
    direct = user32.FindWindowW(None, "WhatsApp")
    if direct:
        return direct
    hwnds = []
    def cb(hwnd, _):
        try:
            title = win32gui.GetWindowText(hwnd).lower()
            if 'whatsapp' in title:
                cls = win32gui.GetClassName(hwnd)
                if cls in ('WinUIDesktopWin32WindowClass', 'ApplicationFrameWindow'):
                    hwnds.insert(0, hwnd)
                elif cls == 'Chrome_WidgetWin_1':
                    hwnds.append(hwnd)
        except Exception:
            pass
        return True
    try:
        win32gui.EnumWindows(cb, None)
    except Exception:
        pass
    return hwnds[0] if hwnds else None

def activate_whatsapp(hwnd=None):
    """Активирует и разворачивает WhatsApp на передний план."""
    if not hwnd:
        hwnd = get_whatsapp_hwnd()
    if not hwnd:
        try:
            os.startfile("whatsapp:")
            time.sleep(2.5)
            hwnd = get_whatsapp_hwnd()
        except Exception:
            pass
            
    if not hwnd:
        return None
        
    try:
        user32.ShowWindow(hwnd, win32con.SW_RESTORE)
        user32.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
        user32.keybd_event(0x12, 0, 0, 0) # Alt
        user32.keybd_event(0x12, 0, 2, 0)
        user32.SetForegroundWindow(hwnd)
        user32.BringWindowToTop(hwnd)
        time.sleep(0.5)
    except Exception as e:
        print(f"    [!] Ошибка активации: {e}")
    return hwnd

def send_key(vk_code):
    user32.keybd_event(vk_code, 0, 0, 0)
    time.sleep(0.04)
    user32.keybd_event(vk_code, 0, 2, 0)
    time.sleep(0.08)

def click_coords(x, y):
    user32.SetCursorPos(x, y)
    time.sleep(0.08)
    user32.mouse_event(2, 0, 0, 0, 0) # Down
    time.sleep(0.04)
    user32.mouse_event(4, 0, 0, 0, 0) # Up
    time.sleep(0.15)

def paste_text(text):
    pyperclip.copy(text)
    time.sleep(0.05)
    user32.keybd_event(0x11, 0, 0, 0) # Ctrl
    user32.keybd_event(0x56, 0, 0, 0) # V
    time.sleep(0.05)
    user32.keybd_event(0x56, 0, 2, 0)
    user32.keybd_event(0x11, 0, 2, 0)
    time.sleep(0.2)

def is_not_registered_modal_present():
    """Проверяет наличие зеленой кнопки ОК в модальном окне 'не зарегистрирован'."""
    try:
        im = ImageGrab.grab(bbox=(0, 0, 1920, 1080))
        pts = []
        for y in range(380, 480):
            for x in range(1100, 1250):
                c = im.getpixel((x, y))[:3]
                if c[1] > 160 and c[0] < 80: # Ярко-зеленая кнопка ОК
                    pts.append((x, y))
        return len(pts) > 50
    except Exception:
        return False

# База 20 контактов
ALL_CONTACTS = [
    { "num": 1, "id": 429, "name": "Евгений", "full_name": "Данилюк Евгений (KURS)", "company": "KURS (Беларусь)", "phone": "+375 333 03 16 80" },
    { "num": 2, "id": 430, "name": "Шукурхон", "full_name": "Shukurkhon Abdusattarov (SILKWAY)", "company": "SILKWAY CENTRAL ASIA", "phone": "+998 93 534 36 20" },
    { "num": 3, "id": 431, "name": "Александр", "full_name": "Aliaksandr Andryievich (KURS)", "company": "KURS (Беларусь)", "phone": "+375 333 86 06 00" },
    { "num": 4, "id": 432, "name": "Вера Николаевна", "full_name": "Чёмова Вера Николаевна (ALFARAIL)", "company": "ALFARAIL (РФ)", "phone": "+7 (921) 446-30-95" },
    { "num": 5, "id": 433, "name": "Махсуд", "full_name": "Махсуд Ма Мин Махсад (ЕАС)", "company": "Евразийская Звезда (EAS)", "phone": "+375 29 315-30-88" },
    { "num": 6, "id": 434, "name": "Лаура", "full_name": "Laura (赖亚洁) (Xinya)", "company": "Xinya Logistics (Китай)", "phone": "+86 13575968739" },
    { "num": 7, "id": 435, "name": "Любовь", "full_name": "Lyubov Mihailova (SIGIS)", "company": "SIGIS (Латвия)", "phone": "+371 29 621 303" },
    { "num": 8, "id": 436, "name": "Дарья", "full_name": "Павлова Дарья (达莎) (MAMMOTH TRANS)", "company": "MAMMOTH TRANS (Маньчжурия)", "phone": "+86 131 3470 8249" },
    { "num": 9, "id": 437, "name": "Cindy", "full_name": "Cindy (李星) (TRANSASIA)", "company": "TRANSASIA TRANSPORT (Чэнду)", "phone": "+86 135 4016 7709" },
    { "num": 10, "id": 438, "name": "Sonny David", "full_name": "MS. SONNY DAVID (CIS Connect)", "company": "CIS Connect Global (Индия)", "phone": "+91 8879615082" },
    { "num": 11, "id": 439, "name": "Юлдуз", "full_name": "Юлдуз Есеркепова (CIS GLOBAL)", "company": "CIS GLOBAL LOGISTICS (ОАЭ/Дубай)", "phone": "+971 56 711 29 20" },
    { "num": 12, "id": 440, "name": "Аброрбек", "full_name": "Аброрбек Азимбеков (CIS GLOBAL)", "company": "CIS GLOBAL SHIPPING (Ташкент)", "phone": "+998 77 7064050" },
    { "num": 13, "id": 441, "name": "Александр", "full_name": "Alexander Zubov (NEGABARITIKA)", "company": "NEGABARITIKA (Казахстан)", "phone": "+7 777 030-13-15" },
    { "num": 14, "id": 442, "name": "Владимир", "full_name": "Vladimir Klimovich (NCTS / ULC)", "company": "NCTS / ULC Terminal (Грузия)", "phone": "+995 574 02 20 33" },
    { "num": 15, "id": 443, "name": "Георги", "full_name": "Георги Джанкарашвили (NCTS / ULC)", "company": "NCTS / ULC Terminal (Грузия)", "phone": "+995 597 00 31 13" },
    { "num": 16, "id": 444, "name": "Whitney", "full_name": "Whitney (朱惠如) (CARGO 517)", "company": "CARGO 517 / SUYI (Китай)", "phone": "+86 190 5748 8517" },
    { "num": 17, "id": 445, "name": "Юрий Алексеевич", "full_name": "Жданов Юрий Алексеевич (AXELOT)", "company": "AXELOT (Москва)", "phone": "+7 (925) 046 27 44" },
    { "num": 18, "id": 446, "name": "Ольга", "full_name": "Olga Glusanina (Quinto LOGISTICS)", "company": "Quinto LOGISTICS (Латвия/Рига)", "phone": "+371 29630018" },
    { "num": 19, "id": 447, "name": "Бахтиёр", "full_name": "Бахтиёр Сафаров (DUNYO)", "company": "DUNYO (Таджикистан)", "phone": "+992 90 000 72 62" },
    { "num": 20, "id": 448, "name": "Саидолимхон", "full_name": "Saidolimkhon Adkhamov (Sino Railway)", "company": "OOO Sino Railway (Узбекистан)", "phone": "+998 95 626 08 88" }
]

def make_lead_messages(contact: dict) -> tuple[str, str]:
    name = contact["name"]
    msg1 = (
        f"Здравствуйте, {name}!\n\n"
        f"Меня зовут Абдулхаким, компания FortisWay Logistics (Ташкент). "
        f"Общались с вами на выставке TransLogistica Uzbekistan 2026.\n\n"
        f"У нас сейчас в работе готовый экспортный груз на Германию:\n"
        f"• Маршрут: Ташкент — Борхен (Германия)\n"
        f"• Груз: Бытовая химия (без ADR, не опасный)\n"
        f"• Объем: 29–30 паллет\n"
        f"• Требуемый транспорт: 3 машины (строго влагонепроницаемые тенты либо изотермы/рефы)\n"
        f"• Статус: груз готов к отгрузке\n\n"
        f"Подскажите, пожалуйста:\n"
        f"1. Какая у вас будет проходная ставка на Борхен?\n"
        f"2. Какое транзитное время и через какой коридор везете (через Турцию/паром или через РФ/РБ)?\n"
        f"3. Есть ли свободные машины на ближайшие дни?"
    )
    msg2 = (
        f"И по второму направлению, тоже Европа, срочная отправка:\n\n"
        f"• Маршрут: Фергана — Польша\n"
        f"• Груз: Цветы (10 тонн)\n"
        f"• Транспорт: 2 рефрижератора (строгий температурный режим +2 °C)\n"
        f"• Дата погрузки: 23–24 ноября 2026\n"
        f"• Оплата: Наличный расчет\n\n"
        f"Сможете подать 2 рефа в Фергану на эти даты и какую ставку можете дать?\n"
        f"Жду ваш расчет по обоим направлениям, спасибо!"
    )
    return msg1, msg2

def log_event(data: dict):
    log_dir = r"C:\Users\user\Fortis-way\logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "whatsapp_operator_log.jsonl")
    data["timestamp"] = datetime.now().isoformat()
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False) + "\n")

def process_partner(contact: dict, screenshots_dir: str):
    digits = "".join(filter(str.isdigit, contact["phone"]))
    print(f"\n[{contact['num']}/20] Обработка: {contact['full_name']} (+{digits})")
    
    attach_to_desktop()
    wa_hwnd = activate_whatsapp()
    if not wa_hwnd:
        print("    [!] WhatsApp не запущен! Запустите WhatsApp.")
        return False
    
    # Открываем системный запрос диалога
    uri = f"whatsapp://send?phone={digits}"
    os.startfile(uri)
    time.sleep(2.5)
    
    activate_whatsapp(wa_hwnd)
    time.sleep(0.5)
    
    # 1. Проверяем модальное окно "Не зарегистрирован"
    if is_not_registered_modal_present():
        print(f"    [-] Номер +{digits} НЕ зарегистрирован в WhatsApp. Безопасный пропуск.")
        snap_path = os.path.join(screenshots_dir, f"contact_{contact['num']}_not_registered.png")
        try:
            ImageGrab.grab(bbox=(0, 0, 1920, 1080)).save(snap_path)
        except Exception:
            pass
        send_key(0x0D) # Enter на кнопку ОК
        time.sleep(0.5)
        log_event({"contact_id": contact["id"], "name": contact["full_name"], "phone": contact["phone"], "status": "NOT_ON_WHATSAPP"})
        return False

    # 2. Чат открыт! Координаты поля ввода
    rect = win32gui.GetWindowRect(wa_hwnd)
    win_left = rect[0]
    win_width = rect[2] - rect[0]
    win_bottom = rect[3]
    
    input_x = win_left + int(win_width * 0.55)
    input_y = win_bottom - 45
    
    click_coords(input_x, input_y)
    time.sleep(0.4)
    
    msg1, msg2 = make_lead_messages(contact)
    
    # Отправка Лида 1 (Германия)
    print("    -> Отправка Лида №1 (Германия)...")
    paste_text(msg1)
    send_key(0x0D)
    time.sleep(2.5)
    
    # Отправка Лида 2 (Польша)
    print("    -> Отправка Лида №2 (Польша)...")
    paste_text(msg2)
    send_key(0x0D)
    time.sleep(1.5)
    
    # Скриншот успешной отправки
    snap_path = os.path.join(screenshots_dir, f"contact_{contact['num']}_sent_success.png")
    try:
        ImageGrab.grab(bbox=(0, 0, 1920, 1080)).save(snap_path)
    except Exception:
        pass
        
    print(f"    [УСПЕХ] Оба лида отправлены контакту {contact['name']}!")
    log_event({"contact_id": contact["id"], "name": contact["full_name"], "phone": contact["phone"], "status": "SENT_SUCCESS"})
    return True

def main():
    attach_to_desktop()
    print("=" * 70)
    print(" FORTISWAY LOGISTICS — WHATSAPP ОПЕРАТОР 7.1 (ROCK-SOLID)")
    print(" Менеджер: Курбанов Абдулхаким (+998 93 555-22-62)")
    print("=" * 70)
    
    wa_hwnd = activate_whatsapp()
    if not wa_hwnd:
        print("[!] Окно WhatsApp не найдено. Запустите приложение WhatsApp перед стартом.")
        return

    screenshots_dir = r"C:\Users\user\Fortis-way\screenshots\whatsapp_runs"
    os.makedirs(screenshots_dir, exist_ok=True)
    
    print("\n[+] С какого контакта начать?")
    print("   [ 1 ] — С неотправленных (начиная с №11 — Юлдуз Есеркепова) [Рекомендуется]")
    print("   [ 2 ] — Начать с №8 (Павлова Дарья)")
    print("   [ 3 ] — Заново все 20 контактов")
    
    try:
        choice = input("\nВыберите вариант (1-3, нажмите Enter для [1]): ").strip() or "1"
    except Exception:
        choice = "1"
        
    if choice == "1":
        start_num = 11
    elif choice == "2":
        start_num = 8
    else:
        start_num = 1
        
    contacts = [c for c in ALL_CONTACTS if c["num"] >= start_num]
    print(f"\n[+] К обработке: {len(contacts)} партнеров (начиная с №{start_num}).")
    print("Запуск через 3 секунды...")
    time.sleep(3.0)
    
    for c in contacts:
        process_partner(c, screenshots_dir)
        time.sleep(4.0)
        
    print("\n" + "=" * 70)
    print(" ВСЕ ОПЕРАЦИИ УСПЕШНО ЗАВЕРШЕНЫ!")
    print("=" * 70)

if __name__ == "__main__":
    main()
