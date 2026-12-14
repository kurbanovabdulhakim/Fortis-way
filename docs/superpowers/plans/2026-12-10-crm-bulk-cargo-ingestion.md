---
title: Bulk Cargo Ingestion into MoveWise (CargoFlow) CRM
description: Idempotent plan to push all chat, cargo_leads, and ati_loads freight requests with full metadata into MoveWise CRM and sync back to fortisway.db
status: active
category: plan
tags: [cargoflow, movewise, crm, bulk-ingestion, fortisway-db]
last-verified: 2026-12-10
summary-ru: План пакетного внесения всех грузов из рабочего чата, cargo_leads и ati_loads в MoveWise CRM с полной информацией и синхронизацией в fortisway.db.
summary-uz: Ishchi chat, cargo_leads va ati_loads dagi barcha yuklarni MoveWise CRM ga to'liq ma'lumotlar bilan kiritish va fortisway.db bilan sinxronlash rejasi.
related:
  - AGENTS.md
  - docs/superpowers/plans/2026-11-26-cargoflow-request-filling-playbook.md
  - docs/superpowers/plans/2026-11-26-movewise-crm-automation.md
---

# Bulk Cargo Ingestion into MoveWise (CargoFlow) CRM Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Push all remaining freight leads (from the forwarded work chat, `cargo_leads`, and `ati_loads`) into MoveWise (CargoFlow) CRM with complete metadata, route points, and rate notes, while syncing assigned `CF-2026-XXXX` numbers back to `db/fortisway.db`.

**Architecture:** Reuse `scripts/movewise_client.py` (`MoveWiseClient`) and the pattern from `scripts/push_china_5_to_crm.py`. Build one idempotent CLI script `scripts/push_all_cargos_to_crm.py` with `--dry-run`, `--scope (chat|ati|all)`, and `--limit` flags, deduplicating against live CRM requests by normalized `(direction, cargo_name)` and recording `CF-2026-XXXX` in `db/fortisway.db`.

**Tech Stack:** Python 3.10+ (stdlib `sqlite3`, `argparse`, `json`, `math`), `scripts/movewise_client.py`, `db/fortisway.db`.

