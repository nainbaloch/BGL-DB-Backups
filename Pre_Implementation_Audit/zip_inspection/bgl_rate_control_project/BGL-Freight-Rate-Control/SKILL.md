---
name: bgl-freight-rate-control
description: Maintain the Bridgeline Global Logistics "Freight Rate Control" dashboard (HSD diesel price -> freight rate impact). Use when editing any of its four menus, the shared core, the build, or deploying it to Blogger / static hosting.
---
# BGL Freight Rate Control

Vanilla HTML/CSS/JS (no framework, no backend). Four menus: **Date wise Impact, Freight History, HSD History, Calculator**.

## Workflow
1. Edit only `src/` (menu markup `menu.html`, menu logic `menu.js`, shared code in `src/shared/`).
2. Run `python build.py` -> regenerates `dist/` (combined `index.html`, 4 standalone pages, `blogger-gadget.html`).
3. Never hand-edit `dist/`. Never change a menu's source without re-reading its own `BUSINESS_RULES.md`.

## Hard rules
- The core formula (`HSD % change x impact% = freight % change`, impact default 50) is non-negotiable; see `BUSINESS_RULES.md`.
- Calculator Save and daily HSD entry always APPEND new rows - never overwrite.
- No external services (no Supabase, no hosted DB). Only allowed CDN: SheetJS (Excel export) and Google Fonts.
- Do not use `localStorage` outside `persist()/restore()/applyDraft()/consumeDraft()` in `core.js`; always inside try/catch.
- Every standalone page has exactly ONE navigation item: its own menu name.
- UI names are fixed: the first menu is called **Date wise Impact** (never "Date-wise Audit").
- Urdu/Roman Urdu is the owner's language; UI text stays English.

## Where things live
See `PROJECT_MANIFEST.md`. Each menu folder also has its own SKILL / MANIFEST / BUSINESS_RULES.
