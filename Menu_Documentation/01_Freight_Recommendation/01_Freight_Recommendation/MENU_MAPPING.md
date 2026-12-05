# MENU_MAPPING.md — Freight Recommendation

## Approved menu scope
Latest HSD, current freight, formula-based recommendation aur impact.

## Workbook / source basis
BGL_Freight_Fuel_Master_V2_UPDATED_22Oct2026.xlsx (reference baseline); later workbook versions exist and must be explicitly selected before production mapping.

## Data and UI mapping
Excel sheets: Freight Recommendation, Automation Settings, Daily Impact, Freight, HSD Fuel. Key cells/formulas observed in 22-Oct workbook: Freight Recommendation B5 references Automation Settings B5 (Latest Freight); D5 references Automation Settings B12 (Current HSD); F5 indexes latest Daily Impact column I (Calculated Retail); H5 indexes latest Daily Impact column J (Recommended). Daily Impact columns: A Date, B Diesel Rs/L, C Current Rate, D Market Diesel Change %, E Market Impact %, F Calculated Market, G Cumulative Diesel Change %, H Retail Impact %, I Calculated Retail, J Recommended, K Impact, L Source. Automation Settings rows include Market Diesel Base Rate, Current Market Base Rate, Current Retail Rate, Current Combined Freight and impact settings; exact row/cell references must be preserved from source workbook.

## Dependencies
Freight History + Diesel History source sheets; Automation Settings; Daily Impact; workbook recommendation formulas; dashboard rendering/export. No confirmed HTML DOM IDs/functions or database schema supplied.

## Mapping confidence
- Workbook sheet/field evidence: inspected where explicitly named above.
- HTML DOM IDs and JS functions: NOT VERIFIED.
- EXE module/function mapping: NOT VERIFIED.
- Supabase table/column mapping: NOT VERIFIED.
- Do not create implementation names from this conceptual map.
