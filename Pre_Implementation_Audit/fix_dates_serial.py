import os, datetime
import win32com.client as win32

SRC = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'
EPOCH = datetime.date(1899, 12, 30)

def serial(d):
    return (d - EPOCH).days

d1, d2 = datetime.date(2024, 11, 1), datetime.date(2026, 11, 2)
days = [d1 + datetime.timedelta(days=i) for i in range((d2 - d1).days + 1)]

xl = win32.DispatchEx('Excel.Application')
xl.Visible = False
xl.DisplayAlerts = False
wb = None
try:
    wb = xl.Workbooks.Open(SRC)

    # ===== Daily Impact: A column sab serials =====
    dis = wb.Worksheets('Daily Impact')
    r = 2
    for d in days:
        dis.Cells(r, 1).Value = serial(d)  # int serial — tz-proof
        r += 1
    last_di = r - 1
    print('Daily Impact A serials written:', last_di - 1)

    # ===== Diesel sheet =====
    dws = wb.Worksheets('Fuel & Diesel')
    last = dws.Cells(dws.Rows.Count, 3).End(-4162).Row
    fixes = 0
    r = 3
    while r <= last:
        cv = dws.Cells(r, 3).Value
        if cv is None:
            r += 1; continue
        # COM date ko serial me convert (naive)
        d = serial(cv.date() if hasattr(cv, 'date') else cv)
        if d == serial(datetime.date(2026, 10, 21)) and abs((dws.Cells(r, 6).Value or 0) - 389.08) < 0.001:
            dws.Cells(r, 3).Value = serial(datetime.date(2026, 10, 21))
            dws.Cells(r, 4).Value = serial(datetime.date(2026, 10, 21))
            dws.Cells(r, 6).Value = 389.80
            dws.Cells(r, 7).Formula = f'=F{r}-E{r}'
            dws.Cells(r, 8).Formula = f'=G{r}/E{r}'
            fixes += 1
        if d == serial(datetime.date(2026, 8, 13)):
            ev = dws.Cells(r, 4).Value
            ev_d = serial(ev.date() if hasattr(ev, 'date') else ev)
            if ev_d < d:
                dws.Cells(r, 4).Value = d  # 13-Aug End fix
                fixes += 1
        # appended rows (29/30/31-Oct) ke C/D bhi serials karo
        if d in (serial(datetime.date(2026, 10, 29)), serial(datetime.date(2026, 10, 30)), serial(datetime.date(2026, 10, 31))):
            dws.Cells(r, 3).Value = d
            dws.Cells(r, 4).Value = d
            fixes += 1
        r += 1
    print('Diesel fixes:', fixes)

    # ===== Automation Settings + AI Audit =====
    aus = wb.Worksheets('Automation Settings')
    aus.Range('B10').Value = serial(datetime.date(2026, 11, 2))
    aus.Range('B10').NumberFormat = 'dd-mmm-yy'
    aus.Range('B11').Value = serial(datetime.date(2026, 10, 31))
    aus.Range('B11').NumberFormat = 'dd-mmm-yy'
    ai = wb.Worksheets('AI Audit')
    ai.Range('C3').Value = serial(datetime.date(2026, 10, 31))
    ai.Range('C3').NumberFormat = 'dd-mmm-yy'

    xl.CalculateFullRebuild()
    wb.Save()
    print('saved')
finally:
    if wb is not None: wb.Close(SaveChanges=False)
    xl.Quit()
