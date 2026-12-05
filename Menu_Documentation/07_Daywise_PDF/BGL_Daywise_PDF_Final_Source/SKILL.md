# SKILL — BGL Day-wise PDF Display Module

Before editing: read this file, BUSINESS_RULES.md, README.md, current `generate_pdf.py`, both blank PDFs and approved reference. Check parent project SKILL/PROJECT_MANIFEST and original source workbook for any data-connected change.

Scope: **display and print only**. No HSD calculation, Excel reconciliation, database mutation, invented periods, fixed 3-row constraints, or UI redesign.

Workflow: Inspect → Map affected HTML/CSS and renderer → edit minimum → Python syntax → generate Urdu/English blank PDFs → check page count, text, month range and visual pagination → report.

Data API: `render(lang, month, year, output, data={...})`; JSON fields `end_day`, `period_rows`, `day_rows`, `kpis`, `total`. Each period row has 7 values, each day row 7 values after the date. Status cells are `{ "text": "123", "status": "shortfall" }` or `excess`. This is a visual attribute, not a calculation.

A3 landscape; report header BGL logo left and selected Month/Year right; Urdu company name in Urdu on one line, English in English; no unwanted duplicate freight summary titles. Preserve verified source values.

Separate verified stages: IMPLEMENTED / STATICALLY VALIDATED / RUNTIME TESTED / DATABASE VERIFIED / NOT VERIFIED. Do not claim Windows EXE integration without a Windows test.
