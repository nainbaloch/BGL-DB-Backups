import datetime
import win32com.client as win32

SRC = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'
EPOCH = datetime.date(1899, 12, 30)
PSO_URL = 'https://psopk.com/fuel-prices/pol/archives'

def serial(d):
    return (d - EPOCH).days

# DB/PSO ki sahi daily rows 06-Oct -> 28-Oct (21-Oct fix samet)
rows_db = [
    (datetime.date(2026, 10, 6), datetime.date(2026, 10, 6), 399.64, 397.76),
    (datetime.date(2026, 10, 7), datetime.date(2026, 10, 7), 397.76, 395.85),
    (datetime.date(2026, 10, 8), datetime.date(2026, 10, 8), 395.85, 394.94),
    (datetime.date(2026, 10, 9), datetime.date(2026, 10, 9), 394.94, 395.72),
    (datetime.date(2026, 10, 10), datetime.date(2026, 10, 12), 395.72, 396.24),
    (datetime.date(2026, 10, 13), datetime.date(2026, 10, 13), 396.24, 396.85),
    (datetime.date(2026, 10, 14), datetime.date(2026, 10, 14), 396.85, 396.82),
    (datetime.date(2026, 10, 15), datetime.date(2026, 10, 15), 396.82, 396.65),
    (datetime.date(2026, 10, 16), datetime.date(2026, 10, 19), 396.65, 396.96),
    (datetime.date(2026, 10, 20), datetime.date(2026, 10, 20), 396.96, 389.27),
    (datetime.date(2026, 10, 21), datetime.date(2026, 10, 21), 389.27, 389.80),
    (datetime.date(2026, 10, 22), datetime.date(2026, 10, 22), 389.80, 390.11),
    (datetime.date(2026, 10, 23), datetime.date(2026, 10, 23), 390.11, 391.75),
    (datetime.date(2026, 10, 24), datetime.date(2026, 10, 26), 391.75, 393.66),
    (datetime.date(2026, 10, 27), datetime.date(2026, 10, 27), 393.66, 395.82),
    (datetime.date(2026, 10, 28), datetime.date(2026, 10, 28), 395.82, 398.07),
]

xl = win32.DispatchEx('Excel.Application')
xl.Visible = False
xl.DisplayAlerts = False
wb = None
try:
    wb = xl.Workbooks.Open(SRC)

    # ===== 1) Diesel: purani merged period row (06-Oct) ko DB ki 16 daily rows se replace =====
    dws = wb.Worksheets('Fuel & Diesel')
    target = None
    last = dws.Cells(dws.Rows.Count, 3).End(-4162).Row
    for r in range(3, last + 1):
        cv = dws.Cells(r, 3).Value
        if cv is not None and serial(cv.date() if hasattr(cv, 'date') else cv) == serial(datetime.date(2026, 10, 6)):
            target = r
            break
    if target:
        dws.Rows(target).Delete()
        dws.Rows(f'{target}:{target + len(rows_db) - 1}').Insert()
        for i, (s, e, o, n) in enumerate(rows_db):
            r = target + i
            dws.Cells(r, 2).Value = 'HSD'
            dws.Cells(r, 3).Value = serial(s)
            dws.Cells(r, 4).Value = serial(e)
            dws.Cells(r, 5).Value = o
            dws.Cells(r, 6).Value = n
            dws.Cells(r, 7).Formula = f'=F{r}-E{r}'
            dws.Cells(r, 8).Formula = f'=G{r}/E{r}'
            dws.Cells(r, 9).Value = 'PSO POL Archive | ' + PSO_URL
            dws.Cells(r, 3).NumberFormat = 'dd-mmm-yy'
            dws.Cells(r, 4).NumberFormat = 'dd-mmm-yy'
        print('Diesel: 16 daily rows (06-Oct -> 28-Oct) written at row', target)
    else:
        print('WARN: 06-Oct row nahi mili')

    # ===== 2) FR + Email: formula ranges $100 -> $800 =====
    for sheet_name in ('Freight Recommendation', 'Email'):
        ws = wb.Worksheets(sheet_name)
        ur = ws.UsedRange
        max_r, max_c = ur.Rows.Count, ur.Columns.Count
        changed = 0
        for r in range(1, max_r + 1):
            for c in range(1, max_c + 1):
                cell = ws.Cells(r, c)
                f = cell.Formula
                if isinstance(f, str) and f.startswith('=') and '$100' in f:
                    cell.Formula = f.replace('$100', '$800')
                    changed += 1
        print(sheet_name, 'ranges $100->$800:', changed)

    xl.CalculateFullRebuild()
    wb.Save()
    print('saved')
finally:
    if wb is not None: wb.Close(SaveChanges=False)
    xl.Quit()
