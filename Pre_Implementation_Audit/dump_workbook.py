import openpyxl
from datetime import datetime, date

WB = r'C:\Users\BGL Test T1\Downloads\BGL_Freight_Fuel_New_Integrated_App\SourceFiles\BGL_Freight_Fuel_Master_V2_UPDATED_24-Oct-2026.xlsx'
OUT = r'C:\Users\BGL Test T1\Downloads\BGL_Freight_Fuel_New_Integrated_App\Pre_Implementation_Audit'

wbf = openpyxl.load_workbook(WB, data_only=False)
wbv = openpyxl.load_workbook(WB, data_only=True)

def fmt(v):
    if v is None: return ''
    if isinstance(v, (datetime, date)): return str(v)[:10]
    return str(v)

for name in wbf.sheetnames:
    wsf, wsv = wbf[name], wbv[name]
    lines = [f'===== SHEET: {name} ({wsf.max_row}x{wsf.max_column}) =====']
    for rf, rv in zip(wsf.iter_rows(), wsv.iter_rows()):
        cells = []
        for cf, cv in zip(rf, rv):
            f, v = cf.value, cv.value
            if f is None and v is None: continue
            if isinstance(f, str) and f.startswith('='):
                cells.append(f'{cf.coordinate}: FORMULA[{f}] => {fmt(v)}')
            else:
                cells.append(f'{cf.coordinate}: {fmt(f)}')
        if cells:
            lines.append('  ' + ' | '.join(cells))
    with open(f'{OUT}\dump_{name.replace(" ", "_")}.txt', 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines))
    print(f'{name}: dumped {len(lines)-1} non-empty rows')
wbf.close(); wbv.close()
