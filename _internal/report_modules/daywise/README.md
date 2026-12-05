# BGL Day-wise Blank PDF — Final Display Source

**Scope:** approved bilingual Urdu/English *blank visual master* and external-data display renderer. Neither business data nor formulas are embedded. This source is **not** the full Windows app.

## Files
- `generate_pdf.py`: single layout and language-aware renderer
- `Daywise_Blank_Urdu.pdf`, `Daywise_Blank_English.pdf`: blank PDF formats
- `resources/BGL_Logo.png`: original supplied logo
- `BUSINESS_RULES.md`, `SKILL.md`: protection and requirements
- `tests/test_display.py`: display-only regression tests

## Generate blank PDFs
`python generate_pdf.py --language both`

## Generate an externally prepared display
`python generate_pdf.py --language ur --month 10 --year 2026 --data-json supplied_display_data.json --output report.pdf`

Payload sample (demonstration of **schema**, not approved business data):
`{"end_day": 19, "kpis": ["", "", "", "", ""], "period_rows": [], "day_rows": {}, "total": ""}`

`period_rows`: list of 7-display-cell arrays. `day_rows`: mapping day number -> 7-display-cell array (columns after Date). Each cell is a string or an object `{"text":"...","status":"shortfall|excess"}`. The upstream calculator/auditor must calculate and verify status.

Month selection and calendar-based date selection are external UI/data features. The renderer displays their selected range; it does not itself select dates, read Excel, count trips, calculate expected freight, or write Supabase.

**Known limits:** Complete pixel parity with Drive design not verified; all high-value/large table pagination cases need visual QA; Windows application integration not tested.

## Testing summary (2026-10-20)
- Python syntax: PASS.
- Four source tests: PASS.
- Blank English and Urdu PDFs generated: PASS, 2 pages each, A3 landscape.
- Integration to Windows app: NOT VERIFIED.
- Full dynamic period overflow: NOT VERIFIED.
