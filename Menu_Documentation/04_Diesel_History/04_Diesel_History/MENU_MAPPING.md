# MENU_MAPPING.md — Diesel History

## Approved menu scope
HSD ki date-wise history, user-specified cutoff 22 October 2026 tak.

## Workbook / source basis
Source workbook sheet HSD Fuel. Columns observed: Start, End, OLD, NEW, INC, Percent, Remarks. The 22-Oct-2026 master workbook includes HSD Fuel with 117 rows; 28-Oct-2026 workbook is a later distinct version and must not silently replace the requested 22-Oct cutoff.

## Data and UI mapping
Map Start/End effective dates, OLD HSD, NEW HSD, INC, Percent and Remarks from HSD Fuel. Display date-wise history only through 22-Oct-2026 for this menu's specified scope. Keep the workbook's actual date intervals, duplicate rows and blanks visible/flagged; do not deduplicate or repair without approval.

## Dependencies
HSD Fuel sheet; Freight Recommendation latest-HSD lookup; Calculator HSD basis lookup; Corporate Summary/Daily Impact; export/print. Exact HTML IDs/functions and EXE bridge are NOT VERIFIED.

## Mapping confidence
- Workbook sheet/field evidence: inspected where explicitly named above.
- HTML DOM IDs and JS functions: NOT VERIFIED.
- EXE module/function mapping: NOT VERIFIED.
- Supabase table/column mapping: NOT VERIFIED.
- Do not create implementation names from this conceptual map.
