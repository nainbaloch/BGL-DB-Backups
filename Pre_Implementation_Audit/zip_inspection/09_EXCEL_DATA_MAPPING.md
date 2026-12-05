# Excel Source and Mapping

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Source of truth
Approved source workbook and official HSD documents outrank application defaults. Workbook data is not to be overwritten to make import succeed.

## Mapping contract (conceptual, requires actual workbook sheet/column mapping approval)
`FreightRecord`: effective date, rate basis type, old/new/actual rate, location, source workbook/sheet/cell, verification and HSD basis; `HSDRecord`: effective period, old/new value, official source; `DispatchRow`: date, vehicle/trip, tonnage, selling freight, workbook provenance; `ReportDisplayPayload`: five KPIs, period rows, day rows, totals, status, verified basis.

## Validation
List sheets/headers, detect dates stored as strings/Excel serials, blank cells, duplicate keys, formulas vs cached values, pivots vs individual rows, conflicting rates, anomalous source ranges. Do not infer missing rates or totals from visual tables.

## Current status
The desktop code contains workbook access through `openpyxl` and optional Windows Excel COM; exact column mapping is implementation-specific and **not automatically approved for a rewritten system**. The new Final PDF and Email renderers use manual external JSON, not Excel-native automatic mappings.
