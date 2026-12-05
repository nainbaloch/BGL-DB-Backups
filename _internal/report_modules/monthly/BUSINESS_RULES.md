# BUSINESS_RULES.md

# Bridgeline Global Logistics — Freight Rate Control Business Rules

## 1. Authority

This file defines the business logic that an AI model or developer must preserve.
Priority for business data:

1. Latest explicit user-approved value/instruction
2. Approved management freight record
3. Approved HSD source record
4. Existing verified database record
5. Existing dashboard implementation
6. AI inference

AI inference must never replace missing business evidence.

---

## 2. Terminology

- HSD: High Speed Diesel rate in PKR/LTR.
- Old HSD: HSD rate before the relevant revision.
- Current HSD: HSD rate after the relevant revision.
- Old Freight: Freight rate before the freight revision.
- Actual Freight: Management/market freight rate actually announced or applied.
- Impact %: Portion of HSD percentage movement transferred to freight.
- Expected Freight: Formula-derived freight, not automatically the approved/actual freight.
- HSD Basis: Exact old/new HSD dates and rates used to audit a freight revision.
- Basis Pending: Freight is known, but the exact HSD revision basis has not been confirmed.

---

## 3. Approved Core Formula

### Step 1 — HSD Difference

```
HSD Difference = Current HSD - Old HSD

```

### Step 2 — HSD Change %

```
HSD Change % = (HSD Difference / Old HSD) × 100

```

### Step 3 — Freight Impact %

Default pass-through:

```
Impact % = 50%

```

Formula:

```
Expected Freight Change % = HSD Change % × 50%

```

The dashboard allows the impact percentage to be configurable. Unless explicitly changed/approved, 50% is the business default.

### Step 4 — Expected Freight Increase/Decrease

```
Expected Freight INC/DEC =
Old Freight × Expected Freight Change % / 100

```

### Step 5 — Expected New Freight

```
Expected New Freight =
Old Freight + Expected Freight INC/DEC

```

### Step 6 — Actual vs Expected Difference

```
Actual vs Expected Difference =
Actual Freight - Expected New Freight

```

Positive value:

- Actual Freight is above formula-derived Expected Freight.

Negative value:

- Actual Freight is below formula-derived Expected Freight.

---

## 4. Precision and Rounding

- Perform internal calculations using full available numeric precision.
- Do not round an intermediate value merely because the UI displays a rounded value.
- Display percentages may be shown to two decimals unless the approved report format requires otherwise.
- Currency/result cards may show two decimals.
- Screenshot-style management output may show rounded whole-rupee values where required.
- A displayed rounded value must not silently become the calculation source for downstream logic.

Example:
If exact HSD change produces an impact of 1.81xx%, downstream expected freight should use the exact computed impact unless management explicitly defines a rounded calculation policy.

---

## 5. Date Rules

Every auditable Calculator save should contain:

- Old HSD Date
- Old HSD Rate
- Current HSD Date
- Current HSD Rate
- Freight Effective From

Rules:

- Dates and rates must remain linked.
- Do not substitute a nearby date without explicit source support.
- Freight Effective From is the business key for the freight revision in the current implementation.
- Same effective date should update/upsert the intended record rather than silently create a duplicate.

---

## 6. HSD Lookup Rule

Current dashboard lookup behavior:

- If selected date matches an HSD row Start date → use that row's Old HSD.
- If selected date matches an HSD row End date → use that row's Current HSD.

If no exact match exists:

- Do not invent a rate.
- Preserve the manually entered value or require source confirmation as appropriate.

---

## 7. Actual vs Expected

`Expected Freight` and `Actual Freight` are different concepts.
Expected Freight:

- Formula-derived.
- Used for analysis/audit.

Actual Freight:

- Management/market supplied rate.
- Must not be overwritten by the expected result.

Never change an actual management rate simply to make it match the formula.

---

## 8. Audit Status Rules

### Basis Pending

Use when exact HSD basis is unavailable.
No formula-compliance judgment should be made until the basis is confirmed.

### Aligned

Current code tolerance:

```
|Actual Freight % - Expected Freight %| <= 0.50 percentage points

```

### Direction Mismatch

Use when:

- Actual and expected movements have opposite signs, and
- Both movements are materially non-zero under the current code logic.

