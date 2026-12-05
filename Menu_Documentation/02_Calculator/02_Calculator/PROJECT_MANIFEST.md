# PROJECT_MANIFEST.md
Project: BGL Freight & Fuel — HTML Dashboard (5-menu documentation pack)
Menu scope is defined by the user's explicit five-menu list:
1 Freight Recommendation
2 Calculator
3 Freight History
4 Diesel History (through 22-Oct-2026)
5 Corporate Summary

Source baseline inspected:
- `BGL_Freight_Fuel_Master_V2_UPDATED_22Oct2026.xlsx` (9 sheets)
- `BGL_Freight_Fuel_Master_UPDATED_28Oct2026.xlsx` (later version; distinct and not silently merged)
- `Fuel HSD + Freight.xlsx` (Freight and HSD Fuel sheets)
- Project notes on the BGL EXE indicate a separate PySide6 desktop app with 10 menus; that is not the same as this 5-menu HTML dashboard.

Status:
- Documentation basis: workbook structures and user-approved menu definitions.
- Current 5-menu HTML source: NOT VERIFIED in this documentation run.
- Exact DOM IDs, JS function names, CSS selectors, event handlers and localStorage keys: NOT VERIFIED.
- Current Supabase schema, RLS policies, URL/config and read/write mapping: NOT VERIFIED.
- Current BGL EXE source tree, Python modules, Qt signals/slots, IPC/API bridge and packaging config: NOT VERIFIED.
- No code, workbook, database schema, RLS or EXE files changed.
- Any mapping that depends on unavailable code/schema is marked conceptual/pending; do not treat it as implemented.

Source precedence:
Latest explicit user-approved instruction > approved workbook/source data > approved official HSD/source record > approved management freight record > verified Supabase data > current implementation > blueprint > inference.
