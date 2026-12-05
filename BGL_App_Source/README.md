# BGL Freight & Fuel — v1.3.3 (HSD per-row Edit/Delete + Approved Email Format)

Ye **v1.3.2** source par based hai, do features add hue hain:

1. **Fuel/Diesel screen me har HSD entry ke right side par `Edit` aur `Delete` buttons** — pehle row select karne ki zaroorat nahi (toolbar buttons ab bhi kaam karte hain).
2. **Email menu ab approved `BGL_Email_PDF_Source` renderer (email_pdf_zip package) use karta hai** — corporate table layout: logo, COMBINED DETAIL, MARKET BASE RATE + RETAIL RATE panels with formulas, date-wise impact. Blank output approved `Email_Blank_Outlook.html` reference se byte-identical verified. Purana ad-hoc HTML format replace ho gaya. App sirf precalculated values ko payload me format karta hai — calculation app ke engine me hi hoti hai (display-only renderer rule).

## Kaise chalayen

**Tareeqa 1 (source se):** `RUN_BGL_APP.cmd` double-click karo. (Zaroori: `py -m pip install PySide6 openpyxl pywin32 requests beautifulsoup4 reportlab` — aapke system pe ye already installed hain.)

**Tareeqa 2 (exe se):** agar `dist\BGL_Freight_Fuel.exe` build ho gayi hai to wo direct chalao.

Workbook pehli dafa Settings me select karni hogi (ya purani exe ki settings auto pick ho jayengi kyunke sab `%LOCALAPPDATA%\BGL_Freight_Fuel` share karte hain).

## Edit / Delete ka behavior (business-safe)

- **Edit:** row ke `Edit` button se dialog khulta hai — Start/End dates, Old Rate, New Rate, Remarks change kar sakte hain. INC aur % khud calculate ho kar likhe jate hain (`new − old`, `inc/old`).
- **Delete:** row ke `Delete` button par click → confirmation dialog (date aur rate dikhta hai) → Yes par hi row delete hoti hai.
- **Har edit/delete se pehle workbook ka automatic backup** `backups\` folder me ban jata hai (pehle se maujood `create_backup()` logic).
- Har action app ke audit log me record hota hai (`fuel` category).
- Delete ke baad agli row ka `OLD` rate chain formula Excel me apne aap adjust ho jata hai (jaise existing delete button karta hai).

## Kya change hui (technical)

`bgl_app.py` (v1.3.2 → v1.3.3):
1. `FuelScreen` table 7 → 8 columns; last column "Action".
2. `refresh()` ab har row par `_action_widget()` (Edit + Delete buttons) set karta hai.
3. `_edit`/`_delete` handlers `_edit_row(idx)`/`_delete_row(idx)` me refactor — toolbar aur per-row dono same handlers use karte hain.
4. QSS me `RowEditBtn` / `RowDelBtn` styles (compact blue/red buttons).
5. `render_email_html(s, calc, daily, report_date)` ab approved `email_renderer.py` (email_pdf_zip package) ko payload de kar call karta hai — payload keys package ke LABELS se exact match (combined/market/retail/daily + formulas). Purana embedded CSS/HTML template hata diya gaya.
6. `APP_VERSION = "1.3.3"`.

Naye files:
- `email_renderer.py` — approved display-only renderer (unchanged copy from BGL_Email_PDF_Source package)
- `resources/BGL_Original_Logo.png` — approved logo (renderer data-URI me embed karta hai)

Exe note: PyInstaller build me `--add-data "resources/BGL_Original_Logo.png;resources"` zaroori hai (onefile me renderer apne resources folder me logo dhoondhta hai).

`bgl_support.py`: `BGL_v1_3_repaired` wala hi hai (koi change nahi) — PSO update, migration aur seed ke liye zaroori.

## Tests (29/30-Oct-2026 — workbook COPY par, asli files untouched)

- HSD row actions: py_compile PASS; edit (258.43 → 999.99 read-back) PASS; delete (117→116) PASS; per-row buttons UI test PASS
- Email link: blank render == approved Email_Blank_Outlook.html (byte-identical) PASS; real values render (393.66 → 3091/636/3727, 38 daily rows, logo, formulas) PASS; EmailScreen offscreen preview approved format PASS
- PyInstaller build PASS (logo bundled)

## Aage ka note (aapne kaha tha ke baqi aap khud theek karenge)

Data corrections ke liye ab aapke paas ye buttons hain: 23-Jul-2026 ki duplicate rows (teeno identical), 13-Aug-2026 ka invalid End date, aur 24-Oct-2026 ka End date — inhe aap Delete/Edit se khud theek kar sakte hain. Har correction se pehle backup apne aap ban jayega.
