---
name: bgl-date-wise-impact
description: Edit the "Date wise Impact" menu of BGL Freight Rate Control (Shows every freight revision against the HSD movement behind)
---
# Date wise Impact
Shows every freight revision against the HSD movement behind it, the 4 KPIs (latest freight, current HSD, recommended freight, adjustment) and the date-by-date recommendation trail.

## How to edit
- Markup: `menu.html`; logic: `menu.js`; shared helpers/data: `../shared/core.js`.
- After changes run `python build.py` from the project root.
- Read `BUSINESS_RULES.md` in this folder first; the root one has the full formulas.
