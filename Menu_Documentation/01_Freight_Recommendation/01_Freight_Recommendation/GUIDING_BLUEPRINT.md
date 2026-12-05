# GUIDING_BLUEPRINT.md — 5-menu HTML Dashboard
## Logical layout
Dashboard shell
├── Freight Recommendation
├── Calculator
├── Freight History
├── Diesel History
└── Corporate Summary

## Shared source/data services
Approved workbook reader / normalized in-memory models
├── Freight revision history
├── HSD revision history
├── Automation settings / baselines
├── Daily Impact calculations
└── Corporate Summary calculations

## Menu contracts
- Freight Recommendation: read-only latest HSD + implemented current freight + formula recommendation + impact; clearly label estimate vs implemented.
- Calculator: input → validate → calculate → basis assignment → save transaction → history/audit refresh → status.
- Freight History: immutable historical market/retail revision view.
- Diesel History: immutable date-wise HSD history through 22-Oct-2026 inclusive for the specified view.
- Corporate Summary: management view driven by workbook structure, formulas, market/retail separation and Daily Impact.

## Integration boundary
HTML ↔ shared data/service layer ↔ Supabase (only after schema/RLS inspection)
BGL EXE ↔ explicit, versioned integration adapter (API/file contract/IPC to be selected only after source inspection)
No direct browser-to-desktop assumptions. No guessed localhost port, endpoint, database table, or filesystem path.

## Recommended integration sequence (design guidance, not implementation claim)
1. Freeze and fingerprint approved workbook + current HTML + EXE source.
2. Extract a canonical data dictionary from workbook sheets/cells.
3. Inspect Supabase schema/RLS and define ownership of each record.
4. Inspect EXE modules and identify safe service boundary.
5. Define versioned import/export contract and conflict policy.
6. Implement read-only sync first; validate parity.
7. Add controlled writes only after transaction and audit semantics are approved.
8. Run reconciliation and regression tests before packaging/deployment.

## Menu-specific flow
Freight Recommendation: Freight History + Diesel History source sheets; Automation Settings; Daily Impact; workbook recommendation formulas; dashboard rendering/export. No confirmed HTML DOM IDs/functions or database schema supplied.

## Design rules
Display latest approved HSD and implemented current freight separately. Recommendation is an estimate, not an approved/implemented freight revision. Respect workbook's own formulas and rounding (Daily Impact formula uses ROUND for calculated Market/Retail). Do not overwrite current implemented freight automatically. AI Audit in workbook says freight lock at Rs 3,703/T through 22-Oct-2026 baseline and do not overwrite absent approved revision.
