# INTEGRATION_RULES.md — Diesel History

## Scope
HSD ki date-wise history, user-specified cutoff 22 October 2026 tak.

## Required integration behavior
1. Treat approved workbook values/formulas as source data; never rewrite the original workbook.
2. Keep this menu's data ownership and read/write permissions explicit.
3. Use a shared typed data model; preserve date, numeric precision, blanks and source remarks.
4. HTML must call a documented service layer; do not hardcode guessed EXE endpoints or browser filesystem access.
5. EXE integration must use a versioned contract selected only after inspecting the actual PySide6 source. Possible mechanisms (API, file exchange, IPC) are options, not confirmed current architecture.
6. Supabase writes require schema and RLS inspection; never weaken RLS or expose service-role credentials.
7. Log source version, effective date, record identity and reconciliation status.
8. On mismatch, report the conflict; do not silently choose or overwrite.
9. Read-only menus must not mutate source history.
10. Exports must state their data cutoff and source workbook/version.

## Menu-specific constraints
HSD Difference = NEW - OLD. Percent = INC / OLD where workbook formula supports it. Preserve source values/formulas and precision. Date-wise HSD history is separate from current/latest HSD KPI and from freight recommendation. Do not infer missing rate/date. If exact revision basis for an actual freight entry is not known, BASIS PENDING.

## Unverified implementation details
Current HTML IDs/functions, EXE class/method names, DB tables/columns, API/IPC contract and deployment configuration are NOT VERIFIED.
