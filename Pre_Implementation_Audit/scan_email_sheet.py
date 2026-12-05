import openpyxl
WB = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'
wb = openpyxl.load_workbook(WB, data_only=True)
ws = wb['Email']
count = 0
for row in ws.iter_rows():
    cells = [f'{c.coordinate}={str(c.value)[:40]}' for c in row if c.value is not None]
    if cells:
        print(' | '.join(cells[:8]))
        count += 1
    if count >= 40: break
wb.close()
