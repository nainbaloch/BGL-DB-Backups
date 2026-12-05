import sqlite3
conn = sqlite3.connect(r"C:\Users\BGL Test T1\AppData\Local\BGLFreightFuel\data\bgl.sqlite3")
cur = conn.cursor()
for t in ("freight_rates", "hsd_rates", "daily_impact"):
    n = cur.execute(f"SELECT COUNT(*) FROM {t} WHERE deleted_at IS NULL").fetchone()[0]
    print(f"{t}: {n}")
print("latest HSD:", cur.execute("SELECT start_date, end_date, old_rate, new_rate FROM hsd_rates WHERE deleted_at IS NULL ORDER BY start_date DESC LIMIT 3").fetchall())
print("latest daily:", cur.execute("SELECT impact_date, diesel_rate, current_rate, recommended, impact FROM daily_impact WHERE deleted_at IS NULL ORDER BY impact_date DESC LIMIT 3").fetchall())
print("latest freight:", cur.execute("SELECT effective_date, new_market, total_freight FROM freight_rates WHERE deleted_at IS NULL ORDER BY effective_date DESC LIMIT 1").fetchone())
print("flagged:", cur.execute("SELECT COUNT(*) FROM hsd_rates WHERE data_flag <> ''").fetchone()[0], "hsd /",
      cur.execute("SELECT COUNT(*) FROM freight_rates WHERE data_flag <> ''").fetchone()[0], "freight")
print("import_runs:", cur.execute("SELECT status, started_at FROM import_runs ORDER BY id DESC LIMIT 1").fetchone())
conn.close()
