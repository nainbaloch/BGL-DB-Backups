# TEST_PLAN.md — Diesel History

## Functional tests
Check cutoff 22-Oct-2026 inclusive; compare all source rows up to cutoff; start/end date ordering; old/new/inc/percent; duplicate dates flagged not removed; blank/incomplete records preserved; latest effective rate selected correctly; no 23-Oct+ records shown in this historical view.

## Integration/regression checks
- HTML navigation to/from this menu.
- No duplicate DOM IDs or undefined handlers after implementation.
- Data types, date boundaries and source provenance preserved.
- Supabase read/write only where authorized and verified.
- BGL EXE handoff tested against actual adapter contract; no assumed integration.
- CSV/PDF/print and desktop/mobile layouts.
- Error paths: missing data, invalid date, duplicate revision, stale source, failed persistence.
- Confirm no unrelated menu, historical data, workbook formulas, DB schema or RLS changed.

## Evidence status at documentation time
Documentation prepared from the user-defined scope and inspected workbook structures.
Runtime behavior, database persistence and EXE integration: NOT VERIFIED.
