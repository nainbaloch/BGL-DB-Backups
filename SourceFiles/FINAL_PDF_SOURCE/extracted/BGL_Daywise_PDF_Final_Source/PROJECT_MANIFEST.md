# BGL Day-wise PDF Display Module — Manifest

- Module: BGL Day-wise Blank Master PDF; **not** full Freight & Fuel application.
- Main source: `generate_pdf.py`
- Visual outputs: `Daywise_Blank_Urdu.pdf`, `Daywise_Blank_English.pdf`
- Assets: `resources/BGL_Logo.png`
- Inputs: externally supplied selected `month`, `year`, `end_day`, `period_rows`, `day_rows`, `kpis`, `total`.
- Outputs: rendered PDF and corresponding print HTML.
- Authority: latest explicit user-approved layout; upstream verified business data and calculator have ownership of all financial figures.
- Do not embed dates/rates/tonnage, add calculation code, mutate workbooks, or touch Supabase.
- Language: Urdu and English only; same layout, translated labels.
- Render tests: `python -m unittest discover -s tests -v`.
- Print size: A3 landscape; pagination expands when necessary; never silently drop rows.
- Integration pending: full Windows app menu/calendar binding and approved exact reference parity.
