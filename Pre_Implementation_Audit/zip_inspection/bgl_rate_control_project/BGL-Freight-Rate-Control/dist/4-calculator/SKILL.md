---
name: bgl-calculator
description: Edit the "Calculator" menu of BGL Freight Rate Control (Enter old/current HSD and old/actual freight, see the recomm)
---
# Calculator
Enter old/current HSD and old/actual freight, see the recommended freight, and Save to create a Date wise Impact + Freight History + HSD History entry.

## How to edit
- Markup: `menu.html`; logic: `menu.js`; shared helpers/data: `../shared/core.js`.
- After changes run `python build.py` from the project root.
- Read `BUSINESS_RULES.md` in this folder first; the root one has the full formulas.
