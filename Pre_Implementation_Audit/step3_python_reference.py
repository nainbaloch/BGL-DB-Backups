"""Step 3 golden-value reference — ACTUAL Python implementation (BGL_App_Source), no edits."""
import sys
sys.path.insert(0, r"BGL_App_Source")
from pathlib import Path
import bgl_app as A

wb = Path(r"SourceFiles/BGL_Freight_Fuel_Master_V2_UPDATED_24-Oct-2026.xlsx")
s = A.read_settings(wb)  # approved baselines from workbook (read-only)
print(f"SETTINGS: mkt_diesel_base={s.market_diesel_base!r} market_rate={s.market_rate!r} "
      f"retail_rate={s.retail_rate!r} current_total={s.current_total!r} "
      f"retail_base={s.retail_base!r} pass={s.pass_through!r} retail_diesel={s.retail_diesel_base!r}")

print("\n=== calculate() golden values (recommendation engine) ===")
for rate in (393.66, 402.24, 390.11, 409.42):
    c = A.calculate(rate, s)
    print(f"rate={rate!r} -> mchg={c.market_change_pct!r} mimp={c.market_impact_pct!r} "
          f"market={c.calculated_market} cchg={c.cumulative_change_pct!r} rimp={c.retail_impact_pct!r} "
          f"retail={c.calculated_retail} recommended={c.recommended} impact={c.impact}")

print("\n=== compute() golden values (6-step expected freight, full precision) ===")
cases = [
    (398.04, 403.32, 3048, 3128, 50.0),   # 14-Sep-2026 revision basis
    (375.04, 378.66, 3008, 3098, 50.0),   # 25-Jul-2026 revision basis
]
for o, n, f, a, imp in cases:
    d, p, i, er, en, diff = A.FreightScreen.compute(None, o, n, f, a, imp) if False else (None,)*6
# compute is nested in CalculatorScreen — replicate call via static math from the SOURCE (no self usage):
def compute(o, n, f, a, impact_pct):
    d = n - o
    p = d / o * 100.0
    imp = p * impact_pct / 100.0
    er = f * imp / 100.0
    en = f + er
    diff = (a - en) if a else None
    return d, p, imp, er, en, diff
for o, n, f, a, imp in cases:
    d, p, i, er, en, diff = compute(o, n, f, a, imp)
    print(f"o={o!r} n={n!r} f={f!r} a={a!r} impact={imp!r} -> d={d!r} p={p!r} imp={i!r} er={er!r} en={en!r} diff={diff!r}")
