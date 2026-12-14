# Carrier Qualification & Smart Lead Routing Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Qualify all carriers via WhatsApp, classify them into 4 strict geographic/service categories in `db/fortisway.db`, and automatically route future leads to the exact matching specialists.

**Architecture:** A SQLite table `carrier_catalog` stores each carrier's mobile number, company, services, and `region_category` (`UZBEKISTAN`, `CHINA`, `CIS`, `INTERNATIONAL_ALL`, or `UNCLASSIFIED`). `scripts/whatsapp_broadcast.py` sends batched qualification messages via WhatsApp Desktop, responses are classified into the 4 categories, and `scripts/route_lead_to_carriers.py` formats incoming leads and sends them only to matching carriers.

**Tech Stack:** Python 3.10+, SQLite3 (`db/fortisway.db`), Win32 WhatsApp Desktop automation (`scripts/whatsapp_broadcast.py`), OpenPyXL.

**Spec:** User requirements (2026-11-26) for 4-category carrier segmentation (`UZBEKISTAN`, `CHINA`, `CIS`, `INTERNATIONAL_ALL`) and targeted lead dispatch.

## Global Constraints
- Categories are strictly one of: `UZBEKISTAN`, `CHINA`, `CIS`, `INTERNATIONAL_ALL`, `UNCLASSIFIED`.
- Never message the same phone twice in the same campaign (`logs/whatsapp_campaigns.jsonl`).
- Always pace WhatsApp outreach in safe batches (`--limit 25 --delay 5.0`) to prevent account blocks.
- Keep `db/fortisway.db` as the Single Source of Truth (SSOT).

## Review Focus
1. **WhatsApp Window Missing / Locked:** Must fail fast with `NO_WHATSAPP_WINDOW` instead of pasting into an active code editor or browser.
2. **Unregistered Numbers:** Must detect "не зарегистрирован в WhatsApp" modal and mark `NOT_ON_WHATSAPP` in `carrier_catalog`.
3. **Rate Limiting / Spam Risk:** Enforce batch limit (`25` per batch) and human delay (`>= 4.5s`).
4. **Multi-Region Carriers:** Carriers handling both CIS + China + Europe must go into `INTERNATIONAL_ALL` so they receive leads from all international routes.
5. **Lead Formatting:** Outbound lead RFQs must include greeting, route, cargo, weight/volume, vehicle type, and Abdulkhakim's signature.

---

### Task 1: Carrier Catalog Table & Initial Seeding (`db/fortisway.db`)

**Files:**
- Create: `scripts/init_carrier_catalog.py`
- Modify: `db/fortisway.db`

**Interfaces:**
- Produces: SQLite table `carrier_catalog (id, company, contact_name, phone_digits, region_category, services, vehicle_types, whatsapp_status, notes, updated_at)` populated from `База перевозчиков.xlsx`.

- [ ] **Step 1: Create `carrier_catalog` table and seed 276 mobile contacts from Excel**
- [ ] **Step 2: Verify count with `python scripts/query.py --table carrier_catalog --json`**

---

### Task 2: WhatsApp Qualification Outreach (`scripts/whatsapp_broadcast.py`)

**Files:**
- Use: `scripts/whatsapp_broadcast.py`
- Create: `scripts/messages/qualify_carrier.txt`

**Interfaces:**
- Consumes: `carrier_catalog` (`UNCLASSIFIED` contacts) + `scripts/messages/qualify_carrier.txt`
- Produces: Logged outreach in `logs/whatsapp_campaigns.jsonl` (`campaign="qualify_carriers_2026_11"`)

- [ ] **Step 1: Write qualification message template asking region scope (UZ / China / CIS / International) & services**
- [ ] **Step 2: Run `--dry-run` to verify exact recipient list**
- [ ] **Step 3: Send in safe batches (`--limit 25 --delay 5.0 --send`) with WhatsApp Desktop open**

---

### Task 3: Reply Classification & Catalog Update (`scripts/classify_carrier_reply.py`)

**Files:**
- Create: `scripts/classify_carrier_reply.py`
- Test: `tests/test_carrier_routing.py`

**Interfaces:**
- Consumes: Carrier reply text + phone digits
- Produces: Updated `region_category` (`UZBEKISTAN`, `CHINA`, `CIS`, `INTERNATIONAL_ALL`) and `services` in `carrier_catalog`.

- [ ] **Step 1: Write failing unit test for classifying UZ-only, China-only, CIS-only, and International replies**
- [ ] **Step 2: Implement keyword + rule-based classifier and DB updater**
- [ ] **Step 3: Run unit tests to verify PASS**

---

### Task 4: Smart Lead Formatter & Targeted Carrier Dispatcher (`scripts/route_lead_to_carriers.py`)

**Files:**
- Create: `scripts/route_lead_to_carriers.py`
- Test: `tests/test_carrier_routing.py`

**Interfaces:**
- Consumes: Raw lead text (`"Ташкент - Германия, текстиль 22т..."` or `"Шанхай - Ташкент..."`)
- Produces: Formatted RFQ message + list of matching carriers from `carrier_catalog` (`CHINA` + `INTERNATIONAL_ALL` for China loads; `CIS` + `INTERNATIONAL_ALL` for CIS; `UZBEKISTAN` for domestic).

- [ ] **Step 1: Write failing test verifying China lead selects `CHINA` + `INTERNATIONAL_ALL` and excludes `CIS` / `UZBEKISTAN`**
- [ ] **Step 2: Implement lead-to-category router and formatter**
- [ ] **Step 3: Run `python -m unittest tests/test_carrier_routing.py -v` and verify PASS**
