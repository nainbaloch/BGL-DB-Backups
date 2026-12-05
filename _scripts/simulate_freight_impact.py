"""Freight Impact Build() simulation — mirrors FreightImpactService.Build + FreightCalculator."""
import os, sqlite3, sys
from datetime import date, timedelta

DB = os.path.expandvars(r"%LOCALAPPDATA%\BGLFreightFuel\data\bgl.sqlite3")
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

# ---- approved settings (CalculationSettings.ApprovedDefaults) ----
M_DIESEL_BASE, MKT_RATE, RET_RATE, CUR_TOTAL = 403.32, 3128, 575, 3703
RET_BASE, PASS_THRU, RET_DIESEL_BASE = 500, 0.5, 255.14

def rec(rate):
    mchg = (rate - M_DIESEL_BASE) / M_DIESEL_BASE
    mimp = mchg * PASS_THRU
    m_exact = MKT_RATE * (1 + mimp)
    cchg = (rate - RET_DIESEL_BASE) / RET_DIESEL_BASE
    rimp = cchg * PASS_THRU
    r_exact = RET_BASE * (1 + rimp)
    return m_exact, r_exact

# ---- HSD daily map with carry-forward (DailyImpactReader.Read) ----
periods = [(date.fromisoformat(r["start_date"]),
            date.fromisoformat(r["end_date"]) if r["end_date"] else None,
            r["new_rate"])
           for r in conn.execute("SELECT start_date,end_date,new_rate FROM hsd_rates WHERE deleted_at IS NULL AND new_rate IS NOT NULL ORDER BY start_date")]
periods = [(s, e or s, nr) for s, e, nr in periods]
first = min(p[0] for p in periods)
latest = max(p[1] for p in periods)
hsd = {}
last = None
d = first
while d <= latest:
    rate = None
    for s, e, nr in periods:
        if s <= d <= e:
            rate = nr; break
    if rate is None:
        rate = last
    if rate is not None:
        last = rate
        hsd[d] = rate
    d += timedelta(days=1)

# ---- freight era rates ----
frates = [(date.fromisoformat(r["effective_date"]), r["total_freight"], r["new_market"])
          for r in conn.execute("SELECT effective_date,total_freight,new_market FROM freight_rates WHERE deleted_at IS NULL AND total_freight IS NOT NULL ORDER BY effective_date")]

def era(dt):
    val = None
    for ed, tf, nm in frates:
        if ed <= dt: val = (tf, nm)
    return val if val else (0, None)

# ---- saved manual entries ----
saved = [(date.fromisoformat(r["entry_date"]), r["tons"], r["trips"])
         for r in conn.execute("SELECT entry_date,tons,trips FROM freight_impact_days WHERE deleted_at IS NULL")]

def build(year, month):
    days = []
    for dt, tons, trips in sorted([e for e in saved if e[0].year == year and e[0].month == month], reverse=True):
        tf, nm = era(dt)
        h = hsd.get(dt)
        m_exp = r_exp = None
        if h:
            me, re = rec(h)
            m_exp, r_exp = round(tons * me), round(tons * re)
        days.append(dict(date=dt, trips=trips or 1, tons=tons, actual=tons * (tf or 0),
                         hsd=h, m_exp=m_exp, r_exp=r_exp, applicable=tf or None))
    # zero-ton padding up to last HSD date of month
    import calendar
    month_end = date(year, month, calendar.monthrange(year, month)[1])
    last_hsd = None
    dd = date(year, month, 1)
    while dd <= month_end:
        if hsd.get(dd): last_hsd = dd
        dd += timedelta(days=1)
    if last_hsd:
        present = {x["date"] for x in days}
        dd = date(year, month, 1)
        while dd <= last_hsd:
            if dd not in present:
                tf, nm = era(dd)
                days.append(dict(date=dd, trips=0, tons=0, actual=0, hsd=hsd.get(dd),
                                 m_exp=0, r_exp=0, applicable=tf or None))
            dd += timedelta(days=1)
    days.sort(key=lambda x: x["date"])
    tons_t = sum(x["tons"] for x in days)
    trips_t = sum(x["trips"] for x in days)
    actual_t = sum(x["actual"] for x in days)
    exp_t = sum((x["m_exp"] or 0) + (x["r_exp"] or 0) for x in days)
    return days, dict(tons=tons_t, trips=trips_t, actual=actual_t, expected=exp_t,
                      diff=actual_t - exp_t)

months = sorted({(e[0].year, e[0].month) for e in saved}, reverse=True)
print(f"Saved months (dropdown): {months}")
print(f"HSD daily map: {first} .. {latest}  ({len(hsd)} days)")
print()
for y, m in months[:3]:
    days, t = build(y, m)
    print(f"=== {y}-{m:02d} === days={len(days)} tons={t['tons']:,.0f} trips={t['trips']} "
          f"actual={t['actual']:,.0f} expected={t['expected']:,.0f} diff={t['diff']:,.0f}")
# December 2026 (current month, no manual entries)
days, t = build(2026, 12)
print(f"=== 2026-12 === days={len(days)} tons={t['tons']:,.0f} trips={t['trips']} "
      f"actual={t['actual']:,.0f} expected={t['expected']:,.0f}")
for x in days:
    print(f"   {x['date']} hsd={x['hsd']} tons={x['tons']} actual={x['actual']:,.0f} "
          f"m_exp={x['m_exp']} r_exp={x['r_exp']} rate={x['applicable']}")
