import sqlite3, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

db = r"C:\Users\BGL Test T1\AppData\Local\BGLFreightFuel\data\bgl.sqlite3"
con = sqlite3.connect(db)
con.row_factory = sqlite3.Row
cur = con.cursor()

print("=== freight_impact_days schema ===")
for r in cur.execute("PRAGMA table_info(freight_impact_days)"):
    print(dict(r))

print("=== freight_impact_days Nov 2026 rows ===")
sql = "SELECT * FROM freight_impact_days WHERE entry_date >= '2026-11-01' AND entry_date < '2026-12-01' ORDER BY entry_date"
for r in cur.execute(sql):
    print(dict(r))

print("=== freight_rates schema ===")
for r in cur.execute("PRAGMA table_info(freight_rates)"):
    print(dict(r))

print("=== freight_rates rows (EffectiveDate >= 2026-09-01) ===")
sql2 = "SELECT id, effective_date, new_market, new_retail, total_freight, remarks, deleted_at FROM freight_rates WHERE effective_date >= '2026-09-01' ORDER BY effective_date"
for r in cur.execute(sql2):
    print(dict(r))
