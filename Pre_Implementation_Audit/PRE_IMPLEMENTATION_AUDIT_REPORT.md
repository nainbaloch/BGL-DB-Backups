# BGL Freight & Fuel — Pre-Implementation Audit Report

**Date:** 29-Oct-2026
**Objective:** Existing business source files se approved formulas verify karna, phir .NET 8 WPF implementation plan finalize karna.
**Method:** Read-only inspection. Master workbook openpyxl se `read_only` mode me khola gaya (formulas + cached values, dono). **Koi source file, schema, historical rate ya formula modify NAHI hua.** Sirf ye naya folder (`Pre_Implementation_Audit/`) banaya gaya jis me inspection scripts, sheet dumps aur ye report hain.

**Status legend:** VERIFIED (source evidence se confirmed) · CONFLICT (sources aapas me contradict karte hain) · BASIS PENDING (evidence adhoori hai, confirm nahi) · NOT FOUND (koi source evidence nahi mili)

---

## Deliverable 1 — Source Evidence Report

### 1.1 Source inventory aur authority

Authority chain (BUSINESS_RULES(1) (1).md §1 / 11_BUSINESS_RULES.md): (1) latest user-approved instruction → (2) approved Excel/source → (3) approved official HSD → (4) management freight → (5) verified Supabase → (6) current dashboard → (7) inference.

| # | Source | Location | Kya hai | Evidence value |
|---|--------|----------|---------|----------------|
| S1 | **Master workbook** | `SourceFiles/BGL_Freight_Fuel_Master_V2_UPDATED_24-Oct-2026.xlsx` | 7 sheets: Freight, HSD Fuel, Freight Recommendation, Daily Impact, Corporate Summary, AI Audit, Automation Settings | **Primary approved source** — asli formulas, history, baselines |
| S2 | Dashboard-era business rules | `Antigravity_Complete_Export/BGL_Freight_Fuel.exe/BUSINESS_RULES(1) (1).md` | Core HSD formula, tolerance, freight history, Supabase table rules (web dashboard context) | High — purane web dashboard ka rulebook |
| S3 | Canonical spec set (20 docs) | `.../NEW_UPLOADED_SOURCE_BUILD/01…20_*.md` + `EVIDENCE_AUDIT.md` | Platform-independent specs: menu, calculator, DB architecture, known issues, acceptance | High — requirement reference |
| S4 | Current desktop app | `.../BGL_Freight_Fuel.exe/bgl_app.py.py` (1,632 lines, PySide6, v1.2.0) | Live Python app: Excel-driven, SQLite logs, PSO scraper, Outlook email, reportlab PDF | High — current implementation |
| S5 | CALC/EMAIL/PDF sub-source rules | `.../NEW_UPLOADED_SOURCE_BUILD/EXTRACTED/{CALC,EMAIL,FINAL_PDF}/.../BUSINESS_RULES.md` | Module-level rules (formula match karte hain S2 se) | Corroborating |
| S6 | V2 Excel automation | `.../BGL_Freight_Automation_V2_06Oct2026_ALL_IN_ONE(1)/...` (BGL_Automation.bas, bgl_pso_auto_update.py, setup scripts) | Scheduled PSO check + Excel update pipeline | Corroborating |
| S7 | WPF handover doc | 29-Oct-2026 paste (tmp: `paste-attachments/2026-10-29/pasted-text-...txt`) | Target WPF requirements | Requirements input (verified items neeche) |

### 1.2 Master workbook (S1) — structure

| Sheet | Size | Contents |
|-------|------|----------|
| Freight | 27×20 | Market+Retail freight revision history 01-Nov-2024 → 14-Sep-2026 (current: Market 3,128 / Retail 575 / Total 3,703), Urdu announcement text (col N) |
| HSD Fuel | 119×15 | PSO HSD history 01-Nov-2024 → 24-Oct-2026 (last: 391.75 → **393.66**) |
| Freight Recommendation | 60×8 | Latest snapshot cards + per-revision Formula Retail / Recommended / Gap table |
| Daily Impact | 39×13 | Daily diesel → Market %, impact, calculated market/retail, recommended (15-Sep → 22-Oct-2026) |
| Corporate Summary | 42×23 | A4-landscape management report (print range `A1:T42`), Combined Detail + Market/Retail panels + 21-day date-wise grid |
| AI Audit | 20×5 | Self-audit checks — **Market/Retail formula bases explicitly PASS-lock kiye hue** |
| Automation Settings | 23×5 | Canonical baselines (B2:B12), PSO URL, report date, auto-check 09:00 PKT, auto-email flag |

