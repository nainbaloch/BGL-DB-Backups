p = r'src\BGLFreightFuel\ViewModels\HistoryViewModels.cs'
s = open(p, encoding='utf-8').read()

# 1) New rates UPAR, old NEECHE — DESC ordering
old1 = '''            var snapshot = await Task.Run(() => _reader.Read());
            Rows.Clear();
            foreach (var f in snapshot.Freight)
            {'''
new1 = '''            var snapshot = await Task.Run(() => _reader.Read());
            Rows.Clear();
            // User directive: NEW freight rates UPAR, old neeche (newest-first)
            foreach (var f in snapshot.Freight.OrderByDescending(f => f.Date))
            {'''
assert old1 in s, 'loop anchor missing'
s = s.replace(old1, new1, 1)

# 2) Delete confirm popup — cross-check bilingual + rate details ke sath
old2 = '''        var confirm = System.Windows.MessageBox.Show(
            $"Delete this freight entry ({WtFmt.Iso(row.RowDate)})?",
            "BGL Freight & Fuel Monitoring System",
            System.Windows.MessageBoxButton.YesNo,
            System.Windows.MessageBoxImage.Warning);'''
new2 = '''        // Cross-check popup — Yes/No ke baghair delete nahi hota
        var confirm = System.Windows.MessageBox.Show(
            $"Kya aap waqai ye freight rate DELETE karna chahte hain?\n\n" +
            $"Date: {WtFmt.Iso(row.RowDate)}\n" +
            $"Market: {row.NewFreight} | Retail: Rs {row.RetailVal:N2}\n\n" +
            "Yes = Delete ho jayegi  |  No = Kuch nahi hoga",
            "Delete Confirm - Cross Check",
            System.Windows.MessageBoxButton.YesNo,
            System.Windows.MessageBoxImage.Warning);'''
assert old2 in s, 'confirm block missing'
s = s.replace(old2, new2, 1)

open(p, 'w', encoding='utf-8').write(s)
print('ordering + confirm fixed')
