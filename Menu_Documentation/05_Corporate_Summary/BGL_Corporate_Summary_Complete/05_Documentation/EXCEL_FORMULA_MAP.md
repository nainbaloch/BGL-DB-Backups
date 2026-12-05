# Corporate Summary — actual Excel source map

**Source:** `BGL_Freight_Fuel_Master_UPDATED_28Oct2026.xlsx` (copied unchanged into this package). Sheet `Corporate Summary` has range A1:W45, landscape one-page print area A1:W45, with merged-cell layout. The formulas below are taken from the workbook, not inferred.

## Report layout
- C1:J2: Bridgeline Global Logistics Pvt Ltd
- C3:J3: Management Report and report date
- A4:T4: Freight Rate Calculation Summary
- A7:T7: Combined Detail
- A8:J15: combined/current/calculated rates and gap
- A17:J23: Market Base Rate details
- K17:T24: Retail Rate details
- A25:J26 and K25:T26: market/retail calculation descriptions
- A28:T28: combined freight date-wise impact section
- A29:M45: date-wise rows
- V2:W3 PSO check; V5:W6 print/PDF; V8:W9 email; V11:W12 AI audit actions (workbook labels)

## Key formula cells (exact source formulas)
- K9: `="Rs "&TEXT('Automation Settings'!B3,"#,##0")&"/T"`
- K10: `="Rs "&TEXT('Automation Settings'!B4,"#,##0")&"/T"`
- K11: `="Rs "&TEXT('Automation Settings'!B5,"#,##0")&"/T"`
- K12: latest Daily Impact column F by MAX date in column A
- K13: latest Daily Impact column I by MAX date in column A
- K14: latest Daily Impact column J by MAX date in column A
- K15: latest Daily Impact column K formatted as signed gap
- G19: Automation Settings B3 (confirmed market rate)
- G20: latest Daily Impact D (diesel change %)
- G21: latest Daily Impact E (market impact %)
- G22: latest Daily Impact F (calculated market rate)
- G23: calculated market minus Automation Settings B3, formatted signed
- Q19: Automation Settings B4 (confirmed retail rate)
- Q20: Automation Settings B6 (original retail base)
- Q21: Automation Settings B8 (original retail diesel base)
- Q22: latest Daily Impact H (cumulative retail impact %)
- Q23: latest Daily Impact I (calculated retail rate)
- Q24: Automation Settings B4 minus latest Daily Impact I, formatted signed
- A26 formula text uses Current Market × [1 + (Diesel % × Impact %)]
- K26 formula text uses Original Retail × [1 + (Cumulative Diesel % × Impact %)]

## Supporting Daily Impact logic (actual workbook formula pattern)
For each date row (example row 29; row references advance):
- D: `(Brow-'Automation Settings'!$B$2)/'Automation Settings'!$B$2`
- E: `Drow*'Automation Settings'!$B$7`
- F: `ROUND('Automation Settings'!$B$3*(1+Erow),0)`
- G: `(Brow-'Automation Settings'!$B$8)/'Automation Settings'!$B$8`
- H: `Grow*'Automation Settings'!$B$7`
- I: `ROUND('Automation Settings'!$B$6*(1+Hrow),0)`
- J: `Frow+Irow`
- K: `Crow-Jrow` (Current - Recommended; negative when recommendation exceeds current)

## Automation Settings values in this source version
- B2 Market Diesel Base Rate = 403.32
- B3 Current Market Base Rate = 3,128
- B4 Current Retail Rate = 575
- B5 Current Combined Freight = 3,703
- B6 Original Retail Base = 500
- B7 Diesel Freight Pass-through = 0.5
- B8 Original Retail Diesel Base = 255.14
- B10 Report Date = 28-Oct-2026
- B11 Latest Effective Diesel Date = 28-Oct-2026
- B12 Latest Diesel Rate = 398.07
- B18 Summary Print Range setting = A1:T42 (note: Corporate Summary sheet print area is A1:W45; preserve this workbook discrepancy and do not silently reconcile)
- B19 Summary History Window = 21

## Version / source controls
This is the 28-Oct-2026 workbook version. Do not merge with the 22-Oct-2026 master. The AI Audit sheet records implemented freight lock Rs 3,703/T and instructs preserving it absent an approved freight revision after 14-Sep-2026. Treat that as this workbook's recorded control, not as a new user approval.
