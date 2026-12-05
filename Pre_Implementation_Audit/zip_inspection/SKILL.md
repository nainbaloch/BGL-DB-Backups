# Implementation Skill and Protection Protocol

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

Before changes: read this document and manifest and business rules → inspect whole latest code/reference → inspect actual workbook when dates/freight/HSD/source are relevant → trace affected dependencies → specify minimal change. Do not silently rewrite history, schemas, formulas, IDs, RLS or UI. Before release: static validation, unit tests, integration tests, Windows runtime, visual PDF comparison, database verification. Never mark fixed/connected/production-ready without direct evidence. After changes report CHANGED, UNCHANGED, DATABASE, TESTED, KNOWN ISSUES, DELIVERABLE with statuses IMPLEMENTED / STATICALLY VALIDATED / RUNTIME TESTED / DATABASE VERIFIED / NOT VERIFIED. Review-only requests must not mutate source. Preserve Retail vs Local/Market/Total/Expected/Actual distinctions and BASIS PENDING.