**Spec:** [2026-11-26-cargoflow-request-filling-playbook.md](file:///c:/Users/user/Fortis-way/docs/superpowers/plans/2026-11-26-cargoflow-request-filling-playbook.md)

## Global Constraints
- Base URL: `https://app.movewise.ru/api/v1` via `MoveWiseClient` (Bearer token from `.env`).
- Default Responsible Manager: `Курбанов Абдулхаким` (`get_me()["data"]["id"]`), initial stage `Новая`.
- Typed fields (`carrier_contact_phone`, `client_id`, `address`) must stay empty (`None`) when no verified contact exists (no placeholder strings).
- UZS conversion (when client/carrier quote exists in USD/EUR): round **strictly upward (`ceil`) to `500 000 UZS`** in notes/financials per playbook.
- Idempotence: never duplicate existing CRM requests (`CF-2026-0001..0007` already exist).
- Always run `--dry-run` and unit tests before live execution.

## Review Focus
1. **Duplicate Prevention:** Existing CRM requests (`CF-2026-0002` Навои–Искендерун, `CF-2026-0003..0007` China-5) must be skipped automatically.
2. **Missing Contacts / Partial Fields:** Leads without phone numbers or volume (`m3`) must still create cleanly without sending invalid typed fields.
3. **ATI.SU Cross-Overlap:** `ati_loads #1` (Тяньцзинь–Ташкент) overlaps with `CF-2026-0007` and must be deduplicated; `ati_loads` rate_info (`Запрос ставки`) must be placed in `comment`, not numeric `carrier_amount`.
4. **Partial Failure Recovery:** If one request fails (HTTP 4xx/5xx), log the error, continue processing remaining leads, and return exit code `1` only if any failed.
5. **Local SSOT Sync:** Every created `CF-2026-XXXX` must be recorded in `db/fortisway.db` (`cargo_leads.notes` / `tariffs_routes.source_doc`) so future queries know it is in CRM.

---

### Task 1: Workspace Skill for CargoFlow Bulk Ingestion

**Files:**
- Create: `.agents/skills/cargoflow-crm-ingestion/SKILL.md`

- [ ] **Step 1: Write `.agents/skills/cargoflow-crm-ingestion/SKILL.md`**
Document the triggering conditions, deduplication rules, `MoveWiseClient` workflow, typed-field hygiene, and `--dry-run` verification gate.

- [ ] **Step 2: Verify skill frontmatter & length**
Confirm YAML frontmatter has `name` and `description` starting with `Use when...` and stays concise.

---

### Task 2: Normalized Cargo Dataset & Deduplication Helper

**Files:**
- Create: `scripts/push_all_cargos_to_crm.py`
- Test: `tests/test_push_all_cargos_to_crm.py`

**Interfaces:**
- Produces:
  - `load_chat_and_db_leads(db_path: Path) -> list[dict]`
  - `load_ati_leads(db_path: Path) -> list[dict]`
  - `is_duplicate_request(lead: dict, existing_items: list[dict]) -> bool`
  - `ceil_uzs_500k(amount_usd: float, fx_rate: float) -> int`

- [ ] **Step 1: Write failing unit tests in `tests/test_push_all_cargos_to_crm.py`**
Test `ceil_uzs_500k(4500, 11987.89) == 54_000_000`, `is_duplicate_request` against `CF-2026-0007` (`Тяньцзинь → Ташкент`), and `load_ati_leads` returning normalized dicts with `ati_url` in `comment`.

- [ ] **Step 2: Run test to verify it fails**
Run: `python -m unittest tests/test_push_all_cargos_to_crm.py`
Expected: FAIL (`ModuleNotFoundError`).

- [ ] **Step 3: Implement dataset loaders, deduplication, and `ceil_uzs_500k` in `scripts/push_all_cargos_to_crm.py`**
Include all 22 chat/`cargo_leads` items (Request `09-197` 1 auto & 4×40'HC, Слуцк–Ташкент, Борхен, Польша цветы, Гамбург/Амстердам сухофрукты, Минск ротанг/бельё, Вильнюс полотенца, Подольск, Шымкент–Чирчик, Текирдаг, Германия текстиль, Москва почта, Хоргос×2, Хайротон зерно, Баку, Челябинск, Турция–РФ цитрусы) + 26 non-duplicate `ati_loads` + 4 archived 26.11 ATI leads.

- [ ] **Step 4: Run tests to verify they pass**
Run: `python -m unittest tests/test_push_all_cargos_to_crm.py`
Expected: PASS.

---

### Task 3: Dry-Run Verification & Live CRM Push

**Files:**
- Modify: `scripts/push_all_cargos_to_crm.py` (CLI `--dry-run`, `--scope`, `--limit`, `--json`)

- [ ] **Step 1: Run `--dry-run` against live CRM list**
Run: `python scripts/push_all_cargos_to_crm.py --scope all --dry-run`
Expected: Prints exact count of leads to create vs skip (including skipping `CF-2026-0002..0007`), zero errors.

- [ ] **Step 2: Execute live push (after user confirmation of scope: `chat` vs `all`)**
Run: `python scripts/push_all_cargos_to_crm.py --scope <selected>`
Expected: Creates each request via `MoveWiseClient`, sets loading/unloading route points, patches full metadata/comment, and updates `db/fortisway.db` with `CF-2026-XXXX`.

- [ ] **Step 3: Verify in CRM & local DB**
Run: `python -c "from scripts.movewise_client import MoveWiseClient; print(MoveWiseClient().list_requests(limit=100)['data']['total'])"`
Expected: Total reflects newly added requests without duplicates.
