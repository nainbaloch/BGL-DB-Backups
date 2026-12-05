# BGL Monthly PDF — Source Module

**Scope:** Monthly PDF only. This folder is **not** the complete app or its final ZIP.

## Files
- `bgl_monthly_dispatch.py`: source workbook reader, financial comparison, bilingual local PDF generator.
- `resources/monthly_print_template.html`: **actual active blank print template**. No embedded month or freight history.
- `resources/Monthly_Blank_Master_Visual.pdf` and `.html`: approved blank master visual references, not data input and not a fillable PDF engine.
- `resources/BGL_Logo.png`: original logo.
- `BUSINESS_RULES.md`, `SKILL.md`: business safeguards and module workflow.
- `tests/test_monthly.py`: synthetic tests (no company data changed).

## Usage
```python
from bgl_monthly_dispatch import generate
result = generate('report.pdf', 'MONTH_DETAIL.xlsx', 2026, 10,
                  logo='resources/BGL_Logo.png', language='ur')
# If NO VERIFIED bases are supplied: Expected and Difference are blank/BASIS PENDING.
```
Use `language='en'` for English, `language='ur'` for Urdu. The application globe selector and persisted setting belong in `bgl_app.py` **and are NOT integrated by this module**.

When approved bases and daily HSD have been independently verified:
```python
result = generate('report.pdf', 'MONTH_DETAIL.xlsx', 2026, 10, language='en',
 basis={'market':{'verified':True,'old_freight':APPROVED_MARKET,'old_hsd':APPROVED_MARKET_HSD},
        'retail':{'verified':True,'old_freight':APPROVED_RETAIL,'old_hsd':APPROVED_RETAIL_HSD}},
 hsd_by_date={DATE_1:OFFICIAL_DAILY_HSD, DATE_2:OFFICIAL_DAILY_HSD})
```
No hardcoded past months, data, or presumptive carried-forward HSD rates. If any selected daily HSD is missing, the full comparison remains BASIS PENDING.

## Controls and limitations
- Data sheet must have `vehicle`, `ton`, `date`, `per ton` headers. Each detail row = 1 trip **for the separately approved October-type source**, not necessarily for every other workbook. Pivot/summary sheets without detail headers are ignored.
- Source workbooks are read-only. Original business data is not modified.
- A4 landscape fixed **two-page target**. Very dense full-month tables may overflow/clamp; visual inspection is required before declaring production-ready.
- Printer/browser Windows runtime and GUI selector integration are **NOT VERIFIED**.
- Visual blank reference itself is not an editable PDF field template. Actual runtime print uses `monthly_print_template.html`, offline (no Netlify).
- Financial difference is **Actual − Expected**: positive red, negative green.
- Internal comparison uses full decimal precision; display rounds only. Approved Sep-specific intermediate rounding is **not assumed**; clarify before reproducing Sep financial totals.
- A comparison shown as pending is not Rs 0.

## Month / Date-wise buttons (incremental module)
Run `python bgl_report_controls.py` on a desktop with Python/Tkinter installed.
Choose a local **individual dispatch** workbook; select 🌐 `ur` or `en`.
- **Month:** generate a report from *all existing* detailed dispatch rows in the selected calendar month.
- **Date-wise:** click one or more days in the calendar, then Preview / Print PDF; the report contains *only* the selected dates with source entries. Nonexistent dates are not filled with invented trips.
- On Windows PDF export uses installed Edge/Chrome; otherwise `weasyprint` is used. The button creates a PDF; printing is via the PDF viewer. It does not automatically send a print job.
- No HSD rate or basis is invented; expected and variance remain BASIS PENDING until approved bases and daily HSD can be supplied.
- **Integration boundary:** this is a standalone module UI, NOT YET linked into `bgl_app.py` or the full Master ZIP. It currently prints using the monthly module's existing A4 report layout. The separately approved A3 two-page Day-wise reference layout is NOT YET used for selected-date exports.
- This module assumes *one detail row = one trip* only for Excel sources where that business rule is explicitly approved.