### 1.3 Current desktop app (S4) — verified facts

- Stack: **PySide6 + openpyxl + sqlite3 + requests/BeautifulSoup (PSO scrape) + reportlab + pywin32 (Excel COM + Outlook COM)** (`bgl_app.py.py:1-35`).
- Business data ka store = **Excel workbook hi hai** (`REQUIRED_SHEETS = ["Freight","HSD Fuel","Freight Recommendation","Daily Impact","Corporate Summary"]`, line 50). SQLite sirf logs/settings ke liye (`%LOCALAPPDATA%\BGL_Freight_Fuel\bgl.sqlite3`, schema line 77-84).
- Baseline constants code me hardcoded hain aur workbook se **exact match** karte hain (lines 60-66): `D_BASE_MK=403.32`, `D_BASE_MK_RATE=3128.0`, `D_RETAIL_RATE=575.0`, `D_TOTAL=3703.0`, `D_RETAIL_BASE=500.0`, `D_PASS=0.5`, `D_RETAIL_DIESEL=255.14`. **VERIFIED**
- Calculation engine (`calculate()`, lines 186-195) workbook formulas ka exact mirror hai. **VERIFIED**
- Email: Outlook COM `Dispatch("Outlook.Application")` (line 844-846) + manual-send option. **VERIFIED**
- App v1.2 `REMOVED_SHEETS` me "Automation Settings" aur "AI Audit" hain (lines 51-52) lekin current workbook (24-Oct) me ye sheets maujood hain — ye version-drift note hai (§4, F-7).

### 1.4 Modules with NO source evidence (NOT FOUND)

`Trader Entry`, `Gate Pass`, `Bilty`, `Dispatch/Main Sheet`, `Finance/Disbursement`, `OCR` — in sab ka poore Antigravity export + SourceFiles me **koi reference nahi mila** (grep: trader/gate.?pass/bilty/ocr → 0 hits, conversations ke ilawa). Ye WPF handover §1.1 ke naye scope modules hain jin ke liye alag se requirements/source evidence chahiye hoga. In par implementation shuru karne se pehle business source dena zaroori hai.

---

## Deliverable 2 — Verified Market Formula

**Status: VERIFIED** — workbook formulas, AI Audit self-check, app code aur arithmetic, charon agree karte hain.

### 2.1 Formula (as implemented)

```
Diesel Change %        = (Diesel − MarketDieselBase) / MarketDieselBase
Market Impact %        = Diesel Change % × PassThrough            (PassThrough = 50%)
Calculated Market      = ROUND( CurrentMarket × (1 + Market Impact %), 0 )
```

Parameter values (sab `Automation Settings` sheet se):

| Parameter | Value | Cell | Note |
|-----------|-------|------|------|
| CurrentMarket | 3,128 | `Automation Settings!B3` | "Approved implemented Market Rate" |
| MarketDieselBase | **403.32** | `Automation Settings!B2` | "Baseline at latest approved Market Freight revision" |
| PassThrough | 0.5 | `Automation Settings!B7` | "Locked business rule" |

Human-readable form (workbook khud likhta hai): `Corporate Summary!A25`: *"Formula: New Market = Current Market × [1 + (Diesel % × 50%)]"*.

### 2.2 Base 403.32 ki provenance — VERIFIED

- Latest market freight revision: **14-Sep-2026** (`Freight!C27`, `Freight Recommendation!A46`).
- HSD us waqt: `HSD Fuel!B90` — Start 12-Sep-2026, End 14-Sep-2026, OLD 398.04 → NEW **403.32**. Baseline "HSD at the time of last freight revision" internally consistent. **VERIFIED**
- `AI Audit!A6`: *"Market Formula — PASS — 50% of Diesel % movement — Base Diesel 403.32; Current Market 3,128 — Locked"*.

### 2.3 Arithmetic verification (independent re-computation)

