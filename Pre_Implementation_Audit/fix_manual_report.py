# Fix: manual tonnage entries ka report banta hi nahi tha (BuildCoreAsync import null par return karta tha).
# Ab: saved entries ke months bhi dropdown me, bina Excel report build, save par auto-refresh.
p = r'src\BGLFreightFuel\Services\FreightImpact\FreightImpactService.cs'
s = open(p, encoding='utf-8').read()

# 1) Interface me GetSavedMonths
old1 = '''    /// <summary>Saavi manual entries (date DESC).</summary>
    List<FreightImpactSavedEntry> GetSavedEntries();
}'''
new1 = '''    /// <summary>Saavi manual entries (date DESC).</summary>
    List<FreightImpactSavedEntry> GetSavedEntries();

    /// <summary>Manual entries jin mahino me hain (Excel se azad — bina import ke bhi month dropdown bharta hai).</summary>
    IReadOnlyList<FreightImpactMonth> GetSavedMonths();
}'''
assert old1 in s, 'iface GetSavedEntries missing'
s = s.replace(old1, new1, 1)

# 2) Impl: GetSavedMonths — GetSavedEntries ke baad
old2 = '''        return list;
    }'''
new2 = '''        return list;
    }

    public IReadOnlyList<FreightImpactMonth> GetSavedMonths() =>
        GetSavedEntries()
            .GroupBy(e => (e.Date.Year, e.Date.Month))
            .OrderBy(g => g.Key.Item1).ThenBy(g => g.Key.Item2)
            .Select(g => new FreightImpactMonth { Year = g.Key.Item1, Month = g.Key.Item2, RowCount = g.Count() })
            .ToList();'''
assert old2 in s, 'GetSavedEntries impl missing'
s = s.replace(old2, new2, 1)
open(p, 'w', encoding='utf-8').write(s)
print('service OK')

# 3) VM: build without import, month refresh on save, init on page load
p2 = r'src\BGLFreightFuel\ViewModels\FreightImpactViewModel.cs'
v = open(p2, encoding='utf-8').read()

old3 = '''        if (_populating || value is null || _import is null)
        {
            return;
        }'''
new3 = '''        if (_populating || value is null)
        {
            return;
        }'''
assert old3 in v, 'OnSelectedMonthChanged pattern missing'
v = v.replace(old3, new3, 1)

old4 = '''            var date = DateOnly.FromDateTime(EntryDate.Value);
            await Task.Run(() => _service.SaveDayEntry(date, tons.Value, trips.HasValue ? (int?)Convert.ToInt32(trips.Value) : null));
            EntryTons = "";
            EntryTrips = "";
            await LoadSavedAsync();
            StatusMessage = "Tonnage entry save ho gayi — report me shamil";'''
new4 = '''            var date = DateOnly.FromDateTime(EntryDate.Value);
            await Task.Run(() => _service.SaveDayEntry(date, tons.Value, trips.HasValue ? (int?)Convert.ToInt32(trips.Value) : null));
            EntryTons = "";
            EntryTrips = "";
            await LoadSavedAsync();
            await RefreshMonthsAsync(date);
            StatusMessage = $"{date:dd-MMM-yyyy} ki tonnage save ho gayi — neeche report me shamil";'''
assert old4 in v, 'SaveEntry body missing'
v = v.replace(old4, new4, 1)

old5 = '''    private async Task BuildCoreAsync()
    {
        var import = _import;
        var month = SelectedMonth;
        if (import is null || month is null)
        {
            return;
        }

        var report = await Task.Run(() => _service.Build(import, month.Year, month.Month));'''
new5 = '''    private async Task BuildCoreAsync()
    {
        var month = SelectedMonth;
        if (month is null)
        {
            return;
        }

        // Excel import ke bagair bhi build hoti hai — sirf manual entries (DB) se report.
        var import = _import ?? new FreightImpactImport { FileName = "Manual entries" };
        var report = await Task.Run(() => _service.Build(import, month.Year, month.Month));'''
assert old5 in v, 'BuildCore pattern missing'
v = v.replace(old5, new5, 1)

old6 = '''    private void RefreshPreview()
    {'''
new6 = '''    /// <summary>
    /// Month dropdown = Excel import ke mahine + manual entries ke mahine (dedupe).
    /// selectDate diya ho to us mahina select karta hai (jo rebuild trigger karta hai),
    /// warna agar pehle se koi month select hai to wahi rebuild.
    /// </summary>
    private async Task RefreshMonthsAsync(DateOnly? selectDate)
    {
        var importMonths = _import is null
            ? Array.Empty<FreightImpactMonth>()
            : _service.GetMonths(_import);
        var savedMonths = await Task.Run(() => _service.GetSavedMonths());
        var combined = importMonths
            .Concat(savedMonths.Where(sm => !importMonths.Any(im => im.Year == sm.Year && im.Month == sm.Month)))
            .OrderBy(m => m.Year).ThenBy(m => m.Month)
            .ToList();

        _populating = true;
        try
        {
            Months.Clear();
            foreach (var m in combined) Months.Add(m);
        }
        finally
        {
            _populating = false;
        }

        var target = selectDate.HasValue
            ? combined.FirstOrDefault(m => m.Year == selectDate.Value.Year && m.Month == selectDate.Value.Month)
            : null;
        if (target is not null && (SelectedMonth?.Year != target.Year || SelectedMonth?.Month != target.Month))
        {
            SelectedMonth = target; // OnSelectedMonthChanged -> RebuildAsync
        }
        else
        {
            await RebuildAsync();
        }
    }

    /// <summary>Menu khulte hi saved entries + months load (bina Excel ke bhi report dikhe).</summary>
    public async Task InitializeAsync()
    {
        if (_initialized) return;
        _initialized = true;
        await LoadSavedAsync();
        await RefreshMonthsAsync(null);
    }

    private void RefreshPreview()
    {'''
assert old6 in v, 'RefreshPreview pattern missing'
v = v.replace(old6, new6, 1)

old7 = '''    private FreightImpactImport? _import;
    private bool _populating;'''
new7 = '''    private FreightImpactImport? _import;
    private bool _populating;
    private bool _initialized;'''
assert old7 in v, 'fields missing'
v = v.replace(old7, new7, 1)

# StatusMessage default bhi update (Excel lazmi ka misleading text)
v = v.replace(
    '"Excel file import karein (Truck #, Qty, TLA DateTime, Freight)"',
    '"Rozana tonnage Add Tonnage se likhein — ya Excel import karein (Truck #, Qty, TLA DateTime, Freight)"', 1)

open(p2, 'w', encoding='utf-8').write(v)
print('vm OK')
