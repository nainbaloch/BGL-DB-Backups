import openpyxl
from datetime import datetime, date

MASTER = r'C:\Users\BGL Test T1\Downloads\BGL_Freight_Fuel_New_Integrated_App\SourceFiles\BGL_Freight_Fuel_Master_V2_UPDATED_24-Oct-2026.xlsx'
RECHECK = r'C:\Users\BGL Test T1\Desktop\Freight & Fuel Recheckig.xlsx'

def norm(v):
    if v is None: return ''
    if isinstance(v, (datetime, date)): return str(v)[:10]
    if isinstance(v, float) and v == int(v): return str(int(v))
    return str(v)

ma = openpyxl.load_workbook(MASTER, data_only=True)
rc = openpyxl.load_workbook(RECHECK, data_only=True)

for sheet in ['Freight', 'HSD Fuel']:
    ms, rs = ma[sheet], rc[sheet]
    print(f'=== {sheet}: master {ms.max_row}r vs recheck {rs.max_row}r ===')
    diffs = 0
    max_r = min(ms.max_row, rs.max_row)
    for mr, rr in zip(ms.iter_rows(min_row=3, max_row=max_r), rs.iter_rows(min_row=3, max_row=max_r)):
        for mc, rcell in zip(mr, rr):
            mv, rv = mc.value, rcell.value
            if mv is None and rv is None: continue
            # compare column by column position
            if norm(mv) != norm(rv):
                print(f'  Row {mc.row} col {mc.column_letter}: master[{norm(mv)[:60]}] vs recheck[{norm(rv)[:60]}]')
                diffs += 1
    print(f'  -> {diffs} cell differences in shared range')
    if ms.max_row != rs.max_row:
        print(f'  NOTE: master has {ms.max_row - rs.max_row} extra rows (newer data)')
print()
print('Sheets only in master:', [s for s in ma.sheetnames if s not in rc.sheetnames])
print('Sheets only in recheck:', [s for s in rc.sheetnames if s not in ma.sheetnames])
ma.close(); rc.close()
