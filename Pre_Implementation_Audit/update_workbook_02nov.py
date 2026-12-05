import os, shutil, sqlite3, datetime, sys
import win32com.client as win32

SRC = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'
BAK = SRC.replace('.xlsx', '_backup_before_02Nov_update.xlsx')
PSO_URL = 'https://psopk.com/fuel-prices/pol/archives'

shutil.copy2(SRC, BAK)
print('backup:', BAK)

# ---------- 1) DB se data ----------
db = os.path.expandvars(r'%LOCALAPPDATA%\BGLFreightFuel\data\bgl.sqlite3')
conn = sqlite3.connect(db)
cur = conn.cursor()

periods = []  # (start, end, new_rate) ASC
for row in cur.execute("SELECT start_date, end_date, new_rate FROM hsd_rates WHERE deleted_at IS NULL AND new_rate IS NOT NULL ORDER BY start_date, id"):
    s = datetime.date.fromisoformat(row[0]); e = datetime.date.fromisoformat(row[1]); r = float(row[2])
    if e < s: e = s
    periods.append((s, e, r))

freight_periods = []  # (start, total) ASC
for row in cur.execute("SELECT effective_date, total_freight FROM freight_rates WHERE deleted_at IS NULL AND total_freight IS NOT NULL ORDER BY effective_date"):
    freight_periods.append((datetime.date.fromisoformat(row[0]), float(row[1])))

latest_hsd_date = max(p[1] for p in periods)
latest_rate = [p[2] for p in periods if p[1] == latest_hsd_date][-1]
conn.close()

def effective_diesel(day):
    for s, e, r in periods:
        if s <= day <= e: return r, True
    prev = [p for p in periods if p[1] < day]
    if prev: return max(prev, key=lambda p: p[1])[2], False
    return None, False

def era_total(day):
    applicable = [f for f in freight_periods if f[0] <= day]
    return applicable[-1][1] if applicable else None

D1, D2 = datetime.date(2024, 11, 1), datetime.date(2026, 11, 2)
def DT(d):  # COM ko datetime.datetime chahiye
    return datetime.datetime(d.year, d.month, d.day) if not hasattr(d, 'hour') else d
BASE_MKT_D, MKT, RET_D, RETB, PASS = 403.32, 3128.0, 255.14, 500.0, 0.5

def day_rows():
    d = D1
    while d <= D2:
        diesel, official = effective_diesel(d)
        if diesel is None:
            d += datetime.timedelta(days=1); continue
        total = era_total(d)
        mchg = (diesel - BASE_MKT_D) / BASE_MKT_D
        market = round(MKT * (1 + mchg * PASS))
        rchg = (diesel - RET_D) / RET_D
        retail = round(RETB * (1 + rchg * PASS))
        rec = market + retail
        impact = (total if total else 0) - rec
        yield d, diesel, total, mchg, market, rchg, retail, rec, impact, official
        d += datetime.timedelta(days=1)

rows = list(day_rows())
print('daily rows to write:', len(rows), 'first:', rows[0][0], 'last:', rows[-1][0])

