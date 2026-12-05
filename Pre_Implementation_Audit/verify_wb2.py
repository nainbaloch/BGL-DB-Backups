import openpyxl
WB = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'
wb = openpyxl.load_workbook(WB, data_only=True)
dis = wb['Daily Impact']
print('DI row2:', [str(dis.cell(2, c).value)[:10] for c in (1, 2, 3, 10, 11)])
print('DI row733:', [str(dis.cell(733, c).value)[:10] for c in (1, 2, 3, 10, 11, 13)])
die = wb['Fuel & Diesel']
last = die.max_row
print('Diesel last:', [str(die.cell(last, c).value)[:10] for c in (3, 4, 5, 6)])
print('21-Oct row:', [[str(die.cell(r, c).value)[:10] for c in (3, 4, 6)] for r in range(3, last) if str(die.cell(r, 3).value)[:10] == '2026-10-21'])
fr = wb['Freight Recommendation']
print('FR cards:', fr['A5'].value, '|', fr['C5'].value, '|', fr['E5'].value, '|', fr['G5'].value)
print('FR dates:', str(fr['A7'].value)[:10], '|', str(fr['C7'].value)[:10])
aus = wb['Automation Settings']
print('Auto B10/B11/B12:', str(aus['B10'].value)[:10], '|', str(aus['B11'].value)[:10], '|', aus['B12'].value)
wb.close()