| Date | Diesel | Formula result | Recorded value | Match |
|------|--------|---------------|----------------|-------|
| 30-Sep-2026 | 402.24 | 3,128×(1+0.5×(−0.002678)) = 3,123.81 → **3,124** | `Daily Impact!F17` = 3,124 (handover §5.3 ki recorded value bhi yehi) | ✓ |
| 22-Oct-2026 | 390.11 | **3,077** | `Daily Impact!F39` = 3,077 | ✓ |
| 15-Sep-2026 | 409.42 | **3,152** | `Daily Impact!F2` = 3,152 | ✓ |

Formula references: `Daily Impact!D2` `=(B2-'Automation Settings'!$B$2)/'Automation Settings'!$B$2`, `E2` `=D2*'Automation Settings'!$B$7`, `F2` `=ROUND('Automation Settings'!$B$3*(1+E2),0)`. App: `bgl_app.py.py:187-189`.

### 2.4 Handover doc ke against ruling

Handover §5.2 ka formula **structure sahi hai**, lekin §5.3 me jo "apparent inconsistency" flag hui thi (402.24 > 255.14 hone chahiye to recommended 3,124 < 3,128 kyun?) — wo **baseline ki galat attribution** thi: handover ne 255.14 ko Market ka "Old Diesel" samajh liya tha. **255.14 sirf Retail ka cumulative base hai** (Deliverable 3). Counterfactual proof: agar Market ka base 255.14 hota to 30-Sep-2026 ka result **4,030** aata (3,124 nahi) — matlab base pakka 403.32 hai. **Ye conflict RESOLVED hai — koi data conflict nahi tha.**

---

## Deliverable 3 — Verified Retail Formula

**Status: VERIFIED** — handover doc me jo "complete approved recurrence formula confirm nahi hua" tha, wo ab confirmed hai: Retail **per-revision chained nahi, balki ORIGINAL base se CUMULATIVE calculate hota hai**.

### 3.1 Formula (as implemented)

```
Cumulative Diesel %    = (Diesel − OriginalRetailDieselBase) / OriginalRetailDieselBase
Retail Impact %        = Cumulative Diesel % × PassThrough               (50%)
Calculated Retail      = ROUND( OriginalRetailBase × (1 + Retail Impact %), 0 )
      = ROUND( 500 × (1 + 0.5 × (Diesel − 255.14)/255.14), 0 )
```

| Parameter | Value | Cell | Note |
|-----------|-------|------|------|
| OriginalRetailBase | 500 | `Automation Settings!B6` | "Approved retail base" |
| OriginalRetailDieselBase | 255.14 | `Automation Settings!B8` | "Retail cumulative Diesel base" |

Human-readable: `Corporate Summary!K25`: *"Formula: Retail = Original Retail × [1 + (Cumulative Diesel % × 50%)]"*, aur `K26` live example: *"500 × [1 + (52.90% × 50%)] = Rs 632/T"*.

### 3.2 Base 255.14 ki provenance — VERIFIED

- `HSD Fuel!B3`: Start 01-Nov-2024, End 15-Nov-2024, OLD 251.29 → NEW **255.14**; `B4` me 16–30 Nov 2024 tak 255.14 continue. Retail base Rs 500 bhi same era se hai (`Freight!I3:I14` — Nov-2024 se Mar-2026 tak retail 500). Original pairing consistent. **VERIFIED**
- `AI Audit!A7`: *"Retail Formula — PASS — Cumulative 50% — Original Retail 500; Original Diesel 255.14 — Locked"*.

### 3.3 Arithmetic verification

| Date | Diesel | Formula result | Recorded value | Match |
|------|--------|---------------|----------------|-------|
| 30-Sep-2026 | 402.24 | 500×(1+0.5×0.576546) = 644.14 → **644** | `Daily Impact!I17` = 644 (handover §5.3 bhi 644) | ✓ |
| 22-Oct-2026 | 390.11 | **632** | `Daily Impact!I39` = 632 | ✓ |
| Combined (30-Sep) | | 3,124 + 644 = **3,768** | `Daily Impact!J17` = 3,768 (handover §5.3 bhi 3,768) | ✓ |

Formula references: `Daily Impact!G2/H2/I2`; app: `bgl_app.py.py:190-192`.

