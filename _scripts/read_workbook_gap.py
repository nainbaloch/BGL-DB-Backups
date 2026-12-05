import openpyxl, sys

path = sys.argv[1]
sheet_filter = sys.argv[2] if len(sys.argv) > 2 else "Freight Recommendation"
rows_limit = int(sys.argv[3]) if len(sys.argv) > 3 else 16

for data_only in (False, True):
    wb = openpyxl.load_workbook(path, data_only=data_only, read_only=False)
    print("=" * 90)
    print("MODE:", "VALUES (cached)" if data_only else "FORMULAS")
    print("SHEETS:", wb.sheetnames)
    for name in wb.sheetnames:
        if sheet_filter.lower() not in name.lower():
            continue
        ws = wb[name]
        print(f"\n--- SHEET: {name}  dims={ws.dimensions} ---")
        for r in range(1, min(rows_limit, ws.max_row) + 1):
            vals = []
            for c in range(1, min(8, ws.max_column) + 1):
                cell = ws.cell(row=r, column=c)
                v = cell.value
                if v is None:
                    continue
                vals.append(f"{cell.coordinate}={v!r}")
            if vals:
                print(f"  R{r}: " + " | ".join(vals))
    wb.close()
    if data_only:
        break
