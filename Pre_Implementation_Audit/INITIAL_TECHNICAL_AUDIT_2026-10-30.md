# BGL Freight & Fuel Management — Initial Technical Audit

**Date:** 30-Oct-2026 · **Type:** Read-only audit (koi source file, workbook, schema ya business rule modify NAHI hui)
**Scope:** Dono implementation tracks — Python desktop app (`BGL_App_Source`) + C#/.NET 8 WPF (`BGL_Freight_Fuel_WPF`)
**Classification legend:** IMPLEMENTED (code complete) · STATICALLY VALIDATED (inspection/compile se verify, runtime proof nahi) · RUNTIME TESTED (is audit/session me execute ho kar assertions pass) · DATABASE VERIFIED (persisted data evidence — abhi kahin N/A) · NOT VERIFIED

---

## 1. Actual Project Structure & Entry Points

### 1.1 Governance documents (located & read)

| Document | Locations (all read/verified) |
|----------|-------------------------------|
| SKILL.md | EMAIL package (display-only rules, "smallest approved change"), CALC package, FINAL_PDF package |
| PROJECT_MANIFEST.md | CALC (base v1.3.2, print patch scope), EMAIL, FINAL_PDF packages |
| BUSINESS_RULES.md | Root rulebook (Antigravity export), 11_BUSINESS_RULES.md (canonical), CALC, EMAIL, FINAL_PDF versions — sab consistent core formula par |
| README.md | `BGL_App_Source/README.md` (v1.3.3 features+tests), `BGL_Freight_Fuel_WPF/README.md` (6-step roadmap, verified formulas) |

### 1.2 Python track — `BGL_App_Source/` (v1.3.3)

```
BGL_App_Source/
├── bgl_app.py            2,510 lines — SINGLE entry point: main() → Database().bootstrap()
│                         → seed_workbook(db) → MainWindow(db).show() → app.exec()
│                         (guarded: if __name__ == "__main__" + traceback → exit 1)
├── bgl_support.py        install_support(): read_settings(sidecar), current_daily,
│                         seed_workbook, write_pso_update_safe (Excel COM), migrate_workbook
├── email_renderer.py     APPROVED display-only email renderer (email_pdf_zip package)
├── resources/            BGL_Original_Logo.png (approved), bgl.ico
├── RUN_BGL_APP.cmd       source-run script (py bgl_app.py)
├── BGL_Freight_Fuel.spec PyInstaller build spec
└── dist/BGL_Freight_Fuel.exe   79.7 MB onefile (30-Oct build, logo bundled)
```

- UI screens: `DashboardScreen:1131, FreightScreen:1305, FuelScreen:1428, CalculatorScreen:1562, DailyImpactScreen:1900, ReportsScreen:1932, EmailScreen:2050, AutomationScreen:2113, SettingsScreen:2189, BackupScreen:2258` — **10/10 menus present**.
- Data model: **business data Excel workbook me hai** (`REQUIRED_SHEETS`: Freight, HSD Fuel, Freight Recommendation, Daily Impact, Corporate Summary); SQLite (`%LOCALAPPDATA%\BGL_Freight_Fuel\bgl.sqlite3`) sirf settings/logs (5 tables).

### 1.3 WPF track — `BGL_Freight_Fuel_WPF/` (v0.1.0, Step 1)

```
src/BGLFreightFuel/
├── App.xaml(.cs)         ENTRY POINT: OnStartup → Generic Host → DI → MainWindow.Show()
│                         (no StartupUri); 3 global exception handlers → IErrorLogService
├── appsettings.json      config (publisher, folder names, DefaultPassThrough=0.5)
├── Models/AppSettings.cs
├── ViewModels/           MainWindowViewModel (10-menu ObservableCollection), ViewModelBase, MenuItemViewModel
├── Views/MainWindow.xaml — nav shell (sidebar + header + status bar + Step-1 checklist)
├── Services/ErrorLog/    IErrorLogService + ErrorLogService (error_log.txt, Logs→AppData fallback)
├── Themes/               Colors.xaml (BGL brand), Controls.xaml (nav styles)
└── Reports/              Step-5 placeholder (Save As / visible folder rules documented)
tests/BGLFreightFuel.Tests/  xunit + FluentAssertions — 4 smoke tests
```

