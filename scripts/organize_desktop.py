# -*- coding: utf-8 -*-
"""
Safely organizes C:\\Users\\user\\Desktop into C:\\Users\\user\\Desktop\\Работа
with short, clear Russian category folders and subfolders.
Never deletes files; skips .lnk shortcuts and desktop.ini.
"""

import shutil
from pathlib import Path

DESKTOP = Path.home() / "Desktop"
WORK_DIR = DESKTOP / "Работа"

KEEP_ON_DESKTOP = {
    "Работа",
    "desktop.ini",
}

# Target subdirectories inside Работа
DIRS = {
    "contracts": WORK_DIR / "1. Документы компании" / "Договоры и акты",
    "kp_tariffs": WORK_DIR / "1. Документы компании" / "КП и тарифы",
    "reports": WORK_DIR / "1. Документы компании" / "Отчеты и рейсы",
    "plan_fact": WORK_DIR / "1. Документы компании" / "План-факт и таблицы",
    "carriers": WORK_DIR / "2. База перевозчиков",
    "clients": WORK_DIR / "3. База клиентов",
    "design": WORK_DIR / "4. Презентации и дизайн",
    "marketing": WORK_DIR / "5. Маркетинг и Instagram",
    "hermes": WORK_DIR / "6. Гермес и автоматизация",
    "archive": WORK_DIR / "7. Архив и бэкапы",
}


def classify_item(name: str, is_dir: bool) -> str:
    lower = name.lower()

    if is_dir:
        if any(k in lower for k in ["instagram", "reels", "брошюры"]):
            if "брошюры" in lower:
                return "design"
            return "marketing"
        if any(k in lower for k in ["logo", "mascot", "background", "presentation", "assets"]):
            return "design"
        if any(k in lower for k in ["agency_agents", "skills", "superpowers"]):
            return "hermes"
        if "документы_рейс" in lower:
            return "reports"
        if any(k in lower for k in ["backup", "fortis-way", "zoom", "__pycache__"]):
            return "archive"
        return "archive"

    # Files
    if lower.startswith("~$"):
        return "archive"
    if any(k in lower for k in ["договор", "акт ", "pretenziya", "претензия"]):
        return "contracts"
    if any(k in lower for k in ["kp_", "шаблон_кп", "tekl", "stoimost"]):
        return "kp_tariffs"
    if any(k in lower for k in ["otchet_vystavka", "otchet_mining", "отчет_выставка", "отчет_и_реестр", "nestle", "cmr_", "лид_волгодонск"]):
        return "reports"
    if any(k in lower for k in ["план_факт", "plan_fact", "work tracker", "work_tracker", "dlya_vstavki", "колонка_е", "строка_06", "курбанов абдулхаким", "курбанов_абдулхаким", "курбанов_логистика"]):
        return "plan_fact"
    if any(k in lower for k in ["перевозчик", "goldenpages"]):
        return "carriers"
    if any(k in lower for k in ["baza_kontaktov", "клиентская_база", "клиентская база", "translogistica", "logistics erp", "logistics_erp"]):
        return "clients"
    if any(k in lower for k in [".pptx", "презентация", "брошюра", "флаер", "дизайн_образец", "выбор_фона", "выбора_фото", "маскот", "maskot"]):
        return "design"
    if any(k in lower for k in ["marketing", "instagram", "каналы_рекламы"]):
        return "marketing"
    if lower.endswith(".py") or lower.endswith(".cmd") or any(k in lower for k in ["mailer", "пульт"]):
        return "hermes"
    if any(k in lower for k in ["backup", ".zip"]):
        return "archive"

    return "archive"


def safe_move(src: Path, dst_dir: Path) -> Path:
    dst_dir.mkdir(parents=True, exist_ok=True)
    target = dst_dir / src.name
    if target.exists():
        stem = src.stem
        suffix = src.suffix
        counter = 1
        while target.exists():
            target = dst_dir / f"{stem}_{counter}{suffix}"
            counter += 1
    shutil.move(str(src), str(target))
    return target


def write_readme():
    readme = WORK_DIR / "00_ПАМЯТКА_ПО_ПАПКАМ.txt"
    content = """СТРУКТУРА ПАПКИ «РАБОТА» (FortisWay)
====================================

1. Документы компании
   - Договоры и акты      : Договоры с клиентами/перевозчиками, акты, претензии
   - КП и тарифы          : Коммерческие предложения (КП), шаблоны, расчёты ставок
   - Отчеты и рейсы       : Отчёты по выставкам, рейсам (MAN, Nestle), фото CMR
   - План-факт и таблицы  : Ежедневный план-факт, отчёты руководству, трекеры

2. База перевозчиков      : Excel-таблицы перевозчиков (GoldenPages и др.), HTML-рассылки

3. База клиентов          : Базы клиентов, контакты с выставок (MiningMetals, TransLogistica)

4. Презентации и дизайн   : Презентации (.pptx/.pdf), брошюры, логотипы, маскоты, фоны

5. Маркетинг и Instagram  : Готовые посты, Reels, планы по Instagram и рекламные каналы

6. Гермес и автоматизация : Скрипты (.py/.cmd), почтовый и WhatsApp пульты, настройки Гермеса

7. Архив и бэкапы         : Старые резервные копии и временные технические папки
"""
    readme.write_text(content, encoding="utf-8")


def main():
    for d in DIRS.values():
        d.mkdir(parents=True, exist_ok=True)

    moved_counts = {k: 0 for k in DIRS}

    # 1. Organize loose files already inside Работа\
    for item in list(WORK_DIR.iterdir()):
        if item.is_dir() or item.name == "00_ПАМЯТКА_ПО_ПАПКАМ.txt":
            continue
        cat = classify_item(item.name, is_dir=False)
        safe_move(item, DIRS[cat])
        moved_counts[cat] += 1

    # 2. Organize all non-shortcut items from Desktop\ into Работа\
    for item in list(DESKTOP.iterdir()):
        if item.name in KEEP_ON_DESKTOP:
            continue
        if not item.is_dir() and item.suffix.lower() == ".lnk":
            continue
        cat = classify_item(item.name, is_dir=item.is_dir())
        safe_move(item, DIRS[cat])
        moved_counts[cat] += 1

    write_readme()

    print("[+] Сортировка рабочего стола завершена:")
    for k, cnt in moved_counts.items():
        print(f"  - {DIRS[k].relative_to(WORK_DIR)}: {cnt} эл.")

    remaining = [p.name for p in DESKTOP.iterdir() if p.name != "desktop.ini"]
    print(f"\n[+] На рабочем столе осталось объектов: {len(remaining)}")
    for r in sorted(remaining):
        print(f"  • {r}")


if __name__ == "__main__":
    main()
