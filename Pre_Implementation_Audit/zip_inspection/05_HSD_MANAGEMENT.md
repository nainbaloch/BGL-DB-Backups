# HSD Management

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Record fields
Effective start/end date, old/new HSD, original publication/source reference, verification status, timestamps and operator. Official PSO/source archive preferred for missing dates only after actual verification; do not interpolate missing rates.

## Lookup
Effective-date intervals with unambiguous boundaries; handle same-day revision and overlapping source intervals as conflicts. A range start/end record is not sufficient if an arbitrary date inside interval is requested.

## Basis pending
Actual freight may be known without confirmed HSD revision basis. Mark `BASIS PENDING`; allow audit to report unknown expected values rather than attaching a guessed revision.
