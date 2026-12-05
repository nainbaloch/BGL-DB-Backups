# Platform-neutral Architecture

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Layers
1. Presentation adapters: Windows Desktop, browser HTML, web app, or other client.
2. Application workflows: calculator transaction, report orchestration, email draft, imports, sync, audit filters.
3. Pure domain service: freight/HSD equations, basis validation, precision and effective dates.
4. Source adapters: Excel workbook, PSO source, management approvals.
5. Persistence ports: local DB, Supabase PostgreSQL, source-of-truth history.
6. Output adapters: HTML/print, Final PDF bilingual renderer, Outlook/email tables.

## Contracts
Use typed dates with explicit timezone/locale, decimal arithmetic for money/rates, immutable approval/provenance metadata, versioned source records, strict missing/invalid differentiation, idempotent save transactions. Define ports for testing independently of Python/C#/Java/Rust/JS.

## Current implementation reference
Windows Python/PySide6 implementation is in `bgl_app.py`, `bgl_support.py`; email/PDF modules under `modules/`. Separate HTML calculator reference exists. These are adapters, **not mandatory technologies**.