### 3.4 Actual Retail vs Calculated Retail — critical business distinction (VERIFIED)

Workbook do alag retail series rakhti hai:
- **Actual/implemented Retail** = management announcements: 500 → 546 (04-Mar-2026, `Freight!K15`) → 560 (21-Jun-2026, `Freight!K20`) → 575 (25-Jul-2026, `Freight!K22`). Ye `Automation Settings!B4` me "Current Retail Rate" hai.
- **Calculated/Formula Retail** = upar wala cumulative formula (e.g. 644, 632). Ye sirf recommendation deta hai; actual ko kabhi overwrite nahi karta (`Automation Settings!C5`: "Implemented rate; must not auto-change with Diesel"; BUSINESS_RULES §7 same rule).

Handover §5.3 ki saari recorded values (3,128 / 575 / 3,703 / 402.24 / 3,124 / 644 / 3,768) **VERIFIED** — ye 30-Sep-2026 ka exact snapshot hai (`Daily Impact!` row 17).

### 3.5 Core HSD-based expected-freight formula (Calculator) — VERIFIED

BUSINESS_RULES(1) (1).md §3, 11_BUSINESS_RULES.md, CALC module rules, aur handover §5.1 — sab identical: `HSD Diff = Current−Old; HSD Change% = Diff/Old×100; Expected Freight Change% = HSD Change%×Impact%(50% default, 0% valid); Expected INC/DEC = Old Freight×Change%/100; Expected New = Old+INC/DEC; Actual−Expected difference`. Safeguards: Old HSD zero reject, full precision, tolerance ±0.50pp "Aligned", `BASIS PENDING` jab basis unknown.

---

## Deliverable 4 — Unresolved Conflicts Report

### 4.1 Handover ka flagged conflict — RESOLVED (koi conflict nahi tha)

**"Rs 402.24 vs Rs 255.14 baseline → Recommended Market 3,124 < Current 3,128 inconsistency"** — RESOLVED. Market baseline 403.32 hai (`Automation Settings!B2`, `HSD Fuel!B90`, `AI Audit!A6`); 402.24 < 403.32 isliye −0.27% diesel change → −0.13% freight → 3,124. Mathematically consistent. Detail §2.4. **Koi historical value correct karne ki zaroorat nahi thi — kuch ghalat tha hi nahi.**

### 4.2 Genuine CONFLICT C-1: June-2026 freight history record

| Source | Record |
|--------|--------|
| `BUSINESS_RULES(1) (1).md` §13 (line 315) | **12-Jun-2026 → Rs 3,421** |
| Master workbook `Freight!C20/M20` + `Freight Recommendation!A39/D39` | **21-Jun-2026 → Rs 3,435** (Market 2,875 + new Retail 560) |

3,421 = 2,875 + 546 (purana retail basis), 3,435 = 2,875 + 560 (naya retail). Date bhi alag (12 vs 21 Jun). Authority chain ke mutabiq approved Excel (S1) upar hai, isliye **workbook value (21-Jun-2026, 3,435) authoritative** — lekin management se confirm karna hoga ke dashboard history ne 12-Jun/3,421 kyun record kiya. **Correction nahi kiya gaya.**

### 4.3 Genuine CONFLICT C-2: Freight!M15 (04-Mar-2026) internal inconsistency

`Freight!M15` formula `=I15+H15` cached value **3,388** deta hai (2,888 + purana retail 500), lekin usi row ki official Urdu announcement (N15) aur `Freight Recommendation!D34` dono **3,434** kehte hain (2,888 + naya retail 546). M-column mixed basis use karta hai (M20/M22 static new-retail; M15/M4-M27 mostly formula old-retail — jahan retail change hua wahan formula ghalat total deta hai). Baqi sab totals announcements se match karte hain. **Flag kiya gaya; fix nahi kiya.** WPF me Total Freight hamesha `New Market + New Retail` basis par calculate ho.

### 4.4 Documented anomalies — VERIFIED (workbook me maujood hain)

