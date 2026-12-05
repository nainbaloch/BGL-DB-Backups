# BGL Email Report — Project Manifest

Module: `BGL_Email_PDF_Source` (not the full app).
Entry: `email_renderer.py` (`render_email_html`, `save_html`).
Visual print reference: `resources/Email_Blank_Master.pdf`.
Outlook body: `resources/Email_Blank_Outlook.html` (generated from same approved field labels).
Asset: `resources/BGL_Original_Logo.png`.
Data contract: `report_date`, `location`, `date_range`, `combined`, `market`, `retail`, `market_formula`, `retail_formula`, `daily`. All values supplied externally and already validated/calculated.
Dependencies: Python standard library; optional PDF printer external to this module.
No database, email transport, calendar picker, freight calculator, or Excel parser is implemented here.
