import openpyxl, re
from collections import defaultdict

WB = r'SourceFiles\BGL_Freight_Fuel_Master_V2_UPDATED_30-Oct-2026.xlsx'
wb = openpyxl.load_workbook(WB, data_only=False)

print('=== SHEETS ===')
for name in wb.sheetnames:
    ws = wb[name]
    print(f'{name}: {ws.max_row} rows x {ws.max_column} cols')

print()
print('=== HAR SHEET: columns + UNIQUE FORMULA PATTERNS ===')
for name in wb.sheetnames:
    ws = wb[name]
    cols = {}
    formulas = set()
    for row in ws.iter_rows():
        for c in row:
            if c.value is None: continue
            col = c.column_letter
            cols.setdefault(col, c.value if not str(c.value).startswith('=') else f'[formula]')
            if isinstance(c.value, str) and c.value.startswith('='):
                # row number ko N se replace kar ke pattern banao
                pat = re.sub(r'\$?\d+', 'N', c.value)
                formulas.add(f'{col}: {pat[:110]}')
    print(f'--- {name} ---')
    print('  headers row1/2:', {k: str(v)[:28] for k, v in sorted(cols.items())[:16]})
    for f in sorted(formulas):
        print('  FX', f[:115])
wb.close()
