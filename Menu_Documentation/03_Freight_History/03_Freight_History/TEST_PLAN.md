# TEST_PLAN.md — Freight History

## Functional tests
Row count vs source; date order and intervals; old/new market values; retail fields; total freight; blanks/dashes; remarks; duplicate/overlap detection report only; date filter; export/print; ensure history never mutates.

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