| Anomaly | Documented in | Workbook evidence | Status |
|---------|---------------|-------------------|--------|
| Duplicate HSD entry ~23-Jul-2026 | BUSINESS_RULES §14 | `HSD Fuel!B54,B55,B56` — teen identical rows (367.21 → 375.04, 23-Jul-2026) | VERIFIED |
| Invalid End Date ~13-Aug-2026 | BUSINESS_RULES §14 | `HSD Fuel!B70` — Start 13-Aug-2026, End **01-Aug-2026** (End < Start) | VERIFIED |

### 4.5 Naye findings (pehli baar report — pehle kahin document nahi hue)

- **F-1 (data quality):** `HSD Fuel!B119` — Start 24-Oct-2026, End **22-Oct-2026** (End < Start, invalid). Aur `HSD Fuel!B38/B39` — 12-Apr→18-Apr ka 6-din coverage gap aur 25-Apr par overlap. Basis: sheet dump.
- **F-2 (hardcoded values):** `HSD Fuel!H34:H42` me Percent column hardcoded numbers hain (0.027, 0.019…), formulas nahi; `H38` Unicode minus "−25.9%" text hai, number nahi.
- **F-3 (staleness):** `Daily Impact` aakhri row 22-Oct-2026 tak hai jabke `HSD Fuel`/`Automation Settings` 24-Oct (393.66) tak updated hain. Isliye `Corporate Summary` ke "Calculated" cards (K12-K14: 3,077/632/3,709) 22-Oct ke hain jabke "Current Diesel" card (K8) 24-Oct ka hai — same report me do dates. WPF me har render par latest HSD se fresh calculate hona chahiye.
- **F-4 (dual source of truth):** App v1.2 me baselines code me hardcoded hain (D_BASE_MK…) jabki workbook ke Automation Settings me bhi hain, aur app un sheets ko REMOVED_SHEETS me list karta hai (`bgl_app.py.py:51-52`) jabke 24-Oct workbook me ye sheets abhi bhi hain. WPF me **single source of truth** (database) decide karna hoga.
- **F-5 (config drift):** App default `history_window=21` (`bgl_app.py.py:88`) vs workbook `Automation Settings!B19` = 24.
- **F-6 (BASIS PENDING — preserved):** 09-Sep-2026 freight revision (Rs 3,623) ka exact HSD basis unknown — BUSINESS_RULES §13 kehta hai "Basis Pending" rakho; workbook me bhi confirm nahi. **BASIS PENDING hi rahega.**
- **F-7 (NOT FOUND):** Trader/GatePass/Bilty/Finance/OCR modules ka koi source evidence nahi (§1.4).
- **F-8 (known issues carry-forward):** `19_KNOWN_ISSUES.md` ke C-01, H-01…H-05, M-03 current app ke genuine issues hain — WPF scope in ko resolve karega (fresh implementation), lekin M-03 (Supabase unverified) abhi bhi khula hai (§6.2).

### 4.6 Conflict resolution ke liye management decisions chahiye

1. C-1: June-2026 history record — 21-Jun/3,435 (workbook) confirm ya 12-Jun/3,421 ka source bataen.
2. C-2: Freight!M15 total — 3,434 correct maana jaye (announcement basis)?
3. F-1: 24-Oct HSD row ka End date kis date hona chahiye?
4. F-6: 09-Sep-2026 revision ka HSD basis (ya BASIS PENDING hi rehne do)?

---

## Deliverable 5 — WPF Implementation Plan

**Pre-condition (handover ke strict rule ke mutabiq):** core business rules ab source evidence se verified hain (Deliverables 2-3), isliye foundation-phase implementation justified hai. Modules jo NOT FOUND hain (§1.4) un ke liye **implementation tabhi jab business source/decision mile**.

### Phase 0 — Decisions (1 hafta, user input ke saath)
- D1: **Data authority** — naye WPF app me SQLite business database hi single source of truth banega (workbook import-only snapshot ban jayegi). Ye F-4 resolve karta hai.
- D2: C-1/C-2/F-1/F-6 ke management decisions (§4.6).
- D3: Supabase — pehle live project ka read-only inspection (schema/RLS), sirf us ke baad sync feature scope-in.
- D4: NOT FOUND modules ka requirements workshop ya phase-2 me defer.

