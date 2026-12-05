# Split toggle fix: manual entries (HSD expected available) par bhi split allowed
p = r'src\BGLFreightFuel\Services\FreightImpact\FreightImpactService.cs'
s = open(p, encoding='utf-8').read()

old = '''        // Market/Retail actual alag tabhi nikalta hai jab Excel ka Freight approved current total (3,703) hi ho —
        // warna split invent karna padta, jo hum nahi karte.
        var split = monthRows.Count > 0
            && monthRows.All(r => r.Freight > 0)
            && Math.Abs(settings.MarketRate + settings.RetailRate - settings.CurrentTotal) < 0.005
            && monthRows.All(r => Math.Abs(r.Freight - settings.CurrentTotal) < 0.005);'''
new = '''        // Market/Retail actual alag tabhi nikalta hai jab Excel ka Freight approved current total (3,703) hi ho —
        // warna split invent karna padta, jo hum nahi karte.
        // Manual entries: actual alag nahi hota, lekin EXPECTED (Market+Retail) engine se banta hai —
        // split preview allowed (actual columns "—" dikhate hain).
        var settingsSplitOk = Math.Abs(settings.MarketRate + settings.RetailRate - settings.CurrentTotal) < 0.005;
        var excelSplitOk = monthRows.Count > 0
            && monthRows.All(r => r.Freight > 0)
            && monthRows.All(r => Math.Abs(r.Freight - settings.CurrentTotal) < 0.005);
        var manualSplitOk = savedEntries.Any(sv =>
        {
            var h = hsdLookup(sv.Date);
            return h is double hv && hv > 0;
        });
        var split = settingsSplitOk && (excelSplitOk || manualSplitOk);'''
assert old in s, 'split pattern missing'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('split fix OK')
