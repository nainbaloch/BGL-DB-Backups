# MENU_MAPPING.md — Calculator

## Approved menu scope
Purane index.html wala HSD-to-freight calculator.

## Workbook / source basis
Workbook reference supports HSD/Freight history and the project's master business rules. Exact legacy index.html was not available as readable source in the current evidence set; legacy DOM IDs, function names, localStorage keys, and persistence behavior are NOT VERIFIED.

## Data and UI mapping
Conceptual mapping only until the exact legacy index.html is supplied: input HSD revision (old/current), old freight, impact percentage (default 50% per master project rule), then output HSD difference, HSD change %, expected freight change %, INC/DEC, expected new freight, actual-vs-expected difference. Save dependency chain must map calculator output to freight record, HSD basis, Freight History, Date-wise Audit, local state, Supabase and refreshed views. Exact table/column names must be inspected before coding.

## Dependencies
Legacy index.html; formula implementation; HSD revision lookup; freight revision record; Freight History; Date-wise Audit; localStorage; Supabase; export/print. Save is a transaction and cannot be reported successful if required Supabase persistence fails.

## Mapping confidence
- Workbook sheet/field evidence: inspected where explicitly named above.
- HTML DOM IDs and JS functions: NOT VERIFIED.
- EXE module/function mapping: NOT VERIFIED.
- Supabase table/column mapping: NOT VERIFIED.
- Do not create implementation names from this conceptual map.
