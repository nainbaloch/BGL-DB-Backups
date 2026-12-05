---
name: bgl-freight-history
description: Edit the "Freight History" menu of BGL Freight Rate Control (Read-only ledger of every freight revision (old, new, change)
---
# Freight History
Read-only ledger of every freight revision (old, new, change Rs, change %, note), sorted by date.

## How to edit
- Markup: `menu.html`; logic: `menu.js`; shared helpers/data: `../shared/core.js`.
- After changes run `python build.py` from the project root.
- Read `BUSINESS_RULES.md` in this folder first; the root one has the full formulas.
