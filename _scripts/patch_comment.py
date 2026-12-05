import io, sys
p = r"C:\Users\BGL Test T1\Downloads\BGL_Freight_Fuel_New_Integrated_App\BGL_Freight_Fuel_WPF\src\BGLFreightFuel\Services\Printing\FreightImpactPrintService.cs"
ent = chr(38) + "gt;"   # literal HTML entity that the source file contains
old = "Shortfall (Expected " + ent + " Actual) RED, excess GREEN."
new = "Shortfall (Actual " + chr(60) + " Expected) RED, excess received (Actual " + chr(62) + " Expected) GREEN."
with io.open(p, "r", encoding="utf-8", newline="") as f:
    s = f.read()
if old not in s:
    print("NOT FOUND"); sys.exit(1)
s = s.replace(old, new)
with io.open(p, "w", encoding="utf-8", newline="") as f:
    f.write(s)
print("PATCHED")
