p = r'src\BGLFreightFuel\Services\Database\FreightAuditReader.cs'
s = open(p, encoding='utf-8').read()

# Chain-fill: NewRetail NULL ho (workbook me "-" tha) to pichli effective retail use ho
old = '''        var items = new List<FreightAuditItem>();
        double? previousTotal = null;
        foreach (var row in rows)
        {
            // Old combined freight = chain (previous revision ka total) — web f.old ka DB barabar.
            var basis = ResolveBasis(row);
            items.Add(new FreightAuditItem
            {
                Date = row.Date,
                OldFreight = previousTotal,
                NewFreight = row.NewFreight,
                NewMarket = row.NewMarket,
                NewRetail = row.NewRetail,
                Note = row.Note,
                Basis = basis,
            });
            previousTotal = row.NewFreight;
        }

        return items;'''
new = '''        var items = new List<FreightAuditItem>();
        double? previousTotal = null;
        double? lastEffectiveRetail = null;
        foreach (var row in rows)
        {
            // Old combined freight = chain (previous revision ka total) — web f.old ka DB barabar.
            var basis = ResolveBasis(row);

            // Retail chain: workbook me jab retail change NAHI hota to K column "-" hota hai
            // (DB me NULL) — us revision ki EFFECTIVE retail pichli wali hai. Edit form aur
            // Revision Review dono ke liye effective value chain-fill karte hain (workbook C jaisa).
            if (row.NewRetail is double nr && nr > 0)
            {
                lastEffectiveRetail = nr;
            }

            items.Add(new FreightAuditItem
            {
                Date = row.Date,
                OldFreight = previousTotal,
                NewFreight = row.NewFreight,
                NewMarket = row.NewMarket,
                NewRetail = lastEffectiveRetail,
                Note = row.Note,
                Basis = basis,
            });
            previousTotal = row.NewFreight;
        }

        return items;'''
assert old in s, 'pattern missing'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('retail chain fixed')
