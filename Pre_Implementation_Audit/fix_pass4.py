import datetime
import win32com.client as win32

SRC = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'

xl = win32.DispatchEx('Excel.Application')
xl.Visible = False
xl.DisplayAlerts = False
wb = None
try:
    wb = xl.Workbooks.Open(SRC)

    for sheet_name in ('Freight Recommendation', 'Email'):
        ws = wb.Worksheets(sheet_name)
        ur = ws.UsedRange
        max_r, max_c = ur.Rows.Count, ur.Columns.Count
        changed = 0
        for r in range(1, max_r + 1):
            for c in range(1, max_c + 1):
                cell = ws.Cells(r, c)
                f = cell.Formula
                if isinstance(f, str) and f.startswith('=') and '$500' in f:
                    cell.Formula = f.replace('$500', '$800')
                    changed += 1
        print(sheet_name, 'ranges extended:', changed)

    xl.CalculateFullRebuild()
    wb.Save()
    print('saved')
finally:
    if wb is not None: wb.Close(SaveChanges=False)
    xl.Quit()
