---
name: bgl-hsd-history
description: Edit the "HSD History" menu of BGL Freight Rate Control (Daily diesel rate log plus a quick add-today's-rate form. In)
---
# HSD History
Daily diesel rate log plus a quick add-today's-rate form. Independent of freight changes.

## How to edit
- Markup: `menu.html`; logic: `menu.js`; shared helpers/data: `../shared/core.js`.
- After changes run `python build.py` from the project root.
- Read `BUSINESS_RULES.md` in this folder first; the root one has the full formulas.
