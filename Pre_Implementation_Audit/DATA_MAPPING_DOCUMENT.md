# BGL Freight & Fuel — Data Mapping Document

**Date:** 01-Nov-2026 · **Purpose:** Excel Workbook → Database → Software Views ka poora mapping
**Rule:** Master workbook read-only source hai; database hi software ka data store hai; har view approved engine se values leta hai.

---

## 1. Excel Workbook → Database (Importer mapping)

### Sheet "Freight" → table `freight_rates`
*(importer: WorkbookImporter.cs — row 3 se, column numbers = workbook columns)*

| Workbook column | Sheet header | DB column | Type | View me kahan use hota hai |
|---|---|---|---|---|
| C (3) | Start | `effective_date` | TEXT | Revision Review (Freight Date), Freight History, audit — **business key** (unique partial index) |
| D (4) | End | `period_end` | TEXT | traceability (M002) |
| E (5) | OLD Market | `old_market` | REAL | traceability |
| F (6) | INC | `inc_market` | REAL | traceability |
| G (7) | Percent | `pct_market` | REAL | traceability |
| H (8) | New | `new_market` | REAL | **Revision Review (Local Freight)**, Dashboard cards, Calculator settings |
| I (9) | OLD Retail | `old_retail` | REAL | traceability |
| J (10) | INC | `inc_retail` | REAL | traceability |
| K (11) | New Retail | `new_retail` | REAL | **Revision Review (Retail Freight)** |
| L (12) | Parcent | `pct_retail` | REAL | traceability |
| M (13) | Total Freight | `total_freight` | REAL | **Actual Total** (har view), Dashboard KPI |
| N (14) | Remarks (Urdu) | `remarks` | TEXT | Freight History (Source/Note), audit Recommendation column |
| — | — | `hsd_basis_status/start/end/old_rate/new_rate` | | Audit basis (BUSINESS_RULES §8) — Calculator save se bharta hai |
| — | — | `source_sheet`, `source_row`, `data_flag`, `source_url` | M002 | traceability + anomaly flags |
| — | — | `created_at/updated_at/created_by/device_id/version/deleted_at/sync_status` | M001 §3.2 | audit + future sync |

### Sheet "HSD Fuel" (30-Oct workbook me naam "Diesel" — alias support) → table `hsd_rates`

| Workbook column | Header | DB column | View me kahan |
|---|---|---|---|
| C (3) | Start | `start_date` | HSD History, Fuel/Diesel menu |
| D (4) | End | `end_date` | HSD History + per-day effective rate series |
| E (5) | OLD | `old_rate` | HSD History (Old HSD) |
| F (6) | NEW | `new_rate` | **Effective rate har view ka source** (Daily Impact, Calculator auto-fill, KPIs) |
| G (7) | INC | `inc` | HSD History (Difference) |
| H (8) | Percent | `pct` (fraction) | HSD History (Change %) |
| I (9) | Remarks | `remarks` | Data Flag column ("Duplicate source entry" waghera) |
| — | — | `data_flag` | Flagged rows count (Dashboard), anomalies visible |
| — | — | `source_sheet`+`source_row` | **HSD idempotency identity** (unique partial index, M002) |
| — | — | `source_sheet='PSO'` | PSO auto-sync rows (start_date par unique index, M004) |

### Sheet "Daily Impact" → table `daily_impact`

| Workbook column | Header | DB column | View me kahan |
|---|---|---|---|
| A (1) | Date | `impact_date` | Daily Impact tables (unique index) |
| B (2) | Diesel Rs/L | `diesel_rate` | Date-wise tables |
| C (3) | Current Rate | `current_rate` | Date-wise tables |
| D (4) | Market Diesel Change % | `market_change_pct` | Reports/Excel export |
| E (5) | Market Impact % | `market_impact_pct` | Reports/Excel export |
| F (6) | Calculated Market | `calculated_market` | Reports/Excel export |
| G (7) | Cumulative Diesel Change % | `cumulative_change_pct` | Reports/Excel export |
| H (8) | Retail Impact % | `retail_impact_pct` | Reports/Excel export |
| I (9) | Calculated Retail | `calculated_retail` | Reports/Excel export |
| J (10) | Recommended | `recommended` | Date-wise tables |
| K (11) | Impact | `impact` | Date-wise tables (red/green) |
| L (12) | Source | `source_url` | PSO link |
| M (13) | Status | `status` | "Official effective rate" / "Carry-forward..." |

### Sheet "Automation Settings" → code constants + `app_settings`

