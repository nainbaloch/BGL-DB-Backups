# Date-wise Audit

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Comparison
For each date and verified freight basis, compute expected freight from approved HSD revision and impact; compare to actual when known. Keep market, retail, total separate. Unknown basis -> `BASIS PENDING`, do not synthesize variance.

## Filters and actions
Effective date/date range, status, HSD direction, impact %, search; row edit/delete requiring authorization and cascade review; CSV/XLSX print exports must reflect same source snapshot, filters and full precision internally.

## Event semantics
Save transaction updates Freight History, HSD Basis, Date-wise Audit, local state and database or reports failure. Reconcile local/cloud divergence explicitly.
