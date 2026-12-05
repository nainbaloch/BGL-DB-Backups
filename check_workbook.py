import openpyxl
wb = openpyxl.load_workbook(r'C:\Users\BGL Test T1\Downloads\BGL_Freight_Fuel_New_Integrated_App\SourceFiles\BGL_Freight_Fuel_Master_V2_UPDATED_24-Oct-2026.xlsx', read_only=True)
print('Sheets:', wb.sheetnames)
for name in wb.sheetnames:
    ws = wb[name]
    print(f'  {name}: {ws.max_row} rows x {ws.max_column} cols')
    for i, row in enumerate(ws.iter_rows(min_row=1, max_row=min(5, ws.max_row), values_only=True)):
        print(f'    Row {i+1}: {row[:10]}')
wb.close()