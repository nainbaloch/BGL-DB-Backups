# Independent arithmetic verification of workbook formulas (no file writes)
def market(diesel, base_diesel=403.32, cur_market=3128, pt=0.5):
    pct = (diesel - base_diesel) / base_diesel
    return round(cur_market * (1 + pct * pt)), pct

def retail(diesel, base_retail=500, base_diesel=255.14, pt=0.5):
    pct = (diesel - base_diesel) / base_diesel
    return round(base_retail * (1 + pct * pt)), pct

cases = [
    ("2026-09-30", 402.24, 3124, 644, 3768),   # handover doc snapshot
    ("2026-10-22", 390.11, 3077, 632, 3709),   # last Daily Impact row
]
print("Date       | Diesel | Market calc (expect) | Retail calc (expect) | Combined (expect)")
for d, dl, em, er, ec in cases:
    m, mp = market(dl); r, rp = retail(dl)
    ok = "OK" if (m == em and r == er and m + r == ec) else "MISMATCH"
    print(f"{d} | {dl} | {m} ({em}) mpct={mp:+.6f} | {r} ({er}) rpct={rp:+.6f} | {m+r} ({ec}) -> {ok}")

# What the handover doc assumed: 255.14 as MARKET base -> what would it give?
m_wrong, _ = market(402.24, base_diesel=255.14)
print(f"\nIf Market used 255.14 base (handover's wrong assumption): 3128*(1+0.5*{(402.24-255.14)/255.14:.6f}) = {m_wrong}  (recorded was 3124 -> proves base is 403.32, not 255.14)")
