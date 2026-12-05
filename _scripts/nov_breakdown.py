"""November 2026 Freight Impact — day-by-day breakdown (app logic mirror, C# semantics)."""
import os, sqlite3, calendar
from datetime import date, timedelta

DB = os.path.expandvars(r"%LOCALAPPDATA%\BGLFreightFuel\data\bgl.sqlite3")
conn = sqlite3.connect(DB); conn.row_factory = sqlite3.Row

M_DIESEL_BASE, MKT_RATE, RET_RATE, CUR_TOTAL = 403.32, 3128, 575, 3703
RET_BASE, PASS_THRU, RET_DIESEL_BASE = 500, 0.5, 255.14

def rec(rate):
    mkt = MKT_RATE * (1 + (rate - M_DIESEL_BASE) / M_DIESEL_BASE * PASS_THRU)
    ret = RET_BASE * (1 + (rate - RET_DIESEL_BASE) / RET_DIESEL_BASE * PASS_THRU)
    return mkt, ret

periods = [(date.fromisoformat(r["start_date"]), date.fromisoformat(r["end_date"] or r["start_date"]), r["new_rate"])
           for r in conn.execute("SELECT start_date,end_date,new_rate FROM hsd_rates WHERE deleted_at IS NULL AND new_rate IS NOT NULL ORDER BY start_date")]
first = min(p[0] for p in periods); latest = max(p[1] for p in periods)
hsd = {}; last = None; d = first
while d <= latest:
    rate = next((nr for s, e, nr in periods if s <= d <= e), None)
    if rate is None: rate = last
    if rate is not None: last = rate; hsd[d] = rate
    d += timedelta(days=1)

frates = [(date.fromisoformat(r["effective_date"]), r["total_freight"])
          for r in conn.execute("SELECT effective_date,total_freight FROM freight_rates WHERE deleted_at IS NULL AND total_freight IS NOT NULL ORDER BY effective_date")]

def era(dt):
    val = 0
    for ed, tf in frates:
        if ed <= dt: val = tf
    return val

saved = {date.fromisoformat(r["entry_date"]): (r["tons"], r["trips"])
         for r in conn.execute("SELECT entry_date,tons,trips FROM freight_impact_days WHERE deleted_at IS NULL AND entry_date LIKE '2026-11-%'")}

Y, M = 2026, 11
month_end = date(Y, M, calendar.monthrange(Y, M)[1])
last_hsd = None
dd = date(Y, M, 1)
while dd <= month_end:
    if hsd.get(dd): last_hsd = dd
    dd += timedelta(days=1)

print(f"{'DATE':<12}{'TON':>6}{'TRIPS':>6}{'HSD':>7}{'ERA':>7}{'EXP/T':>10}{'EXPECTED':>12}{'ACTUAL':>12}{'DIFF':>11}  SIGN")
print("-" * 100)
tot_exp = tot_act = tot_tons = 0; tot_trips = 0
dd = date(Y, M, 1)
while dd <= month_end:
    if dd > last_hsd: break
    tons, trips = saved.get(dd, (0.0, None))
    trips_c = (trips if trips is not None else 1) if dd in saved else 0
    h = hsd.get(dd)
    mkt, ret = rec(h)
    exp_t = mkt + ret
    exp = round(tons * exp_t)
    act = tons * era(dd)
    diff = exp - act
    tot_exp += exp; tot_act += act; tot_tons += tons; tot_trips += trips_c
    sign = "RED (shortfall)" if diff > 0 else ("GREEN (excess)" if diff < 0 else "-")
    flag = "" if dd in saved else "   <- no entry (zero-ton day)"
    print(f"{dd.isoformat():<12}{tons:>6.0f}{trips_c:>6}{h:>7.0f}{era(dd):>7.0f}{exp_t:>10.2f}{exp:>12,.0f}{act:>12,.0f}{diff:>11,.0f}  {sign}{flag}")
    dd += timedelta(days=1)
print("-" * 100)
print(f"{'TOTAL':<12}{tot_tons:>6.0f}{tot_trips:>6}{'':>7}{'':>7}{tot_exp/tot_tons:>10.2f}{tot_exp:>12,.0f}{tot_act:>12,.0f}{tot_exp-tot_act:>11,.0f}")
print()
print(f"  Actual   = {tot_act:,.0f}")
print(f"  Expected = {tot_exp:,.0f}")
print(f"  DIFF     = Expected - Actual = {tot_exp:,.0f} - {tot_act:,.0f} = {tot_exp-tot_act:,.0f}")
print(f"  Green kyun? Convention (FreightImpactModels.cs:105): 'Expected - Actual. Positive = shortfall (RED), negative = excess received (GREEN)'")
print(f"  -ve matlab: Actual {tot_act:,.0f} > Expected {tot_exp:,.0f} → {tot_act-tot_exp:,.0f} zyada mila → GREEN")
print(f"  Avg per ton: Actual {tot_act/tot_tons:,.2f} | Expected {tot_exp/tot_tons:,.2f}")