### Over Adjusted

Use when:

- Direction is not mismatched,
- Difference exceeds tolerance,
- Absolute actual freight movement is greater than absolute expected movement.

### Under Adjusted

Use when:

- Direction is not mismatched,
- Difference exceeds tolerance,
- Absolute actual freight movement is smaller than absolute expected movement.

Do not change the 0.50 pp tolerance without explicit approval.

---

## 9. Calculator Save Business Transaction

A Calculator Save is logically one business transaction.
Required sequence:

```
Validate required inputs
→ Calculate
→ Determine effective-date record
→ Update/insert freight record
→ Store HSD basis
→ Refresh Freight History
→ Refresh Date-wise Audit
→ Persist browser state
→ Upsert Supabase freight_rates
→ Report success/failure

```

A save must not be considered fully successful if required cloud persistence fails.
If cloud persistence fails:

- Do not falsely report a successful cloud save.
- Surface a clear failure state.
- Do not hide the error by weakening database security.

---

## 10. Freight History Rules

Each freight revision should preserve:

- Effective Date
- Old Freight
- New/Actual Freight
- Source/Note

Derived values:

```
Change Rs = New Freight - Old Freight

Change % =
(New Freight - Old Freight) / Old Freight × 100

```

If Old Freight is unavailable:

- Do not invent it.
- Derived change may remain unavailable.

---

## 11. HSD History Rules

Each HSD record should preserve:

- Start Date
- End Date
- Old HSD
- Current HSD
- Difference
- Change %
- Data Flag / Note

Derived:

```
Difference = Current HSD - Old HSD

Change % =
Difference / Old HSD × 100

```

Source anomalies must be visible until approved correction is supplied.

---

## 12. Data Provenance

Business values should be treated as one of these categories:

- Management Supplied
- Official HSD Source
- User Entered
- Formula Calculated
- Database Persisted
- Imported
- Pending / Unknown

Rules:

- A calculated value is not automatically a management-approved value.
- A user-entered value is not automatically an official-source value.
- A database value is not automatically correct merely because it persisted.
- Notes should preserve provenance where practical.

---

## 13. Known Current Business Records / Conditions

The current dashboard contains management freight history including:

- 12-Jun-2026 → Rs 3,421
- 19-Jul-2026 → Rs 3,568
- 25-Jul-2026 → Rs 3,673
- 03-Aug-2026 → Rs 3,734
- 17-Aug-2026 → Rs 3,674
- 23-Aug-2026 → Rs 3,564
- 09-Sep-2026 → Rs 3,623

The 09-Sep-2026 record currently has:

- Actual Freight: Rs 3,623
- Exact HSD revision basis: not confirmed
- Required audit state: Basis Pending

Do not fabricate its HSD basis to produce a compliance result.

---

## 14. Known Data-Quality Flags

Current source includes known anomalies such as:

- Duplicate-source HSD entry around 23-Jul-2026.
- Invalid End Date in a source row around 13-Aug-2026.

Rule:

- Flag first.
- Correct only from an approved source or explicit user instruction.
- Preserve traceability of the correction.

---

## 15. Local Freight vs Total/Retail Freight

Do not silently substitute one freight basis for another.
If a source distinguishes:

- Local Freight
- Retail component
- Total Freight
- Announcement Rate

then the exact basis used by the formula must be explicit.
If the business basis is unclear:

- mark it for clarification,
- do not choose whichever number makes the calculation match.

---

## 16. Result Presentation Rules

The Calculator currently has two result presentations:

1. Screenshot-style management sheet
2. Detailed calculation result

Both must use the same underlying calculation inputs.
The visual format may round values differently, but:

- calculation logic must remain consistent,
- Actual Freight must remain actual,
- Expected Freight must remain formula-derived.

---

## 17. Export Rules

### CSV

Current business intent:

- Export Date-wise Freight Audit.
- Preserve dates, basis, HSD values, expected values, actual values, variance, status and notes.

### Print PDF

Current behavior:

- Print active dashboard panel through browser print.
- Print view should avoid unnecessary interactive controls.

Exports must not silently alter the underlying data.

---

## 18. Source Integrity / No Silent Correction

Never silently:

