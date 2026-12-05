import openpyxl
WB = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'
wb = openpyxl.load_workbook(WB, data_only=True)
die = wb['Fuel & Diesel']
last = die.max_row
print('Diesel rows:', last, '| last row:', [str(die.cell(last, c).value)[:10] for c in (3, 4, 5, 6)])
print('21-Oct:', [[str(die.cell(r, c).value)[:10] for c in (3, 4, 5, 6)] for r in range(3, last + 1) if str(die.cell(r, 3).value)[:10] == '2026-10-21'])
bad = sum(1 for r in range(3, last + 1) if die.cell(r, 3).value and die.cell(r, 4).value and str(die.cell(r, 4).value)[:10] < str(die.cell(r, 3).value)[:10])
print('End<Start:', bad)
dis = wb['Daily Impact']
print('DI first:', [str(dis.cell(2, c).value)[:10] for c in (1, 2, 3, 10, 11)])
print('DI last:', [str(dis.cell(733, c).value)[:10] for c in (1, 2, 3, 10, 11)])
fr = wb['Freight Recommendation']
print('FR cards:', fr['A5'].value, '|', fr['C5'].value, '|', fr['E5'].value, '|', fr['G5'].value)
print('FR dates:', str(fr['A7'].value)[:10], '|', str(fr['C7'].value)[:10])
em = wb['Email']
print('Email C3:', em['C3'].value, '| K8:', em['K8'].value)
print('Email last grid row:', [str(em.cell(46, c).value)[:10] for c in (1, 3, 7, 9)], '|', [str(em.cell(45, c).value)[:10] for c in (11, 13, 17, 19)])
wb.close()
