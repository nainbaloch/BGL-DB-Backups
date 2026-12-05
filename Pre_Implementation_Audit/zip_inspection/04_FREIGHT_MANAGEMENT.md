# Freight Management

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Distinct concepts
Local/Market Freight, Retail Freight, Total/Combined Freight, Announcement Rate, Expected Freight, Actual Freight are **separate values**. Record original source, effective date, status, revision basis and approvals. Never derive one category from another without verified business rule.

## Lifecycle
Source/import → inspect cells/date/rates → approval/reconciliation → effective rate history → calculator link → audit/report/export. Preserve old records. Same-date update requires traceable old/new versions or approved overwrite semantics.

## Controls
Check duplicate effective dates, missing components, wrong units and conflicting records. No automatic invented market/retail split. Display pending, conflicting and verified records clearly.
