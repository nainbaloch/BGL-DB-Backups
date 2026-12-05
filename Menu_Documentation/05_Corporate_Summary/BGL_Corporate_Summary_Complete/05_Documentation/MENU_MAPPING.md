# MENU_MAPPING.md — Corporate Summary

## Approved menu scope
Workbook ke mutabiq management summary, market/retail calculations aur daily impact.

## Workbook / source basis
BGL_Freight_Fuel_Master_V2_UPDATED_22Oct2026.xlsx sheets: Corporate Summary (42 rows x 23 cols), Daily Impact (39 x 13), Automation Settings (20 x 3), Freight Recommendation, Freight, HSD Fuel, AI Audit. The 28-Oct workbook is a later version with differing HSD and Daily Impact extent; do not merge versions without approval.

## Data and UI mapping
Corporate Summary should be mapped cell-by-cell from workbook layout and formulas, including management report date, branch/market sections and summary totals. Supporting calculation mapping: Automation Settings provides baselines/current rates/impact settings; Daily Impact columns A-L provide date, Diesel, Current Rate, Market Diesel Change %, Market Impact %, Calculated Market, Cumulative Diesel Change %, Retail Impact %, Calculated Retail, Recommended, Impact, Source. Freight Recommendation summary references latest values. Exact Corporate Summary cells must be extracted from approved workbook before implementation; this document deliberately does not invent uninspected branch cell addresses.

## Dependencies
Corporate Summary; Daily Impact; Automation Settings; Freight Recommendation; Freight and HSD Fuel; source workbook; print/PDF/export; dashboard filters. Exact HTML bindings and EXE integration points NOT VERIFIED.

## Mapping confidence
- Workbook sheet/field evidence: inspected where explicitly named above.
- HTML DOM IDs and JS functions: NOT VERIFIED.
- EXE module/function mapping: NOT VERIFIED.
- Supabase table/column mapping: NOT VERIFIED.
- Do not create implementation names from this conceptual map.
