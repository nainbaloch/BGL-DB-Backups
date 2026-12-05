# BUSINESS_RULES — BGL Email Display Module

1. This module is a DISPLAY-ONLY component. It must not calculate HSD, Market, Retail, Actual, Expected, or Gap; no dates, rates, or other business values may be hardcoded.
2. The authoritative source for rates, amounts, formulas, history, and date selection is the separately approved Calculator/Data/Email orchestration module. Preserve distinction among local, retail, total, announced, expected, and actual freight.
3. Current-month data (calendar day 1 through the selected end date) is intended for the email BODY; the preceding history for the active freight period is intended as a separate ATTACHMENT. The upstream integration is responsible for partitioning; this display module does not infer dates or history.
4. Preserve the supplied values and signs. If a precomputed loss/shortfall indicator is received, display RED; if gain/excess, GREEN. Do not derive color from a value without an approved status.
5. Empty fields remain empty. Do not fill with examples, zero, historic rates, or fabricated dates. Do not silently correct anomalies.
6. Email body must use readable HTML tables rather than a small embedded screenshot/image; the original BGL logo image is allowed.
7. Header logo area has no report date, no gridlines, and no extraneous text. `DETAIL` and `VALUE` are correctly positioned under both Market and Retail.
8. PDF is a visual print counterpart of the email. The selected report date belongs to an external email subject or specified field; no permanent report date in the blank master.
9. No email is sent by this module. No recipient, credential, sender, or sensitive data is stored. External integration handles Outlook drafting/sending separately and must request proper authorization.
10. Do not change Supabase, Excel sources, Calculator logic, project schema, or historical records for this module.