| Setting | Value | Software me kahan |
|---|---|---|
| B2 Market Diesel Base | 403.32 | `CalculationSettings.MarketDieselBase` (locked) |
| B3 Current Market Rate | 3,128 | `CalculationSettings.MarketRate` |
| B4 Current Retail Rate | 575 | `CalculationSettings.RetailRate` |
| B5 Current Combined | 3,703 | `CalculationSettings.CurrentTotal` |
| B6 Original Retail Base | 500 | `CalculationSettings.RetailBase` |
| B7 Pass-through | 0.5 | `CalculationSettings.PassThrough` (locked) |
| B8 Retail Diesel Base | 255.14 | `CalculationSettings.RetailDieselBase` |
| B9 PSO URL | psopk.com/... | PSO scraper + footers |
| B19 History window | 21 | Daily Impact 21-day window |
| (PSO sync) | — | `app_settings`: `latest_effective_diesel_date`, `latest_diesel_rate`, `pso_last_sync_at`, `pso_last_sync_result` |

**Note:** `AI Audit` sheet ke locks (Market 403.32 / Retail 500@255.14 "Locked") = code constants, change-control ke tabe.

---

## 2. Database → Software Views (kaunsa view kahan se)

| View (Menu) | Data source | Calculation |
|---|---|---|
| **Dashboard** | `freight_rates`/`hsd_rates`/`daily_impact` counts + latest rows; `app_settings` (PSO heartbeat); `import_runs` | `FreightCalculator.CalculateRecommendation` (Latest Freight/Current HSD/Recommended/Gap KPIs + Recommendation panel) |
| **Calculator** | `hsd_rates` (`EffectiveRateOn` — date→rate auto-fill); baselines | `CalculateExpectedFreight` (6-step, BASIS PENDING rule); Save → `freight_rates` (basis ke sath, upsert) + `hsd_rates` (append) |
| **Freight Rates** (Freight History) | `freight_rates` + chain old | Change Rs/% display |
| **Fuel / Diesel** (HSD History) | `hsd_rates` | Difference/Change % display; Add form → append |
| **Daily Impact → Tab 1 "Freight Revision Review Report"** | `freight_rates` (Local/Retail/Total) + `EffectiveRateOn(revision date)` | Formula Retail = RetailBase×(1+0.5×(HSD−255.14)/255.14); Recommended = Local+FormulaRetail; Gap = Recommended−Actual; text rules ±0.50 |
| **Daily Impact → Tab 2 "Date wise Impact — Audit"** | `freight_rates` + `hsd_basis_*` + legacy basis map (management-supplied 5 revisions) | `AuditEngine` (web tool status rules: Aligned ±0.50pp / Over / Under / Direction Mismatch / Basis Pending) + Recommendation Trail |
| **Reports** (4-part template) | `hsd_rates` → `DailyImpactReader` (per-day series) | `CalculateRecommendation` per day (Market/Retail/Combined/Impact) |
| **PSO auto-sync** (background) | psopk.com archive (HI-CETANE DIESEL EURO 5) | New rate → `hsd_rates` append (backdated/mismatch reject) → `daily_impact` aaj tak extend → `app_settings` heartbeat → `audit_log` |

---

## 3. Data Flow (ek nazar me)

```
Excel Workbook (approved, read-only)
        │  WorkbookImporter (ClosedXML, idempotent, anomalies flagged)
        ▼
   SQLite DB ──────────────► IFreightCalculator (single engine, locked baselines)
   freight_rates ──────┐          │
   hsd_rates ──────────┤          ▼
   daily_impact ───────┤   Dashboard · Calculator · Freight Rates ·
   app_settings ◄──────┤   Fuel/Diesel · Daily Impact (Review+Audit) · Reports
   audit_log ◄─────────┘
        ▲
PSO website (auto-sync: startup + 2h) — Calculator Save (append-only)
```

## 4. Update paths (rate/dates kaise badalte hain)

| Path | Kya karta hai | Protection |
|---|---|---|
| Workbook import | Poora data refresh (idempotent — unchanged rows skip) | Source file kabhi modify nahi hoti |
| PSO auto-sync | Naya rate → HSD append + daily extend | Backdated/mismatch **reject** + audit_log |
| Calculator Save | Naya freight revision + HSD row + basis | Same effective date par **upsert** (§19) |
| Fuel/Diesel "Add row" | Manual HSD entry | Validation |
| Manual fix (DB) | User-approved corrections | **Backup + audit_log entry** (jaise 01-Nov-2026: 21-Oct rate 389.08→389.80, 13-Aug End date fix) |

## 5. Verification snapshot (01-Nov-2026)

- freight_rates: 25 rows (01-Nov-2024 → 14-Sep-2026), latest total 3,703
- hsd_rates: 124 rows (01-Nov-2024 → 31-Oct-2026, latest 402.96 — PSO se aaya), invalid ranges = 0
- daily_impact: 44 rows (15-Sep → 01-Nov-2026)
- Chain check 20→22-Oct: 389.27 → **389.80** → 390.11 ✓ (fix ke baad break khatam)
- Backup: `bgl_backup_before_rate_fix_2026-11-01.sqlite3`
