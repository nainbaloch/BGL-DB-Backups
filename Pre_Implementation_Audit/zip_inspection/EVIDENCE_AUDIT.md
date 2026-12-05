# Evidence and Source Inspection

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Inspected artifacts (read-only)
- `/mnt/data/a.pdf`: two pages with Calculator print dated 21-Oct-26; extracted text and embedded page preview inspected. Page 1 has source result plus very small detailed table, page 2 contains remaining detail fields.
- `/mnt/data/BGL_Freight_Fuel_Menu_Integrated_Source.zip`: full file list, current `bgl_app.py` function/SQL references, build script, Requirements, Final PDF and Email module READMEs, calculator rules.
- User-approved master project instructions in project context.

## Verified source observations
- Desktop source version family 1.3.2 and PySide6 implementation; local SQLite log/settings tables, not verified cloud business tables.
- Reports source uses `modules.final_pdf.generate_pdf.render`; Email uses `modules.email.email_renderer.render_email_html` with externally selected JSON payloads.
- Windows build script bundles both modules and makes folder/standalone artifacts if dependencies and build succeed; no Windows build run in this environment.
- `bgl_monthly_dispatch` remains in build hidden imports even though new standalone Monthly PDF output is not wanted.

## NOT VERIFIED
Live workbook/PSO reconciliation for sample PDF dates, Supabase state, actual Windows EXE build, Windows PDF printed readability tests, Outlook/attachment behavior, full-month bilingual pagination. All implementation guidance beyond source observations should be validated before code changes.

## Additional notes
The numeric example in `a.pdf` is illustrative evidence only and not authority for historic rates.