### Phase 1 — Core domain + calculation engine (2 haftay)
- `FreightCalculator` port: Market (§2.1), Retail cumulative (§3.1), Calculator expected-freight (§3.5), tolerance ±0.50pp, BASIS PENDING states, full-precision + display-rounding separation.
- **Golden-value unit tests** workbook se: (402.24 → 3,124/644/3,768), (390.11 → 3,077/632/3,709), (409.42 → 3,152/651/3,803), plus freight-history regression (Freight sheet ki 25 revisions) aur HSD lookup rules (BUSINESS_RULES §6).
- Change-controlled config: PassThrough 50% "locked", tolerance locked — sirf approved change se khulenge.

### Phase 2 — Data layer (2 haftay)
- SQLite business schema (log tables current app se confirm hain; business tables nayi banengi): `freight_revisions`, `hsd_rates`, `calculation_audit`, `settings`, `audit_log` + provenance fields (BUSINESS_RULES §12 categories) + soft-delete/version/sync_status columns (handover §3.2).
- Workbook importer (read-only source, idempotent, Effective Date business key, dedupe — 23-Jul triple ko distinct rows me import kar ke duplicate flag ke saath).
- Data-quality gates: End<Start validation, overlap/gap detection (F-1/F-2 class issues import par surface hon, silently fix na hon).

### Phase 3 — UI modules (3-4 haftay)
- Navigation per handover §4.1: Dashboard, Main Sheet/Dispatch*, Trader Entry*, Finance*, Freight Calculation, HSD Rates, OCR*, Reports, Email, Users/Settings/Backup (* = Phase-2 scope, NOT FOUND dependency).
- Pehle verified modules: Dashboard (Corporate Summary parity), Freight History, HSD History + PSO status, Calculator, Daily Impact, Reports.
- UI rules: negative red / positive green, BASIS PENDING badges, explicit "Calculated vs Implemented" labeling (F-4/H-03 class confusion avoid).

### Phase 4 — Reporting parity (2 haftay)
- PDF: A4 Landscape, Corporate Summary layout parity (print range A1:T42 equivalent), real data.
- Excel export: handover §4.3 ke 5 sheets, typed dates/numbers, no fabrication.
- Email: Outlook HTML body + PDF attachment; generation aur send alag operations; email history DB me.
- PSO background service: daily 09:00 PKT check, rate-change detection, auto-email flag, carry-forward status (workbook `Daily Impact` L/M column semantics).

### Phase 5 — Sync (sirf D3 ke baad)
- Supabase freight_rates/hsd_rates upsert on effective_date, RLS ON, authenticated API only, service-role key client me kabhi nahi, offline outbox + retry + conflict surfacing.

### Phase 6 — Installer + hardening
- WiX/MSIX installer, Program Files + writable `Reports/`+`Logs/` (ya user-chosen), publisher metadata, upgrade/uninstall with data preservation, `error_log.txt` on crashes, install/upgrade/rollback tests.
- Final acceptance: handover §7 table ke saare tests + spec `20_ACCEPTANCE_CRITERIA.md`.

---

## Deliverable 6 — Dependency & Database Readiness Report

### 6.1 Local database (current app) — VERIFIED

`bgl_app.py.py` DB (SQLite, `%LOCALAPPDATA%\BGL_Freight_Fuel\bgl.sqlite3`) me sirf ye 5 tables hain (schema lines 77-84, `10_DATABASE_ARCHITECTURE.md` se match): `settings`, `audit_log`, `run_history`, `report_history`, `email_history`. **Business freight/HSD data DB me nahi hai — wo Excel workbook me hai.** WPF ke liye business tables nayi design hongi (§Phase 2); purani 5 tables ka design achha starting point hai.

### 6.2 Supabase — BASIS PENDING (live inspection pending)

- Export ke **sirf documentation** me references hain (`freight_rates`, `hsd_rates` tables; `effective_date` conflict key; upsert semantics; RLS) — BUSINESS_RULES(1) §9/§19, 10_DATABASE_ARCHITECTURE.md, 14_SYSTEM_ARCHITECTURE.md.
- **Kisi bhi shipped code** (Python/JS/HTML) me Supabase client/URL/keys **nahi mile** — desktop app me 0 hits. Live project ka URL, schema, RLS policies — **NOT FOUND in workspace**.
- `19_KNOWN_ISSUES.md` M-03: *"Supabase schema/security unverified — do not claim connected."*
- **Readiness requirement:** implementation se pehle read-only inspection (schema dump + RLS policies). Security rules pre-committed: service-role key client me nahi, RLS disable nahi hoga, authenticated API only (handover §2.2). Jab tak inspection na ho, sync feature "BASIS PENDING" hai.

