# BUSINESS_RULES.md — BGL Freight & Fuel
## HSD-to-freight calculation
HSD Difference = Current HSD - Old HSD
HSD Change % = (HSD Difference / Old HSD) × 100
Expected Freight Change % = HSD Change % × Impact %
Default Impact = 50%
Expected Freight INC/DEC = Old Freight × Expected Freight Change % / 100
Expected New Freight = Old Freight + Expected Freight INC/DEC
Actual vs Expected Difference = Actual Freight - Expected New Freight

Use full precision internally. Round for display only unless an approved workbook formula explicitly rounds intermediate values.

## Distinct measures
Never confuse or silently substitute:
- Local Freight
- Retail Freight
- Total Freight
- Announcement Rate
- Expected Freight
- Actual Freight
- Implemented/current freight

## Basis pending
If Actual Freight is known but exact HSD revision basis is not confirmed, retain status `BASIS PENDING`. Never invent a basis.

## Workbook-specific controls
- Preserve workbook formulas and source values.
- The 22-Oct-2026 master workbook's AI Audit records implemented freight lock Rs 3,703/T and says not to overwrite absent an approved freight revision after 14-Sep-2026 (baseline evidence only; verify latest approved instruction before operational use).
- Daily Impact sign convention in workbook AI Audit: Impact = Current - Recommended; negative when Recommended > Current.
- Daily Impact calculated market/retail formulas use ROUND in the workbook. Do not replace with a generic formula without approval.
- The 28-Oct-2026 workbook is a later, distinct version. Do not blend it into 22-Oct history without explicit approval.
