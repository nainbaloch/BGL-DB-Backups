# BGL Email Freight Rate Summary — Blank Master & Outlook Body

This is a standalone **display-only source package**, not the full BGL Windows software and not a working Outlook sender.

## Files
- `email_renderer.py`: safe HTML renderer for already calculated values.
- `resources/Email_Blank_Master.pdf`: approved corrected one-page A4 landscape blank visual reference.
- `resources/Email_Blank_Outlook.html`: blank actual HTML-table email body (not a tiny embedded screenshot).
- `resources/BGL_Original_Logo.png`: original approved logo asset.
- `BUSINESS_RULES.md`, `SKILL.md`, `PROJECT_MANIFEST.md`: module rules and ownership.
- `tests/test_email_renderer.py`: smoke/HTML-safety checks.

## Usage

Blank email body: `python email_renderer.py --output blank_email.html`

With approved **precalculated, preselected data**: `python email_renderer.py --input-json approved_display_values.json --output email_body.html`

Input object keys: `location`, `date_range`, `combined`, `market`, `retail`, `market_formula`, `retail_formula`, `daily` (list of row objects using exact header keys). The renderer does **not** search, filter, or derive business dates and values.

Current month in email body, historical portion as PDF attachment: **pending integration** in app/Outlook sending workflow. This package does not send email, create a live historical attachment, or calculate anything. PDF reference is a separate fixed blank layout; HTML-to-PDF parity with complex real data is not yet verified.

Outlook compatibility: uses table-based HTML with original logo embedded as a data URI for browser preview. Some Outlook versions block data-URI images; production email should convert the logo to an approved CID attachment in the sender component. Desktop Outlook runtime test still required.