### 6.3 NuGet dependency proposal (Python → .NET 8 mapping)

Workspace me koi existing .NET project/csproj **NOT FOUND**, isliye exact versions verify nahi ho sakte — packages "proposed" hain; implementation par latest stable pin kar ke lock karna hoga (handover §2.2 ke saath consistent).

| # | Package | Replaces (current Python) | Purpose | Note |
|---|---------|---------------------------|---------|------|
| 1 | `CommunityToolkit.Mvvm` | PySide6 signals/slots | MVVM scaffolding | Handover approved |
| 2 | `Microsoft.Data.Sqlite` (+ `Dapper`) | sqlite3 | Local DB | Handover approved |
| 3 | `ClosedXML` | openpyxl | .xlsx import/export | Handover approved; workbook read-only import + export parity |
| 4 | `QuestPDF` | reportlab | PDF (A4 landscape) | ⚠️ **License check**: QuestPDF Community free sirf <$1M annual revenue; Bridgeline revenue confirm karo, warna Professional ya alternative (e.g. PdfSharpCore) |
| 5 | `Microsoft.Extensions.Hosting` / `Logging` / `Configuration.Json` / `Http` | — | DI, background PSO service, logging, config | Handover approved |
| 6 | `Npgsql` **ya** Supabase REST client | (none in code) | Central DB — **sirf D3/§6.2 ke baad** | Direct-connection architecture approve karna hoga |
| 7 | `AngleSharp` (optional) | requests + BeautifulSoup | PSO archive scraping agar retain ho | Sirf agar HtmlAgilityPack se better fit na ho |
| 8 | `xunit` + `FluentAssertions` | — | Golden-value tests (§Phase 1) | Handover approved |
| 9 | Outlook: COM Interop (`Microsoft.Office.Interop.Outlook`) ya MAPI ya Graph API | pywin32 Outlook COM | Email | Current behavior = Outlook COM manual/auto send; WPF me Graph API zyada robust hai lekin tenant setup chahiye — **D0 decision** |

WiX Toolset (v4/v5) ya MSIX installer — handover §2.1 ke mutabiq required.

### 6.4 Data preservation commitments

- Master workbook read-only rahegi; migration import ke baad bhi preserve (approved source of history).
- Saare historical records (25 freight revisions, 117 HSD rows, Urdu announcements, source URLs/statuses) migration me aayenge — anomalies flags ke saath, silent correction ke baghair.
- `Automation Settings` ke locked values (403.32/3128/575/3703/500/0.5/255.14) migration me seeded honge aur app me change-controlled rahenge.

---

## Appendix A — Verification summary table

