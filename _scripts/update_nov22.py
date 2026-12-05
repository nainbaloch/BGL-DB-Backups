import sqlite3, sys, datetime
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

db = r"C:\Users\BGL Test T1\AppData\Local\BGLFreightFuel\data\bgl.sqlite3"
bak = r"C:\Users\BGL Test T1\Desktop\BGL Freight & Fuel\DB_Backups\bgl_backup_2026-11-22_1330.sqlite3"

# --- 1. Safe backup (sqlite backup API, app-running safe) ---
src = sqlite3.connect(db)
dst = sqlite3.connect(bak)
src.backup(dst)
dst.close()
print("Backup OK:", bak)

cur = src.cursor()
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "Z"
NOTE = "Day-wise Loading Details (user attachment 22-Nov-26)"

# date -> (tons, trips)  [image 22-Nov-26, 01..19 Nov]
target = {
    "2026-11-01": (0.0, 0),
    "2026-11-02": (370.0, 7),
    "2026-11-03": (430.0, 7),
    "2026-11-04": (430.0, 8),
    "2026-11-05": (155.0, 3),
    "2026-11-06": (215.0, 4),
    "2026-11-07": (275.0, 5),
    "2026-11-08": (250.0, 5),
    "2026-11-09": (370.0, 7),
    "2026-11-10": (355.0, 6),
    "2026-11-11": (365.0, 7),
    "2026-11-12": (275.0, 5),
    "2026-11-13": (310.0, 6),
    "2026-11-14": (250.0, 5),
    "2026-11-15": (215.0, 4),
    "2026-11-16": (250.0, 5),
    "2026-11-17": (465.0, 9),
    "2026-11-18": (300.0, 5),
    "2026-11-19": (260.0, 5),
}

for d, (tons, trips) in target.items():
    rows = cur.execute("SELECT id, version, tons, trips, note FROM freight_impact_days WHERE entry_date = ? AND deleted_at IS NULL", (d,)).fetchall()
    for rid, ver, otons, otrips, onote in rows:
        if abs(otons - tons) < 0.001 and otrips == trips:
            if onote != NOTE:
                cur.execute("UPDATE freight_impact_days SET note = ?, updated_at = ? WHERE id = ?", (NOTE, now, rid))
            print(d, "unchanged", otons, otrips, "id", rid)
            break
        cur.execute("UPDATE freight_impact_days SET deleted_at = ?, updated_at = ?, version = version + 1 WHERE id = ?", (now, now, rid))
        print(d, "soft-delete old id", rid, "was", otons, otrips)
        cur.execute("INSERT INTO freight_impact_days (entry_date, tons, trips, note, created_at, updated_at, created_by, device_id, version, deleted_at, sync_status) VALUES (?, ?, ?, ?, ?, ?, '', '', ?, NULL, 'local')", (d, tons, trips, NOTE, now, now, ver + 1))
        print(d, "inserted", tons, trips)
        break
    else:
        cur.execute("INSERT INTO freight_impact_days (entry_date, tons, trips, note, created_at, updated_at, created_by, device_id, version, deleted_at, sync_status) VALUES (?, ?, ?, ?, ?, ?, '', '', ?, NULL, 'local')", (d, tons, trips, NOTE, now, now, 1))
        print(d, "inserted", tons, trips)

src.commit()

# --- 2. Verify ---
print("=== VERIFY ===")
vsql = "SELECT entry_date, tons, trips FROM freight_impact_days WHERE entry_date >= '2026-11-01' AND entry_date < '2026-12-01' AND deleted_at IS NULL ORDER BY entry_date"
ok = True
seen = {}
tt = 0.0
tr = 0
for d, t, n in cur.execute(vsql):
    seen[d] = (t, n)
    tt = tt + t
    tr = tr + n
for d, (tons, trips) in target.items():
    got = seen.get(d)
    if got is None or abs(got[0] - tons) > 0.001 or got[1] != trips:
        print("FAIL", d, "expected", tons, trips, "got", got)
        ok = False
extra = [x for x in seen if x not in target]
if extra:
    print("EXTRA rows:", extra)
    ok = False
print("Total:", tt, "MT /", tr, "trips over", len(seen), "days")
print("RESULT:", "ALL OK" if ok else "MISMATCH")
src.close()
