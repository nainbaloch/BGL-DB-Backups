import openpyxl, json, sys
from datetime import datetime, date

WB = r'C:\Users\BGL Test T1\Downloads\BGL_Freight_Fuel_New_Integrated_App\SourceFiles\BGL_Freight_Fuel_Master_V2_UPDATED_24-Oct-2026.xlsx'

wbf = openpyxl.load_workbook(WB, data_only=False)  # formulas
wbv = openpyxl.load_workbook(WB, data_only=True)   # cached values

print('=== SHEET INVENTORY ===')
for name in wbf.sheetnames:
    ws = wbf[name]
    # count non-empty cells
    print(f'{name}: {ws.max_row} rows x {ws.max_column} cols, state={ws.sheet_state}')

# key values to locate
KEYS = [3128, 3124, 3124.0, 500, 500.0, 575, 575.0, 3703, 255.14, 402.24, 3421, 3568, 3673, 3734, 3674, 3564, 3623, 50, 0.5]
def fmt(v):
    if v is None: return None
    if isinstance(v, (datetime, date)): return str(v)
    if isinstance(v, float) and v == int(v): return int(v)
    return v

print()
print('=== KEY VALUE LOCATIONS (cached values) ===')
for name in wbv.sheetnames:
    ws = wbv[name]
    for row in ws.iter_rows():
        for c in row:
            v = c.value
            if v is None: continue
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                for k in [3128,3124,500,575,3703,255.14,402.24,3421,3568,3673,3734,3674,3564,3623,3128.0,3124.0]:
                    if abs(float(v) - float(k)) < 0.005:
                        print(f'{name}!{c.coordinate} = {fmt(v)}')
                        break
wbf.close(); wbv.close()
