# BUSINESS_RULES

## 1. Core formula (non-negotiable)
- HSD difference = current HSD - old HSD
- HSD change % = difference / old HSD x 100
- Impact % applied = HSD change % x impact (default **50%**)
- Expected freight change (Rs) = old freight x impact % / 100
- Expected / **recommended** freight = old freight + expected change
- Variance (pp) = actual freight % - expected freight %

## 2. Status of a freight revision (Date wise Impact)
- |actual % - expected %| <= 0.50 pp -> **Aligned**
- opposite directions (both > 0.01) -> **Direction Mismatch**
- otherwise larger magnitude -> **Over Adjusted**, smaller -> **Under Adjusted**
- no HSD basis known -> **Basis Pending** (never invent a comparison period)

## 3. Recommended freight (live, from daily HSD)
- Baseline = the most recent freight row (its actual `newRate`) and the HSD level it was set against (its basis `newH`, else latest HSD row ending on/before its date).
- Every HSD row ending **after** the baseline date is projected: baseline x (1 + HSD % change vs baseline HSD x impact).
- KPI "Recommended freight" = last trail row; "Adjustment" = recommended - baseline.
- Daily HSD entries never create freight or impact rows; only a Calculator Save does.

## 4. Entries
- Every Calculator Save appends one freight row + one HSD row ("From Calculator"); same dates are allowed, nothing is overwritten.
- Edit (impact table) only loads values into the Calculator; Delete removes that freight row (and its own basis).
- Calculator display rounds freight increase and new retail freight to whole rupees (source-sheet style); stored values are exact.

## 5. Output
- Print/PDF = active menu with BGL logo header; buttons hidden. Excel = 3 sheets (Date wise Impact, Freight History, HSD History). CSV = Date wise Impact.
