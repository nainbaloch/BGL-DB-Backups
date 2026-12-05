import openpyxl, re

WB = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'
wb = openpyxl.load_workbook(WB, data_only=True)

print('=== SHEETS ===')
for name in wb.sheetnames:
    ws = wb[name]
    print(f'{name}: {ws.max_row} rows x {ws.max_column} cols')

for name in wb.sheetnames:
    ws = wb[name]
    print(f'--- {name} (pehli 6 rows) ---')
    count = 0
    for row in ws.iter_rows():
        cells = [f'{c.coordinate}={str(c.value)[:26]}' for c in row if c.value is not None]
        if cells:
            print('   ', ' | '.join(cells[:10]))
            count += 1
        if count >= 6: break
wb.close()
