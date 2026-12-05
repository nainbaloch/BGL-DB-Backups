# Email System

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Reference
`modules/email/email_renderer.py` and `resources/Email_Blank_Outlook.html`. HTML tables in message body, company logo, combined detail, Market and Retail separately, formula sections and date-wise detail.

## Approved data contract
Prevalidated JSON keys: `location`, `date_range`, `combined`, `market`, `retail`, `market_formula`, `retail_formula`, `daily` (objects keyed to exact headers). Renderer is display-only. Current month body plus previous history PDF attachment is intended workflow, **not end-to-end verified**.

## Flow
Validate recipients and approved payload → generate HTML → preview → create Outlook draft for human review/send → attach approved historical PDF when available → log actual result. Do not claim email sent merely because draft opened.

## Known Outlook risk
Data-URI embedded logo may be blocked; production Outlook sender should use CID attachment after Windows validation. Current EXE connects preview/draft to new renderer via JSON picker. No verified fully automatic source mapping or historical attachment.