# ---------- 2) Excel COM ----------
xl = win32.DispatchEx('Excel.Application')
xl.Visible = False
xl.DisplayAlerts = False
wb = None
try:
    wb = xl.Workbooks.Open(SRC)

    # ===== Fuel & Diesel sheet =====
    dws = wb.Worksheets('Fuel & Diesel')
    last = dws.Cells(dws.Rows.Count, 3).End(-4162).Row  # xlUp
    print('Diesel sheet last row:', last)

    # fixes: 21-Oct rate 389.08 -> 389.80 (+0.53), 13-Aug End invalid -> same-day
    r = 3
    while r <= last:
        cv = dws.Cells(r, 3).Value
        if cv is not None:
            d = cv.date() if hasattr(cv, 'date') else cv
            if d == datetime.date(2026, 10, 21) and abs((dws.Cells(r, 6).Value or 0) - 389.08) < 0.001:
                dws.Cells(r, 6).Value = 389.80
                dws.Cells(r, 7).Formula = f'=F{r}-E{r}'
                dws.Cells(r, 8).Formula = f'=G{r}/E{r}'
                print('21-Oct rate fixed in workbook')
            if d == datetime.date(2026, 8, 13):
                ev = dws.Cells(r, 4).Value
                ev_d = ev.date() if hasattr(ev, 'date') else ev
                if ev_d and ev_d < d:
                    dws.Cells(r, 4).Value = DT(d)
                    print('13-Aug End date fixed in workbook')
        r += 1

    # append new HSD periods jo workbook me nahi hain
    added = 0
    for s, e, rate in periods:
        if s <= datetime.date(2026, 10, 28):
            continue  # workbook me already
        prev_end_cell = dws.Cells(last, 4)
        prev_end = prev_end_cell.Value
        prev_end_d = prev_end.date() if hasattr(prev_end, 'date') else prev_end
        if prev_end_d and prev_end_d < s - datetime.timedelta(days=1):
            dws.Cells(last, 4).Value = DT(s - datetime.timedelta(days=1))  # pichli row ka end band karo
        last += 1
        dws.Cells(last, 2).Value = 'HSD'
        dws.Cells(last, 3).Value = DT(s)
        dws.Cells(last, 4).Value = DT(e)
        old_rate = None
        for ps, pe, pr in periods:
            if pe < s: old_rate = pr
        dws.Cells(last, 5).Value = old_rate if old_rate else rate
        dws.Cells(last, 6).Value = rate
        dws.Cells(last, 7).Formula = f'=F{last}-E{last}'
        dws.Cells(last, 8).Formula = f'=G{last}/E{last}'
        dws.Cells(last, 9).Value = 'PSO POL Archive | ' + PSO_URL
        added += 1
    print('Diesel sheet: appended', added, 'rows')

    # ===== Daily Impact sheet — 01-Nov-2024 se 02-Nov-2026 =====
    dis = wb.Worksheets('Daily Impact')
    dis.Rows('2:400').Delete()  # purani data rows clear (headings row 1 safe)
    r = 2
    for d, diesel, total, mchg, market, rchg, retail, rec, impact, official in rows:
        dis.Cells(r, 1).Value = DT(d)
        dis.Cells(r, 1).NumberFormat = 'dd-mmm-yy'
        dis.Cells(r, 2).Value = diesel
        dis.Cells(r, 3).Value = total if total else 3703
        dis.Cells(r, 4).Formula = f"=(B{r}-'Automation Settings'!$B$2)/'Automation Settings'!$B$2"
        dis.Cells(r, 5).Formula = f"=D{r}*'Automation Settings'!$B$7"
        dis.Cells(r, 6).Formula = f"=ROUND('Automation Settings'!$B$3*(1+E{r}),0)"
        dis.Cells(r, 7).Formula = f"=(B{r}-'Automation Settings'!$B$8)/'Automation Settings'!$B$8"
        dis.Cells(r, 8).Formula = f"=G{r}*'Automation Settings'!$B$7"
        dis.Cells(r, 9).Formula = f"=ROUND('Automation Settings'!$B$6*(1+H{r}),0)"
        dis.Cells(r, 10).Formula = f'=F{r}+I{r}'
        dis.Cells(r, 11).Formula = f'=C{r}-J{r}'
        dis.Cells(r, 12).Value = PSO_URL
        dis.Cells(r, 13).Value = 'Official effective rate' if official else 'Carry-forward from last PSO effective rate'
        r += 1
    print('Daily Impact rows written:', r - 2)

    # ===== Automation Settings =====
    aus = wb.Worksheets('Automation Settings')
    aus.Range('B10').Value = datetime.datetime(2026, 11, 2)   # Report Date
    aus.Range('B11').Value = DT(latest_hsd_date)              # Latest Effective Diesel Date (31-Oct)
    aus.Range('B12').Value = latest_rate                  # Latest Diesel Rate (402.96)

    # ===== AI Audit (light refresh) =====
    ai = wb.Worksheets('AI Audit')
    ai.Range('C2').Value = latest_rate
    ai.Range('C3').Value = DT(latest_hsd_date)

    xl.CalculateFullRebuild()
    wb.Save()
    print('saved')
finally:
    if wb is not None: wb.Close(SaveChanges=False)
    xl.Quit()
PYEOF
