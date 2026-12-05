import openpyxl
WB = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'
wbf = openpyxl.load_workbook(WB, data_only=False)
die = wbf['Fuel & Diesel']
print('=== Diesel rows 100-109 (formulas+values) ===')
for r in range(100, min(110, die.max_row + 1)):
    print(r, [str(die.cell(r, c).value)[:22] for c in (3, 4, 5, 6, 7, 8)])
fr = wbf['Freight Recommendation']
print('=== FR E5/C5/G5 formulas ===')
for c in ('C5', 'E5', 'G5', 'C7'):
    print(c, '=>', str(fr[c].value)[:150])
wb.close()
