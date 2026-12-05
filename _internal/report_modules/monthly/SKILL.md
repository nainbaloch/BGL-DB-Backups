---
name: bgl-freight-rate-control
description: Protect, audit, and modify the existing BGL Freight Rate Control business application. Use for any BGL task involving its HTML, calculator, HSD or freight data, Excel sources, audit/history, exports, local state, Supabase persistence, responsive layout, print output, or related technical documentation.
---

# BGL Freight Rate Control — Master Project Instructions

## Before Editing

1. Read this `SKILL.md` completely.
2. Read `PROJECT_MANIFEST.md`.
3. Read `BUSINESS_RULES.md`.
4. Inspect the current HTML from start to end.
5. Read the Technical Blueprint for architecture and mapping.
6. Inspect the actual Excel or source file for any task involving HSD, freight, dates, history, reconciliation, or source values.
7. Identify affected dependencies.
8. Make the smallest required change.
9. Validate affected and dependent functionality.
10. Report evidence.

If a required project file is unavailable, report it explicitly. Do not claim a strict comparison against a file that was not inspected.

## Source of Truth

Apply this priority order:

1. Latest explicit user-approved instruction or value
2. Approved Excel or source data
3. Approved official HSD or source record
4. Approved management freight record
5. Verified Supabase data
6. Current HTML implementation
7. Technical Blueprint or documentation
8. AI inference

Never replace missing business information with assumptions. If sources conflict, report the exact conflict instead of silently choosing one.

## Project Protection

This is an existing business application, not a blank project.

Never silently:

- Redesign unrelated UI.
- Remove existing functionality.
- Rename IDs or functions.
- Alter historical HSD or freight values.
- Alter formulas.
- Alter the database schema.
- Alter Supabase configuration.
- Alter RLS or security.
- Correct source anomalies.
- Invent missing dates or rates.

A request for one component authorizes changes only to that component and its required dependencies.

## Business Rules

Use these formulas exactly:

```text
HSD Difference = Current HSD - Old HSD

HSD Change % =
(HSD Difference / Old HSD) × 100

Expected Freight Change % =
HSD Change % × Impact %

Default Impact = 50%

Expected Freight INC/DEC =
Old Freight × Expected Freight Change % / 100

Expected New Freight =
Old Freight + Expected Freight INC/DEC

Actual vs Expected Difference =
Actual Freight - Expected New Freight
```

Use full precision internally. Round for display only unless an approved business rule explicitly requires intermediate rounding.

Never confuse or silently substitute:

- Local Freight
- Retail Freight
- Total Freight
- Announcement Rate
- Expected Freight
- Actual Freight

## Basis Pending

If Actual Freight is known but its exact HSD revision basis is not confirmed, keep the record as `BASIS PENDING`.

Never invent an HSD basis merely to complete an audit.

## Save Dependency

Treat Calculator Save as one business transaction:

```text
Validate
→ Calculate
→ freight record
→ HSD basis
→ Freight History
→ Date-wise Audit
→ local state
→ Supabase
→ refresh affected views
→ save status
```

Do not report complete Save success if required Supabase persistence failed.

## Database

Supabase is the cloud persistence layer.

Core tables:

- `freight_rates`
- `hsd_rates`

Inspect the current schema before database changes.

Never expose service-role keys, database passwords, or private secrets in client-side code. Do not weaken RLS to make an operation work.

## Excel and Source Data

Treat uploaded Excel and master files as business source data.

- Inspect the actual workbook when relevant.
- Preserve original source values.
- Identify formulas, duplicates, blanks, invalid dates, and conflicts.
- Do not silently modify the original workbook or infer missing rates.

## HTML Change Protocol

Before editing, follow this dependency trace:

```text
Inspect current implementation
→ identify DOM IDs
→ identify functions
→ identify CSS
→ trace data dependencies
→ check database impact
→ check Audit impact
→ check export impact
→ check responsive and print impact
→ modify minimum required code
```

After editing, validate:

- HTML and JavaScript syntax
- Duplicate IDs
- Missing DOM references
- Undefined functions
- Duplicate `const` or `let` declarations
- Event handlers
- Affected calculations

## QA

Test as applicable:

- Navigation
- Audit filters
- HSD lookup
- Calculator
- Formula
- Calculate
- Save
- Freight History
- Date-wise Audit
- HSD History
- Same-date update
- `localStorage`
- Supabase read and write
- CSV
- Print PDF
- Desktop and mobile layout
- Error handling
- Basis Pending

Do not assume a feature works merely because its function exists.

## Read-Only Requests

If asked to audit, review, or check, do not modify files.

Classify findings as `Critical`, `High`, `Medium`, or `Low`.

For each issue, provide:

- Component
- Function or ID
- Current behavior
- Expected behavior
- Dependency impact
- Recommended fix

## Implementation Requests

Use this sequence:

```text
Inspect → Plan → Modify → Validate → Regression Test → Report
```

Do not repeatedly ask for confirmation when the requested technical change is already clear. Ask only when a missing business fact could cause an incorrect business-data decision.

## Evidence Rule

Never claim any of the following unless that exact claim has been verified:

- Fixed
- Fully working
- Tested
- Connected
- Saved to Supabase
- Production ready

Distinguish these states explicitly:

- `IMPLEMENTED`
- `STATICALLY VALIDATED`
- `RUNTIME TESTED`
- `DATABASE VERIFIED`
- `NOT VERIFIED`

## Report After Every Change

Use these sections:

- `CHANGED`
- `UNCHANGED`
- `DATABASE`
- `TESTED`
- `KNOWN ISSUES`
- `DELIVERABLE`

## Final Rule

Keep UI, business formulas, Excel and source data, Audit, Freight History, HSD History, Calculator, exports, local state, and Supabase consistent.

When uncertain, preserve verified data and ask or report rather than inventing a business fact.

## Monthly PDF scoped workflow

Before any Monthly PDF edit, read `BUSINESS_RULES.md`, `README.md`, inspect `bgl_monthly_dispatch.py`, the approved `resources/Urdu_Sep26_Approved_Visual_Reference.pdf`, current Excel dispatch workbook, confirmed HSD history, app integration entry points, and original HTML only if reused for calculator/UI dependencies. Reconcile exact source rows and compare financial totals, then render/review both PDF pages for BOTH Urdu and English. Avoid changing the standalone HTML Dashboard or Supabase when working solely on offline Monthly PDF. Never claim language selector, red/green comparison, or auto-export works until those exact paths are tested.


## Monthly PDF Source protocol
- Runtime print layout is `resources/monthly_print_template.html`; `Monthly_Blank_Master_Visual.pdf` is a reference, not business-data storage.
- Never embed a specific month's dispatch values into module code.
- Before declaring complete, test both languages, full-month page overflow, date grouping, and exact Red/Green sign.
- Globe selector in the main app is an integration dependency, not a feature automatically provided by this module.
