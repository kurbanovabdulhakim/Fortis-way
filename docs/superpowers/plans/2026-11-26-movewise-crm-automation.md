# MoveWise (CargoFlow) CRM Autonomous Lead Ingestion Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Enable autonomous, error-free creation of freight requests and leads in MoveWise (CargoFlow) CRM on behalf of logistics manager Abdulkhakim Kurbanov directly from chat and Telegram.

**Architecture:** A lightweight Python client (`scripts/movewise_client.py`) interfaces with CargoFlow REST API (`/api/v1`) using bearer token authorization. A lead processor extracts shipment parameters, verifies/creates clients in the directory, creates the request, sets the route, and records the assigned ID in `db/fortisway.db`.

**Tech Stack:** Python 3.10+, SQLite3 (`db/fortisway.db`), `urllib.request` / `requests`, Telegram Bot API.

**Spec:** [docs/CARGOFLOW_MOVEWISE_CRM_GUIDE.md](file:///c:/Users/user/Fortis-way/docs/CARGOFLOW_MOVEWISE_CRM_GUIDE.md)

## Global Constraints
- Base URL: `https://app.movewise.ru/api/v1`
- Auth Header: `Authorization: Bearer <cargoflow_token>`
- Default Responsible Manager: Курбанов Абдулхаким (`responsible`)
- Target Funnel: Main Freight Funnel (`Воронка заявок`), initial stage: `Новая` (ID 1 / New)
- Storage Single Source of Truth: All CRM request numbers (`CF-2026-XXXX`) must be linked in `db/fortisway.db` (`tariffs_routes` and `telegram_tasks`).
- Zero unhandled crashes: Network or auth failures must return structured error JSON without crashing daemon loops.

## Review Focus
1. **Token Expiration / Invalid Token:** When the stored token expires, the client must report a clear error and instruct how to refresh or re-authenticate.
2. **Missing Mandatory Fields:** If a lead lacks destination or cargo description, the client must set sensible defaults or prompt before submission.
3. **Client Deduplication:** Prevent creating duplicate client entities in `/api/v1/directories/clients` when the company already exists.
4. **Number Generation Failure:** Ensure response parsing handles both immediate number assignment (`CF-2026-XXXX`) and draft state gracefully.
5. **Idempotent Ingestion:** Submitting the same lead twice must not create duplicate requests in MoveWise.

---

### Task 1: MoveWise API Client & Session Manager

**Files:**
- Create: `scripts/movewise_client.py`
- Test: `tests/test_movewise_client.py`

**Interfaces:**
- Consumes: Config token from `.env` or `cargoflow_token`
- Produces: `MoveWiseClient` class with methods:
  - `get_me() -> dict`
  - `list_requests(params: dict) -> list[dict]`
  - `create_request(title: str, client_id: int = None, **kwargs) -> dict`
  - `update_request(request_id: int, payload: dict) -> dict`
  - `set_route(request_id: int, route_points: list[dict]) -> dict`
  - `move_stage(request_id: int, stage_id: int) -> dict`
  - `search_clients(query: str) -> list[dict]`
  - `create_client(name: str, phone: str = "", inn: str = "") -> dict`

- [ ] **Step 1: Write unit test for MoveWiseClient initialization and request payload formatting**

```python
# tests/test_movewise_client.py
import pytest
from scripts.movewise_client import MoveWiseClient

def test_client_init_and_headers():
    client = MoveWiseClient(token="mock_token_123")
    assert client.headers["Authorization"] == "Bearer mock_token_123"
    assert client.base_url == "https://app.movewise.ru/api/v1"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_movewise_client.py`
Expected: FAIL (ModuleNotFoundError: No module named 'scripts.movewise_client')

- [ ] **Step 3: Implement `MoveWiseClient` in `scripts/movewise_client.py`**

Implement standard library HTTP client with Bearer auth, timeout handling, JSON serialization, and methods for requests, clients, and routes.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_movewise_client.py`
Expected: PASS

- [ ] **Step 5: Verify live connectivity (read-only probe)**

Run: `python -c "from scripts.movewise_client import MoveWiseClient; print(MoveWiseClient().test_connection())"`

---

### Task 2: Automated Lead-to-CRM Request Builder

**Files:**
- Create: `scripts/create_crm_request.py`
- Test: `tests/test_create_crm_request.py`

**Interfaces:**
- Consumes: Raw text or structured dictionary representing a freight lead.
- Produces: `create_crm_lead(lead_data: dict) -> dict` returning created request number (`CF-2026-XXXX`), CRM link, and database record ID.

- [ ] **Step 1: Write test for lead parser and payload generator**

```python
# tests/test_create_crm_request.py
import unittest
from scripts.create_crm_request import parse_lead_text

class TestLeadParser(unittest.TestCase):
    def test_parse_lead_fields(self):
        text = "Ташкент - Германия, груз Текстиль 22т, 8000$ 50% аванс"
        parsed = parse_lead_text(text)
        self.assertIn("Германия", parsed["destination"])
        self.assertEqual(parsed["weight_tons"], 22.0)
        self.assertEqual(parsed["client_price"], 8000.0)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_create_crm_request.py`
Expected: FAIL

- [ ] **Step 3: Implement `parse_lead_text` and `create_crm_lead` in `scripts/create_crm_request.py`**

Extract route, vehicle type, cargo name, tonnages, price, currency, and payment terms via regex and rule-based dictionary. Connect with `MoveWiseClient` to push the created lead.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_create_crm_request.py`
Expected: PASS

---

### Task 3: Local SSOT Database Synchronization (`db/fortisway.db`)

**Files:**
- Modify: `scripts/sync_new_data_to_db.py`
- Modify: `db/schema.sql` (ensure `crm_request_id` and `crm_number` columns exist in `tariffs_routes` and `telegram_tasks`)

**Interfaces:**
- Consumes: CRM request ID and number from Task 2.
- Produces: Linked record in SQLite `tariffs_routes` and `telegram_tasks`.

- [ ] **Step 1: Write migration check for `crm_request_id` column**
- [ ] **Step 2: Implement idempotent SQLite updater linking MoveWise IDs**
- [ ] **Step 3: Verify with `python scripts/query.py --table tariffs_routes --json`**

---

### Task 4: Telegram Bot Integration (`/crm` Command & Auto-Registration)

**Files:**
- Modify: `scripts/telegram_bot.py`
- Test: `tests/test_telegram_crm_handler.py`

**Interfaces:**
- Consumes: Telegram message containing lead or `/crm <text>`
- Produces: Created request in MoveWise, instant 2-line confirmation sent back to Telegram:
  `✅ Заявка создана в CargoFlow: CF-2026-0002`  
  `Маршрут: Ташкент — Германия (Текстиль 22т, $8 000)`

- [ ] **Step 1: Write test for bot `/crm` command dispatcher**
- [ ] **Step 2: Implement command handling in `LibrarianRouter.handle_message`**
- [ ] **Step 3: Test dry-run lead creation and verify Telegram response formatting**
