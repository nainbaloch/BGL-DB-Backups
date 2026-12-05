# INTEGRATION_RULES.md — Freight Recommendation

## Scope
Latest HSD, current freight, formula-based recommendation aur impact.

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
Display latest approved HSD and implemented current freight separately. Recommendation is an estimate, not an approved/implemented freight revision. Respect workbook's own formulas and rounding (Daily Impact formula uses ROUND for calculated Market/Retail). Do not overwrite current implemented freight automatically. AI Audit in workbook says freight lock at Rs 3,703/T through 22-Oct-2026 baseline and do not overwrite absent approved revision.

## Unverified implementation details
Current HTML IDs/functions, EXE class/method names, DB tables/columns, API/IPC contract and deployment configuration are NOT VERIFIED.
