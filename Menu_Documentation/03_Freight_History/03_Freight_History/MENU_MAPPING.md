# MENU_MAPPING.md — Freight History

## Approved menu scope
Excel workbook ki freight revision history.

## Workbook / source basis
Source workbook sheet Freight. Columns observed: Start, End, OLD Market, INC, Percent, New, OLD Retail, INC, New Retail, Parcent, Total Freight, Remarks. Source Fuel HSD + Freight.xlsx contains Freight sheet with 27 rows and formula cells; master workbook includes the same Freight sheet and additional derived sheets.

## Data and UI mapping
Map each source row by effective Start/End dates. Market revision: OLD Market → INC → Percent → New. Retail revision: OLD Retail → INC → New Retail → Parcent. Total Freight and Remarks remain distinct fields. Preserve source row order and original dates. Do not infer missing Retail values from Total Freight or market rate.

## Dependencies
Excel Freight sheet; menu table/filter; date range selection; Corporate Summary and Freight Recommendation read-only consumers; exports/print. Database table mapping is NOT VERIFIED without current schema and HTML/EXE source.

## Mapping confidence
- Workbook sheet/field evidence: inspected where explicitly named above.
- HTML DOM IDs and JS functions: NOT VERIFIED.
- EXE module/function mapping: NOT VERIFIED.
- Supabase table/column mapping: NOT VERIFIED.
- Do not create implementation names from this conceptual map.
