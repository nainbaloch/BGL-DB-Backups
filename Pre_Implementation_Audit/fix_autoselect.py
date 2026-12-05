# Menu open par latest month auto-select (taake bina Excel bhi report dikhe)
p = r'src\BGLFreightFuel\ViewModels\FreightImpactViewModel.cs'
v = open(p, encoding='utf-8').read()

old = '''        var target = selectDate.HasValue
            ? combined.FirstOrDefault(m => m.Year == selectDate.Value.Year && m.Month == selectDate.Value.Month)
            : null;
        if (target is not null && (SelectedMonth?.Year != target.Year || SelectedMonth?.Month != target.Month))'''
new = '''        var target = selectDate.HasValue
            ? combined.FirstOrDefault(m => m.Year == selectDate.Value.Year && m.Month == selectDate.Value.Month)
            : null;
        // Pehli dafa (koi selection nahi) sab se naya mahina khud select — report foran dikhe
        if (target is null && SelectedMonth is null && combined.Count > 0)
        {
            target = combined.OrderByDescending(m => (m.Year, m.Month)).First();
        }
        if (target is not null && (SelectedMonth?.Year != target.Year || SelectedMonth?.Month != target.Month))'''
assert old in v, 'target pattern missing'
v = v.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(v)
print('auto-select OK')
