import datetime
import win32com.client as win32

SRC = r'C:\Users\BGL Test T1\Desktop\BGL_Freight_&_Fuel_Master_28Oct_2026.xlsx'
EPOCH = datetime.date(1899, 12, 30)
PSO_URL = 'https://psopk.com/fuel-prices/pol/archives'

def serial(d):
    return (d - EPOCH).days

xl = win32.DispatchEx('Excel.Application')
xl.Visible = False
xl.DisplayAlerts = False
wb = None
try:
    wb = xl.Workbooks.Open(SRC)

    # ===== 1) Diesel sheet: 21-Oct row insert (agar nahi) + last-3 rows ki dates serial =====
    dws = wb.Worksheets('Fuel & Diesel')
    last = dws.Cells(dws.Rows.Count, 3).End(-4162).Row

    has_21 = False
    for r in range(3, last + 1):
        cv = dws.Cells(r, 3).Value
        if cv is not None and serial(cv.date() if hasattr(cv, 'date') else cv) == serial(datetime.date(2026, 10, 21)):
            has_21 = True
            break

    if not has_21:
        insert_at = None
        for r in range(3, last + 1):
            cv = dws.Cells(r, 3).Value
            if cv is not None and serial(cv.date() if hasattr(cv, 'date') else cv) == serial(datetime.date(2026, 10, 20)):
                insert_at = r + 1
                break
        if insert_at:
            dws.Rows(insert_at).Insert()
            dws.Cells(insert_at, 2).Value = 'HSD'
            dws.Cells(insert_at, 3).Value = serial(datetime.date(2026, 10, 21))
            dws.Cells(insert_at, 4).Value = serial(datetime.date(2026, 10, 21))
            dws.Cells(insert_at, 5).Value = 389.27
            dws.Cells(insert_at, 6).Value = 389.80
            dws.Cells(insert_at, 7).Formula = f'=F{insert_at}-E{insert_at}'
            dws.Cells(insert_at, 8).Formula = f'=G{insert_at}/E{insert_at}'
            dws.Cells(insert_at, 9).Value = 'PSO POL Archive | ' + PSO_URL
            last += 1
            print('21-Oct row inserted at', insert_at)

    # last 3 data rows (29/30/31-Oct) — rate se pehchano, serial dates likho
    rate_map = {399.82: datetime.date(2026, 10, 29), 400.67: datetime.date(2026, 10, 30), 402.96: datetime.date(2026, 10, 31)}
    fixed = 0
    for r in range(3, last + 1):
        fval = dws.Cells(r, 6).Value
        if fval is not None:
            for rate, d in rate_map.items():
                if abs(fval - rate) < 0.001:
                    dws.Cells(r, 3).Value = serial(d)
                    dws.Cells(r, 4).Value = serial(d)
                    fixed += 1
    print('last-3 diesel date serials fixed:', fixed)

    # End<Start check (13-Aug etc.)
    bad = 0
    for r in range(3, last + 1):
        cv, ev = dws.Cells(r, 3).Value, dws.Cells(r, 4).Value
        if cv is not None and ev is not None:
            cd = serial(cv.date() if hasattr(cv, 'date') else cv)
            ed = serial(ev.date() if hasattr(ev, 'date') else ev)
            if ed < cd:
                dws.Cells(r, 4).Value = cd
                bad += 1
    print('End<Start fixed:', bad)

    # ===== 2) Formula ranges 500 -> 800 (Freight Recommendation + Email) =====
    for sheet_name in ('Freight Recommendation', 'Email'):
        ws = wb.Worksheets(sheet_name)
        changed = 0
        for row in ws.UsedRange.Rows:
            pass
        ur = ws.UsedRange
        for cell in ur:
            f = cell.Formula
            if isinstance(f, str) and '$500' in f:
                cell.Formula = f.replace('$500', '$800')
                changed += 1
        print(sheet_name, 'formula ranges extended:', changed)

    # ===== 3) Email sheet: header date + current diesel line + date-wise grid 01-Oct se 02-Nov =====
    em = wb.Worksheets('Email')
    em.Range('C3').Value = 'Management Report | 02-Nov-2026'
    em.Range('K8').Value = '31-Oct-2026 - Rs 402.96/L'

    # engine se daily values (fixed baselines — sheet formulas jaisa)
    BASE_MKT_D, MKT, RET_D, RETB, PASS = 403.32, 3128.0, 255.14, 500.0, 0.5
    diesel_by_day = {
        1: 400.35, 2: 399.34, 3: 399.64, 4: 399.64, 5: 399.64, 6: 397.76, 7: 395.85,
        8: 394.94, 9: 395.72, 10: 396.24, 11: 396.24, 12: 396.24, 13: 396.85, 14: 396.82,
        15: 396.65, 16: 396.96, 17: 396.96, 18: 396.96, 19: 396.96, 20: 389.27, 21: 389.80,
        22: 390.11, 23: 391.75, 24: 393.66, 25: 393.66, 26: 393.66, 27: 395.82, 28: 398.07,
        29: 399.82, 30: 400.67, 31: 402.96,
    }
    # 01/02-Nov: carry-forward 402.96
    diesel_by_day[32] = 402.96  # 01-Nov (Nov month day 1)
    diesel_by_day[33] = 402.96  # 02-Nov

    start = datetime.date(2026, 10, 1)
    days = [start + datetime.timedelta(days=i) for i in range(33)]

    def entries():
        for d in days:
            dl = diesel_by_day[(d - start).days + 1]
            mchg = (dl - BASE_MKT_D) / BASE_MKT_D
            market = round(MKT * (1 + mchg * PASS))
            rchg = (dl - RET_D) / RET_D
            retail = round(RETB * (1 + rchg * PASS))
            rec = market + retail
            impact = 3703 - rec
            yield d, dl, rec, impact

    ents = list(entries())
    left = ents[:17]
    right = ents[17:]

    r = 30
    for d, dl, rec, impact in left:
        em.Cells(r, 1).Value = serial(d)
        em.Cells(r, 1).NumberFormat = 'dd-mmm-yy'
        em.Cells(r, 3).Value = dl
        em.Cells(r, 5).Value = 'Rs 3,703/T'
        em.Cells(r, 7).Value = f'Rs {rec:,}/T'
        em.Cells(r, 9).Value = ('-' if impact < 0 else '') + 'Rs {:,}/T'.format(abs(impact))
        r += 1
    r = 30
    for d, dl, rec, impact in right:
        em.Cells(r, 11).Value = serial(d)
        em.Cells(r, 11).NumberFormat = 'dd-mmm-yy'
        em.Cells(r, 13).Value = dl
        em.Cells(r, 15).Value = 'Rs 3,703/T'
        em.Cells(r, 17).Value = f'Rs {rec:,}/T'
        em.Cells(r, 19).Value = ('-' if impact < 0 else '') + 'Rs {:,}/T'.format(abs(impact))
        r += 1
    print('Email grid updated:', len(ents), 'days')

    xl.CalculateFullRebuild()
    wb.Save()
    print('saved')
finally:
    if wb is not None: wb.Close(SaveChanges=False)
    xl.Quit()