| # | Claim | Status | Source reference |
|---|-------|--------|------------------|
| 1 | Core HSD expected-freight formula (50% impact) | VERIFIED | BUSINESS_RULES(1) §3; 11_BUSINESS_RULES.md; CALC rules; handover §5.1 |
| 2 | Market formula + base 403.32 | VERIFIED | Automation Settings!B2/B3/B7; Daily Impact!D2:F2; Corporate Summary!A25-A26; AI Audit!A6; HSD Fuel!B90; bgl_app.py:187-189 |
| 3 | Retail cumulative formula (500 @ 255.14) | VERIFIED | Automation Settings!B6/B8; Daily Impact!G2:I2; Corporate Summary!K25-K26; AI Audit!A7; HSD Fuel!B3-B4; bgl_app.py:190-192 |
| 4 | Handover §5.3 ki saari recorded values | VERIFIED | Daily Impact row 17 (30-Sep-2026 snapshot) |
| 5 | Handover ka "3,124 vs 3,128 inconsistency" | RESOLVED — no conflict | §2.4 (counterfactual: 255.14 base → 4,030) |
| 6 | Retail "missing recurrence formula" | RESOLVED — cumulative hai, chained nahi | §3.1 |
| 7 | June-2026 history record | CONFLICT (C-1) | BUSINESS_RULES(1) L315 vs Freight!C20/M20 |
| 8 | 04-Mar-2026 total (M15=3,388 vs 3,434) | CONFLICT (C-2) | Freight!M15 vs N15, Freight Recommendation!D34 |
| 9 | 23-Jul-2026 duplicate HSD rows | VERIFIED (anomaly) | HSD Fuel!B54:B56 |
| 10 | 13-Aug-2026 invalid End Date | VERIFIED (anomaly) | HSD Fuel!B70 |
| 11 | 24-Oct-2026 End Date invalid | CONFLICT/anomaly (naya, F-1) | HSD Fuel!B119 |
| 12 | 09-Sep-2026 freight 3,623 ka HSD basis | BASIS PENDING | BUSINESS_RULES §13; workbook me confirm nahi |
| 13 | Local SQLite = sirf logs/settings | VERIFIED | bgl_app.py:77-84; 10_DATABASE_ARCHITECTURE.md |
| 14 | Supabase live schema/RLS | NOT FOUND / BASIS PENDING | Sirf docs; 19_KNOWN_ISSUES M-03 |
| 15 | Trader/GatePass/Bilty/Finance/OCR sources | NOT FOUND | grep across export |
| 16 | Python app = Excel-driven, no Supabase, Outlook COM | VERIFIED | bgl_app.py:1-60, 844-846 |
| 17 | Existing .NET project/NuGet versions | NOT FOUND | Workspace me koi csproj nahi |

## Appendix B — Audit artifacts (is folder me)

- `inspect_workbook.py`, `dump_workbook.py`, `verify_math.py` — read-only inspection scripts (workbook kabhi write mode me nahi khuli)
- `dump_*.txt` — tamam 7 sheets ka formula+value dump (evidence trail)

## Appendix C — "Freight & Fuel Recheckig.xlsx" (Desktop, 29-Oct-2026) ka comparison

External file `C:\Users\BGL Test T1\Desktop\Freight & Fuel Recheckig.xlsx` ko master ke against read-only diff kiya gaya (`diff_recheck.py`, `recheck_dump_*.txt`). Ye file sirf 2 data sheets rakhti hai (Freight, HSD Fuel + khali Sheet1) — koi calculation sheet (Daily Impact waghera) nahi.

**HSD Fuel: 0 differences** — recheck master ka exact prefix hai (2024-11-01 → 17-Sep-2026 tak identical, anomalies samet); master me 26 extra nayi rows hain (18-Sep → 24-Oct).

**Freight: 7 cell differences**, jin me se substantive sirf ek group hai:

| # | Cell | Master | Recheck | Ruling |
|---|------|--------|---------|--------|
| R-1 | Freight!E17 (06-Apr OLD Market) | **3,150** | 3,148 | **Master sahi** — 3 confirmations: dono workbooks ka H16 (08-Mar New) = 3,150; dono ki N16 total 3,696 = 3,150+546 (agar 3,148 hota to 3,694); master `Freight Recommendation!B35` = 3,150. Recheck ki edit khud us ke H16 se contradict karti hai (chain 3,150 → 3,148 break ho jati hai) |
| R-2 | Freight!F17/G17 (INC/%) | 798 / 25.33% | 800 / 25.41% | R-1 ka auto-consequence |
| R-3 | Freight!N16 (08-Mar announcement text) | "3,150" | "3148" | R-1 jaisa hi — master text apne data se consistent |
| R-4 | Freight!N15 (04-Mar announcement text) | "3,434" | "3,435" | **Master sahi** — 2,888+546 = 3,434; recheck text typo (C-2 se related) |
| R-5 | Freight!N19 (31-May announcement text) | "31 مئی 2026" | "1 جون 2026" (+ asterisks) | Dono me C19 = 31-May-2026; official wording confirm karna hoga — minor |
| R-6 | Freight!D27 | "today" | (khali) | Cosmetic |

**Natlje:** Recheck file ek purana snapshot (≈17-Sep-2026) hai jis me 08-Mar-2026 market rate ko 3,148 karnay ki manual edits hain — ye edits apni hi file ke H16, N16-total aur master ki `Freight Recommendation!B35` ke against hain. **Approved value 3,150 hi rehti hai** jab tak original announcement (image/source) 3,148 prove na kare. Koi file modify nahi hui.
