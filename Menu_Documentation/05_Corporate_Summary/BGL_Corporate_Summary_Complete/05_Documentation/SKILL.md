# SKILL.md — BGL Freight & Fuel Documentation / Integration
Before any implementation:
1. Read this SKILL.md, PROJECT_MANIFEST.md, BUSINESS_RULES.md and GUIDING_BLUEPRINT.md.
2. Inspect the current 5-menu HTML completely from first to last line.
3. Inspect the exact legacy `index.html` before documenting Calculator internals.
4. Inspect the approved Excel workbook and formulas; preserve source values.
5. Inspect the BGL EXE source ZIP/project tree and identify its actual architecture.
6. Inspect Supabase schema and RLS before any DB mapping or changes.
7. Trace each menu: UI → DOM → JS → validation → calculations → data model → persistence → audit/history → exports → responsive/print.
8. Make only the smallest authorized change.
9. Validate affected and dependent behavior; distinguish static validation, runtime tests and database verification.
10. Report evidence and unresolved items.

Protection:
- Never invent IDs, functions, columns, API endpoints, IPC contracts or source values.
- Never silently alter formulas, historical values, schema, RLS, Supabase credentials/config, unrelated UI or EXE features.
- Never expose service-role keys or passwords in HTML/client code.
- Do not call a calculated recommendation an approved/implemented freight rate.
- BASIS PENDING must remain pending when HSD basis is unconfirmed.
- Save is not successful until required database persistence and view refresh are verified.

Required report after a change:
CHANGED / UNCHANGED / DATABASE / TESTED / KNOWN ISSUES / DELIVERABLE.
Use evidence labels: IMPLEMENTED, STATICALLY VALIDATED, RUNTIME TESTED, DATABASE VERIFIED, NOT VERIFIED.