### 1.4 Approved master workbook — `SourceFiles/BGL_Freight_Fuel_Master_V2_UPDATED_24-Oct-2026.xlsx`

7 sheets verified read-only: Freight (27×20), HSD Fuel (119×15), Freight Recommendation, Daily Impact, Corporate Summary, AI Audit, Automation Settings. Key baselines (RUNTIME TESTED is audit me dobara): Market 3,128 @ base 403.32; Retail 500 @ 255.14; pass-through 0.5; last diesel 393.66 (24-Oct).

---

## 2. Python vs WPF Comparison

| Dimension | Python (BGL_App_Source v1.3.3) | WPF (v0.1.0) |
|-----------|-------------------------------|--------------|
| Business logic | **IMPLEMENTED + RUNTIME TESTED** — `calculate()` 393.66→3091/636/3727 verified | NOT VERIFIED — Step 3 pending |
| Data store | Excel workbook (approved) + SQLite logs | SQLite planned Step 2 |
| 10 menus | 10/10 screens IMPLEMENTED | 10/10 nav entries, 0 functional pages |
| Email | Approved renderer RUNTIME TESTED | — |
| Error logging | Python traceback + audit_log DB | error_log.txt service STATICALLY VALIDATED |
| Persistence | openpyxl writes + auto-backup RUNTIME TESTED | None yet |
| Tests | py_compile + runtime checks + email pkg pytest 4/4 | dotnet build 0w/0e, 4/4 xunit |
| Installer | PyInstaller onefile (not WiX/MSIX) | None (Step 6) |
| Status | **Working daily-use app** | **Foundation only — production nahi** |

**Ruling:** Python track = approved current workflow; WPF = parallel rebuild per handover. Silent migration dono taraf se mana hai.

---

## 3. Feature-by-Feature Status — 10 Approved Menus

| # | Menu | Python v1.3.3 | WPF v0.1.0 |
|---|------|---------------|------------|
| 1 | Dashboard | IMPLEMENTED, STATICALLY VALIDATED (KPI cards read workbook) | NOT VERIFIED (placeholder) |
| 2 | Calculator | Engine IMPLEMENTED + RUNTIME TESTED; screen + print patch STATICALLY VALIDATED | NOT VERIFIED |
| 3 | Freight Rates | IMPLEMENTED (toolbar Edit/Delete + dialog + auto-backup); per-row buttons NAHI (sirf Fuel me hain) | NOT VERIFIED |
| 4 | Fuel/Diesel | IMPLEMENTED + RUNTIME TESTED (per-row Edit/Delete is session me workbook-copy par verify) | NOT VERIFIED |
| 5 | Daily Impact | IMPLEMENTED, STATICALLY VALIDATED (read_daily_impact) | NOT VERIFIED |
| 6 | Reports | PARTIAL: Corporate Summary print (Excel COM, STATICALLY VALIDATED) + **Monthly Dispatch BROKEN** — `bgl_monthly_dispatch` module workspace me nahi (Finding H-1) | NOT VERIFIED |
| 7 | Email | IMPLEMENTED + RUNTIME TESTED (approved renderer, byte-identical blank parity); Outlook send NOT VERIFIED (Outlook COM runtime test nahi hua) | NOT VERIFIED |
| 8 | Automation | IMPLEMENTED, STATICALLY VALIDATED (write_pso_update_safe append-only + backup; live PSO fetch test nahi hua) | NOT VERIFIED |
| 9 | Settings | IMPLEMENTED, STATICALLY VALIDATED (settings sidecar, baselines preserved) | NOT VERIFIED |
| 10 | Backup | IMPLEMENTED + create_backup() RUNTIME TESTED (har edit/delete par chala); BackupScreen STATICALLY VALIDATED | NOT VERIFIED |

**DATABASE VERIFIED:** kisi bhi menu ke liye nahi — WPF me DB hai hi nahi, Python me business data Excel me hai (SQLite sirf logs). Supabase: NOT VERIFIED (docs-only reference).

