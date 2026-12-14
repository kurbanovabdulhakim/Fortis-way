---
title: Desktop Organization Implementation Plan
description: Cleanly organize C:\Users\user\Desktop into C:\Users\user\Desktop\Работа with short Russian categories
status: active
category: plan
tags: [desktop, organization, documentation, windows]
last-verified: 2026-11-26
summary-ru: План сортировки рабочего стола в структурированную папку «Работа» с подкатегориями.
summary-uz: Ish stolini «Работа» papkasi ichida toifalarga ajratib tartiblash rejasi.
related:
  - AGENTS.md
---

# Desktop Organization Implementation Plan

> **For agentic workers:** Execute safely using `scripts/organize_desktop.py` with collision-safe `shutil.move`.

**Goal:** Declutter `C:\Users\user\Desktop` by moving all working files and folders into a structured, short-named hierarchy inside `C:\Users\user\Desktop\Работа`, leaving only essential `.lnk` application shortcuts on the Desktop.

## Target Structure (`Desktop\Работа\`)
1. `1. Документы компании\`
   - `Договоры и акты\`
   - `КП и тарифы\`
   - `Отчеты и рейсы\`
   - `План-факт и таблицы\`
2. `2. База перевозчиков\`
3. `3. База клиентов\`
4. `4. Презентации и дизайн\`
5. `5. Маркетинг и Instagram\`
6. `6. Гермес и автоматизация\`
7. `7. Архив и бэкапы\`

## Safety Constraints
- Never move `.lnk` shortcuts, `desktop.ini`, or `Работа` itself.
- Never delete files; move only, with automatic suffixing if a target filename already exists.
- Create `00_ПАМЯТКА_ПО_ПАПКАМ.txt` inside `Работа\` with short 1-line descriptions of every folder.
