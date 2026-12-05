# Database Architecture

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Logical cross-language entities (target design, NOT verified current physical schema)
FreightRecord, HSDRecord, RevisionBasis, AuditRecord, CalculatorTransaction, ReportArtifact, EmailArtifact, Operator, SourceProvenance, SyncEvent. Define keys and effective-date constraints only after inspecting production schema.

## Verified current Python SQLite local tables
`settings(key,value)`, `audit_log(id,ts,category,level,message,detail)`, `run_history(id,ts,kind,status,duration_ms,summary)`, `report_history(id,ts,kind,local_path,gdrive_path,status)`, `email_history(id,ts,to_addrs,cc_addrs,subject,status,error)`. These are logs/settings, **not evidence of persisted business freight/HSD tables**.

## Cloud scope
Project instructions name Supabase PostgreSQL with `freight_rates`, `hsd_rates`, audit-related records. Schema and RLS were not inspected live for this deliverable. Do not assert writes or alter schema/RLS. Secrets never embedded in client. Define idempotency/sync/conflicts and atomic transaction semantics before implementation.
