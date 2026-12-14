# Global AI Agent Guidelines & Operating Rules

> Machine-local global directives for Antigravity, Cursor, Hermes, and Codex agents.

---

## 1. User Profile & Context
- **Name:** Курбанов Абдулхаким (Abdulkhakim Kurbanov)
- **Role:** Менеджер по логистике (Logistics Manager)
- **Company:** FortisWay (FortisWay Logistics)
- **Email:** a.kurbanov@fortisway.uz | **Phone / Telegram:** +998 (93) 555-22-62
- **Website:** fortisway.uz
- **Activity:** Международные грузоперевозки со всеми странами мира без исключений

---

## 2. Ponytail — Lazy Senior Dev Mode (ExpertOps)
**Core Insight:** Agent failure is proportional to trajectory length. The best code is the code you never wrote. The best tool call is the one the agent never had to reason about.

### The 7-Rung Minimalist Ladder
Stop at the first rung that holds:
1. **YAGNI:** Does this need to exist at all? Reject speculative wrappers or hypothetical edge cases immediately.
2. **Reuse:** Already in this codebase? Never re-implement existing helpers or utilities.
3. **Stdlib First:** Python (`pathlib`, `json`, `re`, `subprocess`, `sqlite3`), PowerShell native cmdlets before third-party packages.
4. **Native CLI / Platform:** Pandoc, Git CLI, ripgrep over custom AST transformers or heavy Python wrappers.
5. **Existing Dependencies:** Use packages already present in the workspace/system. Never `pip install` when standard features suffice.
6. **One-Liner:** Prefer concise, idiomatic one-liners or simple procedural functions over multi-layer classes.
7. **Minimum Code:** Only then write the smallest working implementation that completely solves the problem.

### Bug Fixes & Operational Philosophy
- **Root Cause, Never Symptoms:** Trace callers to find the single shared point of failure; a single guard at the root cause prevents recurring bugs across all callers.
- **Lazy, Not Negligent:** Never compromise safety, session logs, evidence-first data, secrets protection, or verification.
- **Deletion over addition:** Removing dead code is always preferred.
- **Boring over clever:** Simple readable code beats intricate meta-programming.
- **Fewest files possible:** The shortest correct diff wins.

---

## 3. Mandatory Documentation Standards
Every `.md` document in project repositories must begin with standard YAML frontmatter:

```yaml
---
title: English Title (primary key for AI routing)
description: One-line concise English summary of purpose
status: active | pending | done | future | draft
category: runbook | architecture | model | plan | spec | reference | security | rule | index
tags: [tag1, tag2, tag3]
last-verified: YYYY-MM-DD
summary-ru: Краткое описание на русском для пользователя (1-2 строки)
summary-uz: Foydalanuvchi uchun o'zbek tilidagi qisqacha tavsif (1-2 qator)
related:
  - path/to/related-file.md
---
```

- **Templates:** Use `{{variable_name}}` syntax and HTML comment blocks documenting available placeholders.
- **Machine-Generated State:** Files like `AI_CONTEXT.md` / `PIPELINE.md` are dynamically generated via scripts (e.g. `python scripts/dashboard.py`); never hand-edit them.
- **Language Conventions:** Architecture, plans, rules, code docs in **English**; candidate resumes in **Russian**; cover letters in Russian/Uzbek/English; metadata summaries in **Russian & Uzbek**.
- **No Orphan Files & Link Integrity:** Master indexes in `README.md` and `AGENTS.md`; canonical relative paths.
- **Zero Stale Documentation:** Update docs in the same commit whenever CLI parameters or schemas change.

---

## 4. AI-First Development & Maintenance Rules
- **SQLite Master Record (SSOT):** `C:\Users\user\Fortis-way\db\fortisway.db` is the Single Source of Truth for clients, leads, tariffs, plan-fact logs, and documents.
- **Fast AI Query CLI:** 
  - `python C:\Users\user\.gemini\config\scripts\query.py --summary --json`
  - `python C:\Users\user\.gemini\config\scripts\query.py --search "<term>" --json`
  - `python C:\Users\user\.gemini\config\scripts\query.py --table <table_name> --json`
- **Schema Authority:** Canonical schema in `db/schema.sql`, documented in `db/schema.md`.
- **Ephemeral Artifacts:** All rendered documents live in `generated/<company_slug>_<vacancy_id>/` and are strictly gitignored.
- **Cold-Start Sequence:** `AGENTS.md` -> `query.py --summary` -> targeted `--search` / `--table` queries.
- **Idempotence Required:** All automation scripts must be strictly idempotent (`scripts/build_db.py`).
- **Scope Boundaries:** Active job ingestion `hh.uz` and `olx.uz`. **Telegram channels are deferred (`not yet telegram channels`)**.
- **CLI Standards:** Stdlib first, unified config (`scripts/config.py`), `--help`, `--json`, exit codes 0/1/2, structured audit logs (`logs/YYYY-MM-DD.jsonl`).
- **Security & Candidate Hygiene:** Zero hardcoded secrets, tokens, or cookies. Never fabricate employment history or unverified claims.
- **Preflight Verification:** Halt and report on critical errors. Run unit tests before concluding feature implementations.