---

## 4. Verified Environment & Build/Test Status (fresh evidence, is audit me)

| Check | Result |
|-------|--------|
| .NET SDK | 8.0.426 ✓ (WindowsDesktop runtimes 8/9/10) |
| NuGet | Global: **No sources found** — `BGL_Freight_Fuel_WPF/nuget.config` (nuget.org) hi restore karta hai ✓ |
| dotnet build (fresh) | **Build succeeded — 0 Warnings, 0 Errors** |
| dotnet test (fresh) | **4/4 passed** (10-menu mapping, title, status text) |
| Python deps | PySide6 6.12.0, openpyxl 3.1.5, pywin32 312, reportlab 5.0.1, bs4 4.15.0, requests 2.34.2, PyInstaller 6.22.3, pypdf 6.21.1 ✓ |
| py_compile (3 files) | PASS |
| Business logic runtime | `calculate(393.66)` → 3091/636/3727 PASS (approved formulas se exact match) |
| Email renderer runtime | Approved layout + logo PASS; blank parity (earlier: byte-identical to approved HTML) PASS |
| Email package pytest | **4/4 passed** |
| Exe | `dist/BGL_Freight_Fuel.exe` 79.7MB (30-Oct build) STATICALLY VALIDATED (GUI launch test nahi kiya) |

---

## 5. Missing Modules & Dependencies

| Item | Status | Impact |
|------|--------|--------|
| `bgl_monthly_dispatch` (Python) | **NOT FOUND** workspace me (sirf original exe ke andar compiled tha) | Reports → Monthly Dispatch runtime ImportError (graceful dialog) — H-1 |
| WPF: Microsoft.Data.Sqlite/Dapper | Not yet referenced | Step 2 prerequisite |
| WPF: ClosedXML / QuestPDF | Not yet referenced | Step 5 (QuestPDF license check zaroori) |
| WiX/MSIX installer | Neither track | Handover requirement (Step 6) |
| Supabase live schema/RLS | Unverified, client code absent | Sync BASIS PENDING |
| bgl_monthly_dispatch replacement | Migration source: `BGL_v1_3_repaired` / `long code` me dhoondhna hoga | Reports parity |

---

## 6. Business-Data & Excel-Mapping Risks

1. **Workbook anomalies abhi bhi zindah hain:** 23-Jul-2026 triple duplicate HSD rows; 13-Aug aur 24-Oct-2026 invalid End dates (End<Start) — user ke paas ab Edit/Delete tools hain lekin corrections abhi record nahi huin.
2. **C-1:** June-2026 freight record conflict (12-Jun/3,421 rules-doc vs 21-Jun/3,435 workbook) — management decision pending.
3. **C-2:** `Freight!M15` total 3,388 (formula) vs 3,434 (announcement) — mixed old/new retail basis.
4. **Hardcoded percents:** `HSD Fuel!H34:H42` formulas nahi; H38 text "−25.9%".
5. **Staleness:** Daily Impact 22-Oct tak vs HSD 24-Oct — same report me mixed dates.
6. **Dual constants:** app defaults vs Automation Settings (single source of truth WPF Step 2 me banega).
7. **BASIS PENDING:** 09-Sep-2026 freight ka HSD basis unconfirmed — preserve.
8. **Recheck file (Desktop):** 08-Mar 3,148 edit khud-contradictory; approved 3,150.

---

## 7. Existing Functionality jo Preserve Karni Hai

- **Workbook = approved historical record** — read-only treatment, koi silent correction nahi.
- **Locked baselines:** 3128 / 403.32 / 575 / 3703 / 500 / 255.14 / 0.5 — sirf approved change se.
- **Formulas (verified):** Market `ROUND(3128×(1+0.5×(D−403.32)/403.32),0)`; Retail cumulative `ROUND(500×(1+0.5×(D−255.14)/255.14),0)`; Expected-freight 6-step rule; Actual/Expected separation; tolerance ±0.50pp; full precision internally.
- **Write safety:** create_backup() before every write; audit_log entries; append-only PSO updates (backdated reject).
- **Approved email renderer** — display-only, no calculation inside, logo data-URI, attachment boundary upstream.
- **Urdu announcements, source URLs/statuses, anomaly flags** migration me preserve honge.
- **Python app** working daily-use track hai — WPF complete hone tak replace nahi hogi.

