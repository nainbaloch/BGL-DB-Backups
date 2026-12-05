# Known Issues and Risk Register

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## CRITICAL
**C-01 — Incomplete final workflow validation** — Component: Reports/Email/Calculator Save; actual current source contains menu hooks but business-data mapping, Windows runtime and cloud transaction success are not verified. Expected: independently proven end-to-end data flow. Dependency: all outputs and save status. Fix: verified adapters and end-to-end tests.

## HIGH
**H-01 — Calculator print unusable** — Component: `CalculatorScreen.print_html` / `a.pdf`. Actual: page 1 nearly unreadably scaled; second page orphan lines. Expected: legible, deliberate pagination. Dependency: print/PDF management use. Fix: CSS/Qt printer page measurements and screenshot QA.

**H-02 — Calculator cross-panel rounding/label contradiction** — Source result prints 0% / Rs 3, while detail shows +0.07% / Rs 2.52. Expected: full-precision internally, unambiguous display with explicit rounding and true percent. Dependency: approvals and audits. Fix: single results object for both panels.

**H-03 — Freight basis mislabeled Retail** — Source result `New Retail Freight` but input only Old Freight 3703. Expected: basis-known labels, distinguish combined/local/retail. Fix: bind source-approved basis.

**H-04 — Final PDF external payload only** — `ReportsScreen._final_pdf`; current code selects JSON rather than validated workbook automatic mapping. Expected: approved source adapter and consistency. Fix: provenance-aware mapping; never guess.

**H-05 — Email external payload and attachment pending** — `EmailScreen._email_html` + Outlook workflow. Expected: approved current-month tables and historical PDF attached. Fix: integration tests on Windows.

## MEDIUM
**M-01 — Legacy Monthly source remains in build** — Build hidden-import includes `bgl_monthly_dispatch` despite separate Monthly PDF exclusion. Should not generate unrequested reports; keep legacy source until dependent behavior mapped and approved.

**M-02 — PDF pagination/RTL full month unverified** — Test 31-day and large period tables on Windows.

**M-03 — Supabase schema/security unverified** — Do not claim connected; schema/policies need read-only inspection prior to modifications.

## LOW
**L-01 — Filename uses “Daywise”** — historical file naming only; canonical feature name is **Final PDF Source**. Avoid confusing it with additional Monthly module.
