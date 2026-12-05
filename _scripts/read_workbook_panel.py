import openpyxl, sys

path = sys.argv[1]
sheet = sys.argv[2]
r1, r2 = int(sys.argv[3]), int(sys.argv[4])
c2 = int(sys.argv[5]) if len(sys.argv) > 5 else 8

for data_only in (False, True):
    wb = openpyxl.load_workbook(path, data_only=data_only)
    if sheet not in wb.sheetnames:
        print("SHEET MISSING:", sheet, wb.sheetnames); wb.close(); continue
    ws = wb[sheet]
    print("=" * 100)
    print("MODE:", "VALUES (cached)" if data_only else "FORMULAS", "| SHEET:", sheet)
    for r in range(r1, min(r2, ws.max_row) + 1):
        for c in range(1, min(c2, ws.max_column) + 1):
            cell = ws.cell(row=r, column=c)
            if cell.value is None:
                continue
            v = cell.value
            if isinstance(v, str) and len(v) > 300:
                v = v[:300] + " ...[truncated]"
            print(f"  {cell.coordinate}: {v!r}")
    wb.close()
    if data_only:
        break