---

## 8. Findings (Critical / High / Medium / Low)

**CRITICAL**
- C-01: WPF me koi business data persistence nahi — SQLite (Step 2) ke baghair koi bhi menu functional nahi ho sakta. (Roadmap-compliant gap, blocker for next step.)

**HIGH**
- H-1: `bgl_monthly_dispatch` missing → Monthly Dispatch broken in BGL_App_Source builds.
- H-2: Workbook data anomalies (duplicates/invalid dates) abhi tak user se correct nahi huin.
- H-3: Business conflicts C-1/C-2 unadjudicated.

**MEDIUM**
- M-1: Supabase entirely unverified (schema/RLS/credentials) — sync claims mana hai.
- M-2: Outlook sending runtime-untested; data-URI logo Outlook versions me block ho sakta hai (CID conversion pending — package README ka note).
- M-3: Excel COM print Excel installation + file-lock par dependent.
- M-4: PyInstaller onefile 79.7MB — AV false-positive/startup-delay risk (original onedir 11.7MB tha).

**LOW**
- L-1: FreightScreen me per-row buttons nahi (toolbar only) — consistency gap, optional.
- L-2: WPF MainWindow checklist hardcoded (Step-1 informational panel).
- L-3: `email_pdf_zip` ki inspection copy `Pre_Implementation_Audit/zip_inspection/` me duplicate storage.

---

## 9. Recommended Implementation Sequence

1. **WPF Step 2a — SQLite foundation** (smallest safe next step — neeche detail).
2. Step 2b — workbook importer (read-only source → DB, idempotent, anomaly flags).
3. Step 3 — calculator port + golden-value tests (3091/636/3727, 3124/644/3768 regression set).
4. Step 4 — async UI patterns + progress indicators.
5. Step 5 — Reports/PDF/Excel/Email (approved renderer parity + attachment integration).
6. Step 6 — installer (WiX/MSIX), hardening, acceptance tests.
7. Parallel (user): H-2/H-3 data corrections + management decisions.
8. Last: Supabase sync (sirf live inspection ke baad).

---

## 10. Exact Files Affected by Next Implementation Step (WPF Step 2a)

**New:**
- `src/BGLFreightFuel/Services/Database/IDatabaseService.cs` + `DatabaseService.cs` (connection + bootstrap)
- `src/BGLFreightFuel/Services/Database/Migrations/IMigration.cs`, `M001_InitialSchema.cs` (migration runner + version table)
- `src/BGLFreightFuel/Models/FreightRate.cs`, `HsdRate.cs`, `DailyImpactRecord.cs`
- `tests/BGLFreightFuel.Tests/DatabaseServiceTests.cs` (in-memory/temp SQLite tests)

**Modified:**
- `src/BGLFreightFuel/BGLFreightFuel.csproj` (+ Microsoft.Data.Sqlite)
- `src/BGLFreightFuel/App.xaml.cs` (DI registration)

**Untouched (protection):** `BGL_App_Source/**`, `SourceFiles/**` (workbook), dono tracks ke approved formulas, bgl_support.py, email_renderer.py.

---

## Smallest Safe Next Step — Recommendation

**WPF Step 2a: "SQLite foundation without any data import."** Sirf migration mechanism + initial schema (freight_rates, hsd_rates, daily_impact, app_settings, audit_log + sync-ready columns) + unit tests (temp DB par create/migrate/rollback-safe). Na UI change, na workbook touch, na formula port — pure infrastructure. Ye DATABASE VERIFIED classification ka pehla genuine mauqa dega aur Step 2b (importer) ke liye base banega.

**Audit verdict:** Architecture target confirmed — Python track daily-use rahegi; WPF usi ke paralel banegi (verified formulas ke sath). Implementation Step 2a se shuru karne ke liye ready.
