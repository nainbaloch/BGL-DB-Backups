import openpyxl, sys
wb = openpyxl.load_workbook(sys.argv[1], data_only=True, read_only=True)
print('SHEETS:', wb.sheetnames)
hsd = wb['HSD Fuel']
rows = list(hsd.iter_rows(min_row=3, values_only=True))
hsd_rows = [r for r in rows if any(r)]
print(f'HSD rows: {len(hsd_rows)} | last 6:')
for r in hsd_rows[-6:]:
    print('  ', str(r[1])[:10], '->', str(r[2])[:10], '| old', r[3], 'new', r[4])
daily = wb['Daily Impact']
drows = [r for r in daily.iter_rows(min_row=2, values_only=True) if any(r)]
print(f'Daily rows: {len(drows)} | last 4:')
for r in drows[-4:]:
    print('  ', str(r[0])[:10], '| diesel', r[1], '| current', r[2], '| rec', r[9])
s = wb['Automation Settings']
for cell, label in [('B10','Report Date'), ('B11','Latest HSD Date'), ('B12','Latest HSD Rate')]:
    print(f'{label}: {str(s[cell].value)[:10]}')
f = wb['Freight']
frows = [r for r in f.iter_rows(min_row=3, values_only=True) if any(r)]
last = frows[-1]
print(f'Freight rows: {len(frows)} | last: {str(last[1])[:10]} market {last[6]} total {last[11]}')
wb.close()
