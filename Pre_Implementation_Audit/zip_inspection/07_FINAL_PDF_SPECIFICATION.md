# Final PDF Source Specification

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Identity
`modules/final_pdf/generate_pdf.py` (legacy package filename contains `Daywise`). This is **THE FINAL PDF SOURCE**, not an additional Monthly PDF. Render a bilingual Urdu/English report from externally validated display data.

## Supplied template capabilities (source, not Windows runtime verified)
A3 landscape, bilingual blank reference pages, company logo/header, five KPIs, dynamic rate-period rows and date-wise rows, status-colored shortfall/excess, totals, selected final day. Output may span two pages in blank template; full dynamic overflow not verified.

## Required display-only interface
`language`, selected month/year, `end_day`, `kpis` (five), `period_rows` (7 display cells/row), `day_rows` (day number -> 7 display cells), `total`, output path. Values **must** be approved upstream. Renderer may not fabricate missing rows/trips/HSD, calculate actual/expected or alter status flags.

## Current desktop wiring
Reports menu has Final PDF Generate action and external JSON selector; automatic Excel/dispatch data mapping remains **PENDING**. Reports still contain some legacy report code; removal of legacy internals was not verified.

## Acceptance
Urdu/English actual Windows generated PDFs, A3 page geometry, full populated-month pagination, source-row reconciliation, original logo, date range, five KPIs, red/green/neutral sign rules, Unicode/RTL rendering, visual compare with approved reference. Blank-template pass does not imply full report pass.
