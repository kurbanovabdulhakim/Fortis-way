---
name: cargoflow-crm-ingestion
description: Use when pushing freight leads, chat requests, or ATI.SU loads into MoveWise (CargoFlow) CRM and syncing CF-2026-XXXX IDs to fortisway.db
---

# CargoFlow (MoveWise) CRM Ingestion

## Overview

Standard workflow for safely pushing single or bulk freight leads into MoveWise CRM (`https://app.movewise.ru/api/v1`) via `scripts/movewise_client.py` without creating duplicates or polluting typed CRM fields.

## When to Use

- Adding new cargo leads from Telegram/chat, PDFs, or `ati_loads` into MoveWise CRM.
- Bulk-syncing `db/fortisway.db` leads (`cargo_leads`, `ati_loads`) to CRM.
- Updating `db/fortisway.db` with assigned `CF-2026-XXXX` request numbers.

**Do NOT use** for ad-hoc UI clicks when `MoveWiseClient` REST API is available.

## Core Rules

1. **Test Auth First:** Verify `MoveWiseClient().test_connection()` returns `ok: True` before any write.
2. **Deduplicate Against Live CRM:** Fetch `list_requests(limit=100)` and skip any lead whose normalized `(direction, cargo_name)` or ATI ID already exists.
3. **Clean Typed Fields:** Leave `carrier_contact_phone`, `client_id`, and `address` as `None` when unknown — never insert placeholder text like `"см. ATI.SU"`.
4. **Upward 500k UZS Rounding:** Convert USD/EUR quotes using the CBU rate and `ceil` up to `500 000 UZS`; record exact USD/EUR + UZS breakdown in `comment`.
5. **Dry-Run Before Live Push:** Always run with `--dry-run` first to inspect skip/create counts.
6. **Sync Back to SSOT:** Store the returned `CF-2026-XXXX` number and URL in `db/fortisway.db`.

## Quick Reference

```bash
# 1. Verify CRM API connectivity
python -c "from scripts.movewise_client import MoveWiseClient; print(MoveWiseClient().test_connection())"

# 2. Dry-run bulk ingestion
python scripts/push_all_cargos_to_crm.py --scope all --dry-run

# 3. Live ingestion (chat/DB leads only, or all including ATI.SU)
python scripts/push_all_cargos_to_crm.py --scope chat
python scripts/push_all_cargos_to_crm.py --scope all
```

## Common Mistakes

- **Creating duplicate China leads:** `CF-2026-0003`..`0007` are already in CRM; `ati_loads #1` (Тяньцзинь–Ташкент) overlaps with `CF-2026-0007`.
- **Closing lost leads as `Закрыта`:** Always use `Отменена заказчиком` and zero out revenue so CRM reports stay accurate.