- Change an HSD rate
- Change a freight rate
- Change a date
- Change an impact %
- Change an audit tolerance
- Replace Actual Freight with Expected Freight
- Add a missing basis
- Remove an anomaly
- Reclassify a source value

Any correction should have:

- corrected value,
- source/authority,
- date of change where practical,
- note/reason.

---

## 19. Database Business Rules

Primary freight cloud table:

- `freight_rates`

Primary HSD cloud table:

- `hsd_rates`

For freight saves:

- `effective_date` is the current conflict/business key.
- Upsert should preserve one intended record per effective date.
- HSD basis fields should travel with the freight revision when known.

Database persistence does not override business validation.

---

## 20. Change-Control Rules

Changes requiring explicit approval:

- Core formula
- Default impact %
- Audit tolerance
- Freight basis definition
- Database business key
- Status classification logic
- Historical business values
- RLS/access policy
- Destructive bulk deletion

A UI-only request is not permission to change these rules.

---

## 21. Minimum Validation Before "Done"

For any formula/data/save change, test:

1. Known HSD dates populate correctly.
2. HSD Difference is correct.
3. HSD Change % is correct.
4. Impact calculation is correct.
5. Expected INC/DEC is correct.
6. Expected New Freight is correct.
7. Actual vs Expected Difference is correct.
8. Save updates Freight History.
9. Save updates Date-wise Audit.
10. Same effective date does not create an unintended duplicate.
11. Supabase write result is checked.
12. Reload/sync does not corrupt the saved record.
13. Basis Pending remains pending where source basis is unknown.
14. CSV uses the same business logic.
15. Existing unrelated records remain unchanged.

---

## 22. AI Decision Rule

When uncertain:

- Preserve existing verified data.
- Preserve explicit user instructions.
- State the missing fact.
- Mark pending/unknown rather than inventing.
- Make the smallest reversible technical change.

The AI's job is to implement and explain business rules, not to create business facts.
---

## Monthly PDF module addendum (20 October 2026)

This addendum describes approved requirements; a documented requirement is NOT proof of implementation.

- Use approved September 2026 Urdu PDF as the visual master for BOTH Urdu and English outputs; do not substitute the October reference layout.
- Target report: two A4 landscape pages. The actual September PDF reference file is A3 landscape, so a careful A4 adaptation and visual verification are required.
- Five KPIs: Trips, Tonnage, Actual Freight, Expected Freight, Difference.
- Detailed Excel dispatch records are the source; never count pivot/summary rows as trips. Verify sheet/header mapping and row-to-trip basis for every workbook.
- Current month / full month use the SAME design. Include only available verified records, never invent dates or rates.
- Old HSD/Freight basis must be confirmed. When the comparison basis is missing or pending, display `N/A — basis pending`, not zero or inferred amounts.
- HSD Difference = Current HSD - Old HSD. HSD Change % = (Difference / Old HSD)*100. Expected Freight Change % = HSD Change % * Impact % / 100. Default impact 50%.
- For approved separate Market + Retail calculation, compute each with its OWN confirmed HSD and freight basis, then sum Expected Market + Expected Retail. Do not use one HSD basis for both without approval.
- Monthly Difference = Actual Freight - Expected Freight. Positive (Actual > Expected) RED; negative (Actual < Expected) GREEN; zero neutral.
- Preserve full precision internally; presentation rounding must be documented. September report's per-ton intermediate rounding is an exception ONLY when explicitly confirmed applicable to that report's methodology.
- The globe icon language selection belongs in the application/Report menu. Urdu RTL and English LTR outputs must share identical source amounts. Persist language choice in app state only once implemented and validated.
- PDF generation must be offline; never depend upon Netlify or a cloud HTML preview for printing.


## Monthly PDF Module — implementation addendum
- Month-independent blank master only; no embedded September/October business data.
- Selected workbook detailed dispatch entries only, no pivot data.
- Approved market and retail HSD bases must be verified separately.
- Daily HSD rates must be explicit, without inferred dates/carry-forward.
- Actual - Expected > 0 is red, < 0 is green, = 0 neutral; missing basis is BASIS PENDING.
- 50% default impact; no premature intermediate rounding.
- Urdu and English share identical numeric calculations; only labels/direction differ.
