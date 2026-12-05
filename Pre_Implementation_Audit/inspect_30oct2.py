import openpyxl, sys
wb = openpyxl.load_workbook(sys.argv[1], data_only=True, read_only=True)
d = wb['Diesel']
rows = list(d.iter_rows(min_row=1, max_row=6, max_col=12, values_only=True))
for i, r in enumerate(rows, 1):
    print(f'Diesel row{i}:', [str(x)[:16] if x is not None else '' for x in r])
all_rows = [r for r in d.iter_rows(min_row=3, values_only=True) if any(r)]
print(f'Diesel data rows: {len(all_rows)} | last 5:')
for r in all_rows[-5:]:
    print('  ', str(r[1])[:10], '->', str(r[2])[:10], '| old', r[3], 'new', r[4], '| pct', str(r[6])[:8])
daily = wb['Daily Impact']
drows = [r for r in daily.iter_rows(min_row=2, values_only=True) if any(r)]
print(f'Daily rows: {len(drows)} | last 4:')
for r in drows[-4:]:
    print('  ', str(r[0])[:10], '| diesel', r[1], '| current', r[2], '| rec', str(r[9])[:8])
s = wb['Automation Settings']
for cell, label in [('B2','MktBase'),('B3','MktRate'),('B4','RetailRate'),('B5','Combined'),('B6','RetBase'),('B7','Pass'),('B8','RetDiesel'),('B10','ReportDate'),('B11','LatestDate'),('B12','LatestRate'),('B19','Window')]:
    print(f'{label}: {str(s[cell].value)[:12]}')
f = wb['Freight']
frows = [r for r in f.iter_rows(min_row=3, values_only=True) if any(r)]
last = frows[-1]
print(f'Freight rows: {len(frows)} | last: {str(last[1])[:10]} market {last[6]} retail {last[10]} total {last[11]}')
wb.close()
