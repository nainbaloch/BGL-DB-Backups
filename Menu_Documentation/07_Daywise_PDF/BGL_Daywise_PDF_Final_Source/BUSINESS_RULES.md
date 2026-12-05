# BGL Day-wise PDF — BUSINESS RULES

1. PDF is a **display-only** component. Calculations, verified freight revision periods, dates, dispatch tonnage and records come from other approved modules. Never hardcode source values or calculate HSD/market/retail inside the PDF template.
2. One approved blank design; Urdu and English translate labels only. The report keeps BGL logo, company name (one line), month/year and five KPI boxes.
3. Freight Rate Period Summary rows are dynamic: one input record = one visible row; do not preallocate three rows and do not create a new period for repeated dispatch at the same rate.
4. Date display begins at day 1 and ends at **the externally selected end date**. Heading and cells must match. For a 19-day range: 1–15 and 16–19. Day 16+ table does not appear if end date <=15. Month-day validity is calendar-checked. No fixed 16–31 title.
5. Source may optionally supply records for individual days. Missing records remain visually empty; PDF renderer must neither synthesize trips nor infer dates/rates. **Which dates should be included** is decided by the external report selection module.
6. Shortfall (`Expected > Actual`) displays **RED**; excess (`Actual > Expected`) displays **GREEN**; parity neutral. The external business module supplies status. Financial audit conventions stay separate.
7. Integers must not display trailing `.00`. Non-zero paisa may appear. Presentation does not change source precision or historical values.
8. Keep amounts legible and avoid clipping; allow an additional page rather than dropping input rows. Page size A3 Landscape. Pagination is content-driven, not guaranteed single-page for arbitrary datasets.
9. Blank master contains no historical rate, amount, dispatch or month-specific business data. Do not change business data, Excel, Supabase, calculator or unrelated UI.
