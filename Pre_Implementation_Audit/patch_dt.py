p = r'Pre_Implementation_Audit\update_workbook_02nov.py'
s = open(p, encoding='utf-8').read()

helper = '''D1, D2 = datetime.date(2024, 11, 1), datetime.date(2026, 11, 2)
def DT(d):  # COM ko datetime.datetime chahiye
    return datetime.datetime(d.year, d.month, d.day) if not hasattr(d, 'hour') else d'''
s = s.replace("D1, D2 = datetime.date(2024, 11, 1), datetime.date(2026, 11, 2)", helper, 1)

s = s.replace("dws.Cells(r, 4).Value = d", "dws.Cells(r, 4).Value = DT(d)", 1)
s = s.replace("dws.Cells(last, 4).Value = s - datetime.timedelta(days=1)", "dws.Cells(last, 4).Value = DT(s - datetime.timedelta(days=1))", 1)
s = s.replace("dws.Cells(last, 3).Value = s", "dws.Cells(last, 3).Value = DT(s)", 1)
s = s.replace("dws.Cells(last, 4).Value = e", "dws.Cells(last, 4).Value = DT(e)", 1)
s = s.replace("dis.Cells(r, 1).Value = d", "dis.Cells(r, 1).Value = DT(d)", 1)
s = s.replace("aus.Range('B10').Value = datetime.date(2026, 11, 2)", "aus.Range('B10').Value = datetime.datetime(2026, 11, 2)", 1)
s = s.replace("aus.Range('B11').Value = latest_hsd_date", "aus.Range('B11').Value = DT(latest_hsd_date)", 1)
s = s.replace("ai.Range('C3').Value = latest_hsd_date", "ai.Range('C3').Value = DT(latest_hsd_date)", 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched')
