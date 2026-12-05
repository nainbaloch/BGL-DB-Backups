# Corporate Summary — Documentation Package

Menu: Corporate Summary
Scope: Workbook ke mutabiq management summary, market/retail calculations aur daily impact.

This ZIP is a standalone documentation pack for this menu. It includes its own manifest, skill, business rules, mapping, integration rules, guiding blueprint and test plan.

**Evidence boundary:** Workbook-backed facts are documented where inspected. Exact HTML and EXE implementation details are marked NOT VERIFIED when the relevant source was not available for inspection. This is documentation, not a claim that integration is implemented.

## Added source-derived artifacts (this expanded package)
- `01_Source_Excel/Corporate_Summary_Source_28Oct2026.xlsx`: full actual source workbook, unchanged; formulas and dependent sheets retained.
- `02_PDF_Template/BGL_Corporate_Summary_Template_28Oct2026.pdf`: generated landscape PDF using the workbook's current 28-Oct-2026 data and formula logic. The report currently renders to 2 pages in this runtime; this is not claimed to match the workbook's one-page print target.
- `03_Python_Generator/corporate_summary_generator.py`: runnable generator source.
- `04_HTML_Integration/HTML_SOURCE_REQUIRED.md`: exact limitation and next required input; current HTML source was not found among supplied files.
- `04_HTML_Integration/corporate-summary-integration-contract.js`: clearly marked integration reference only, not production/current HTML source.
