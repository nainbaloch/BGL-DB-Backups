# Part 2: HalfCell/BuildHalves + SplitTable — TRIPS conditional + sirf data wale din
p = r'src\BGLFreightFuel\Services\Printing\FreightImpactPrintService.cs'
s = open(p, encoding='utf-8').read()

# BuildHalves: sirf data days, ek ya do halves
old = '''        private Table BuildHalves()
        {
            var daysInMonth = DateTime.DaysInMonth(_report.Year, _report.Month);
            var byDay = _report.Days.ToDictionary(d => d.Date.Day);

            var wrap = new Table { CellSpacing = F(12) };
            wrap.Columns.Add(new TableColumn { Width = new GridLength(1, GridUnitType.Star) });
            wrap.Columns.Add(new TableColumn { Width = new GridLength(1, GridUnitType.Star) });
            var group = new TableRowGroup();
            var row = new TableRow();
            row.Cells.Add(HalfCell(1, Math.Min(15, daysInMonth), byDay));
            row.Cells.Add(daysInMonth >= 16
                ? HalfCell(16, daysInMonth, byDay)
                : new TableCell { Padding = new Thickness(0) });
            group.Rows.Add(row);
            wrap.RowGroups.Add(group);
            return wrap;
        }'''
new = '''        private Table BuildHalves()
        {
            var daysInMonth = DateTime.DaysInMonth(_report.Year, _report.Month);
            var byDay = _report.Days.ToDictionary(d => d.Date.Day);

            // Sirf data wale din — khali din ki rows PDF me nahi (jitni entries utna print)
            var half1Has = Enumerable.Range(1, Math.Min(15, daysInMonth)).Any(byDay.ContainsKey);
            var half2Has = Enumerable.Range(16, Math.Max(0, daysInMonth - 15)).Any(byDay.ContainsKey);

            var wrap = new Table { CellSpacing = F(12) };
            var group = new TableRowGroup();
            var row = new TableRow();

            if (half1Has && half2Has)
            {
                wrap.Columns.Add(new TableColumn { Width = new GridLength(1, GridUnitType.Star) });
                wrap.Columns.Add(new TableColumn { Width = new GridLength(1, GridUnitType.Star) });
                row.Cells.Add(HalfCell(1, Math.Min(15, daysInMonth), byDay));
                row.Cells.Add(HalfCell(16, daysInMonth, byDay));
            }
            else if (half1Has)
            {
                wrap.Columns.Add(new TableColumn { Width = new GridLength(1, GridUnitType.Star) });
                row.Cells.Add(HalfCell(1, Math.Min(15, daysInMonth), byDay));
            }
            else if (half2Has)
            {
                wrap.Columns.Add(new TableColumn { Width = new GridLength(1, GridUnitType.Star) });
                row.Cells.Add(HalfCell(16, daysInMonth, byDay));
            }
            else
            {
                wrap.Columns.Add(new TableColumn { Width = new GridLength(1, GridUnitType.Star) });
                row.Cells.Add(new TableCell { Padding = new Thickness(0) });
            }

            group.Rows.Add(row);
            wrap.RowGroups.Add(group);
            return wrap;
        }'''
assert old in s, 'buildhalves missing'
s = s.replace(old, new, 1)

# HalfCell: data days only + TRIPS conditional
old = '''        private TableCell HalfCell(int from, int to, Dictionary<int, FreightImpactDay> byDay)
        {
            var cell = new TableCell { Padding = new Thickness(0) };
            cell.Blocks.Add(new Paragraph(new Run($"DAYS {from}–{to}"))
            {
                FontSize = F(19), FontWeight = FontWeights.Bold, Margin = new Thickness(0, 0, 0, F(5)), TextAlignment = TextAlignment.Center,
            });

            var heads = new[] { "DATE", "TRIPS", "TON", "SELL / T", "ACTUAL (Rs)", "EXPECTED / T", "EXPECTED (Rs)", "DIFF. (Rs)" };
            var weights = new[] { 8.0, 8, 8, 10, 17, 13, 19, 17 };'''
new = '''        private TableCell HalfCell(int from, int to, Dictionary<int, FreightImpactDay> byDay)
        {
            var cell = new TableCell { Padding = new Thickness(0) };

            // Sirf data wale din (jitni entries utni rows)
            var present = Enumerable.Range(from, to - from + 1).Where(byDay.ContainsKey).ToList();
            var heading = present.Count > 0 ? $"DAYS {present[0]}–{present[present.Count - 1]}" : "DAYS";
            cell.Blocks.Add(new Paragraph(new Run(heading))
            {
                FontSize = F(19), FontWeight = FontWeights.Bold, Margin = new Thickness(0, 0, 0, F(5)), TextAlignment = TextAlignment.Center,
            });

            var headsAll = new[] { "DATE", "TRIPS", "TON", "SELL / T", "ACTUAL (Rs)", "EXPECTED / T", "EXPECTED (Rs)", "DIFF. (Rs)" };
            var weightsAll = new[] { 8.0, 8, 8, 10, 17, 13, 19, 17 };
            var skipTrips = _trips ? -1 : 1; // TRIPS index 1 — toggle off par hata do
            var heads = headsAll.Where((_, i) => i != skipTrips).ToArray();
            var weights = weightsAll.Where((_, i) => i != skipTrips).ToArray();'''
assert old in s, 'halfcell head missing'
s = s.replace(old, new, 1)

old = '''            for (var day = from; day <= to; day++)
            {
                var zebra = (day - from) % 2 == 1 ? EvenRow : (Color?)null;
                var r = new TableRow();
                if (!byDay.TryGetValue(day, out var d))
                {
                    r.Cells.Add(Cell(day.ToString(Inv), 13, TextAlignment.Left, bold: true, fg: DateBlue, bg: zebra));
                    for (var i = 1; i < heads.Length; i++) r.Cells.Add(Cell(string.Empty, 12, TextAlignment.Right, bg: zebra));
                    rows.Rows.Add(r);
                    continue;
                }

                r.Cells.Add(Cell(day.ToString(Inv), 13, TextAlignment.Left, bold: true, fg: DateBlue, bg: zebra));
                r.Cells.Add(Cell(d.Trips.ToString(Inv), 12, TextAlignment.Right, bg: zebra));
                r.Cells.Add(Cell(N0(d.Tons), 12, TextAlignment.Right, bg: zebra));'''
new = '''            foreach (var day in present)
            {
                var zebra = present.IndexOf(day) % 2 == 1 ? EvenRow : (Color?)null;
                var r = new TableRow();
                byDay.TryGetValue(day, out var d);

                r.Cells.Add(Cell(day.ToString(Inv), 13, TextAlignment.Left, bold: true, fg: DateBlue, bg: zebra));
                if (_trips) r.Cells.Add(Cell(d.Trips.ToString(Inv), 12, TextAlignment.Right, bg: zebra));
                r.Cells.Add(Cell(N0(d.Tons), 12, TextAlignment.Right, bg: zebra));'''
assert old in s, 'halfcell rows missing'
s = s.replace(old, new, 1)

# SplitTable: TRIPS conditional + data days only
old = '''            // DATE, TRIPS, TON, HSD | (ACTUAL, EXPECTED/T, EXPECTED, DIFF) x 3
            var weights = new List<double> { 4.2, 4.2, 4.6, 5.6 };
            for (var g = 0; g < 3; g++)
            {
                weights.AddRange(new[] { 7.6, 6.4, 7.6, 6.2 });
            }'''
new = '''            // DATE, (TRIPS), TON, HSD | (ACTUAL, EXPECTED/T, EXPECTED, DIFF) x 3
            var baseCols = _trips ? new List<double> { 4.2, 4.2, 4.6, 5.6 } : new List<double> { 4.2, 4.6, 5.6 };
            var weights = new List<double>(baseCols);
            for (var g = 0; g < 3; g++)
            {
                weights.AddRange(new[] { 7.6, 6.4, 7.6, 6.2 });
            }'''
assert old in s, 'split weights missing'
s = s.replace(old, new, 1)

old = '''            var groupRow = new TableRow();
            groupRow.Cells.Add(Cell(string.Empty, 11, TextAlignment.Center, bold: true, fg: Colors.White, bg: Ink, span: 4, padV: 3.5));
            groupRow.Cells.Add(Cell("MARKET FREIGHT  (base Rs 3,128)", 12, TextAlignment.Center, bold: true, fg: Colors.White, bg: ThBackground, span: 4, padV: 3.5));'''
new = '''            var leadSpan = _trips ? 4 : 3;
            var groupRow = new TableRow();
            groupRow.Cells.Add(Cell(string.Empty, 11, TextAlignment.Center, bold: true, fg: Colors.White, bg: Ink, span: leadSpan, padV: 3.5));
            groupRow.Cells.Add(Cell("MARKET FREIGHT  (base Rs 3,128)", 12, TextAlignment.Center, bold: true, fg: Colors.White, bg: ThBackground, span: 4, padV: 3.5));'''
assert old in s, 'split grouprow missing'
s = s.replace(old, new, 1)

old = '''            var heads = new[]
            {
                "DATE", "TRIPS", "TON", "HSD Rs/L",
                "ACTUAL (Rs)", "EXPECTED / T", "EXPECTED (Rs)", "DIFF. (Rs)",
                "ACTUAL (Rs)", "EXPECTED / T", "EXPECTED (Rs)", "DIFF. (Rs)",
                "ACTUAL (Rs)", "EXPECTED / T", "EXPECTED (Rs)", "DIFF. (Rs)",
            };'''
new = '''            var headsAll = new List<string> { "DATE", "TRIPS", "TON", "HSD Rs/L" };
            if (!_trips) headsAll.RemoveAt(1);
            var heads = headsAll
                .Concat(Enumerable.Repeat(new[] { "ACTUAL (Rs)", "EXPECTED / T", "EXPECTED (Rs)", "DIFF. (Rs)" }, 3).SelectMany(x => x))
                .ToArray();'''
assert old in s, 'split heads missing'
s = s.replace(old, new, 1)

old = '''            for (var day = 1; day <= daysInMonth; day++)
            {
                var zebra = day % 2 == 0 ? EvenRow : (Color?)null;
                var r = new TableRow();
                r.Cells.Add(Cell(day.ToString(Inv), 11.5, TextAlignment.Left, bold: true, fg: DateBlue, bg: zebra, padV: 3.2));

                if (!byDay.TryGetValue(day, out var d))
                {
                    for (var i = 1; i < heads.Length; i++) r.Cells.Add(Cell(string.Empty, 11, TextAlignment.Right, bg: zebra, padV: 3.2));
                    rows.Rows.Add(r);
                    continue;
                }

                r.Cells.Add(Cell(d.Trips.ToString(Inv), 11, TextAlignment.Right, bg: zebra, padV: 3.2));
                r.Cells.Add(Cell(N0(d.Tons), 11, TextAlignment.Right, bg: zebra, padV: 3.2));'''
new = '''            foreach (var day in byDay.Keys.OrderBy(k => k))
            {
                var zebra = day % 2 == 0 ? EvenRow : (Color?)null;
                var r = new TableRow();
                byDay.TryGetValue(day, out var d);
                r.Cells.Add(Cell(day.ToString(Inv), 11.5, TextAlignment.Left, bold: true, fg: DateBlue, bg: zebra, padV: 3.2));

                if (_trips) r.Cells.Add(Cell(d.Trips.ToString(Inv), 11, TextAlignment.Right, bg: zebra, padV: 3.2));
                r.Cells.Add(Cell(N0(d.Tons), 11, TextAlignment.Right, bg: zebra, padV: 3.2));'''
assert old in s, 'split rows missing'
s = s.replace(old, new, 1)

old = '''            var total = new TableRow();
            total.Cells.Add(Cell("TOTAL", 11.5, TextAlignment.Left, bold: true, bg: TotalBackground, padV: 4));
            total.Cells.Add(Cell(_report.Trips.ToString(Inv), 11, TextAlignment.Right, bold: true, bg: TotalBackground, padV: 4));
            total.Cells.Add(Cell(N0(_report.Tons), 11, TextAlignment.Right, bold: true, bg: TotalBackground, padV: 4));'''
new = '''            var total = new TableRow();
            total.Cells.Add(Cell("TOTAL", 11.5, TextAlignment.Left, bold: true, bg: TotalBackground, padV: 4));
            if (_trips) total.Cells.Add(Cell(_report.Trips.ToString(Inv), 11, TextAlignment.Right, bold: true, bg: TotalBackground, padV: 4));
            total.Cells.Add(Cell(N0(_report.Tons), 11, TextAlignment.Right, bold: true, bg: TotalBackground, padV: 4));'''
assert old in s, 'split total missing'
s = s.replace(old, new, 1)

open(p, 'w', encoding='utf-8').write(s)
print('part2 OK')

# VM: ShowTrips property + print calls + EntryTripsEnabled hatao (tick ab PDF ka toggle hai)
p2 = r'src\BGLFreightFuel\ViewModels\FreightImpactViewModel.cs'
v = open(p2, encoding='utf-8').read()

old = '''    // Trips optional hai — tick on hone par hi trips field active/save hoti hai
    [ObservableProperty] private bool _entryTripsEnabled;
    // Edit mode: saved entry ke Edit par form bharta hai, Save ki jagah Update'''
new = '''    // Trips PDF me tabhi dikhti hain jab ye tick ho (trips data phir bhi save hota hai)
    [ObservableProperty] private bool _showTrips;

    partial void OnShowTripsChanged(bool value) => RefreshPreview();

    // Edit mode: saved entry ke Edit par form bharta hai, Save ki jagah Update'''
assert old in v, 'trips enabled block missing'
v = v.replace(old, new, 1)

old = '''        var trips = EntryTripsEnabled ? ParseNumF(EntryTrips) : null;
        if (EntryTripsEnabled && trips is null)
        {
            EntryError = "Trips tick hai to valid number likhein (ya tick hata dein).";
            return;
        }
        IsBusy = true;'''
new = '''        var trips = ParseNumF(EntryTrips);
        IsBusy = true;'''
assert old in v, 'trips gating missing'
v = v.replace(old, new, 1)

old = '''        EntryTripsEnabled = row.RawTrips.HasValue;
        EntryTrips = row.RawTrips.HasValue ? row.RawTrips.Value.ToString(CultureInfo.InvariantCulture) : "";
        EntryError = "";
        StatusMessage = $"{row.Date} ki entry edit ho rahi hai — badal kar Update Tonnage dabayein";'''
new = '''        EntryTrips = row.RawTrips.HasValue ? row.RawTrips.Value.ToString(CultureInfo.InvariantCulture) : "";
        EntryError = "";
        StatusMessage = $"{row.Date} ki entry edit ho rahi hai — badal kar Update Tonnage dabayein";'''
assert old in v, 'editentry trips enabled missing'
v = v.replace(old, new, 1)

old = '''        EntryTons = "";
        EntryTrips = "";
        EntryTripsEnabled = false;
        EntryError = "";
    }

    [RelayCommand]
    private async Task LoadSavedAsync()'''
new = '''        EntryTons = "";
        EntryTrips = "";
        EntryError = "";
    }

    [RelayCommand]
    private async Task LoadSavedAsync()'''
assert old in v, 'canceledit trips enabled missing'
v = v.replace(old, new, 1)

old = '''        PreviewDocument = Report is null ? null : _print.Build(Report, Layout, PageSize);'''
new = '''        PreviewDocument = Report is null ? null : _print.Build(Report, Layout, PageSize, ShowTrips);'''
assert old in v, 'refreshpreview missing'
v = v.replace(old, new, 1)

old = '''            var document = _print.Build(Report, Layout, PageSize);'''
new = '''            var document = _print.Build(Report, Layout, PageSize, ShowTrips);'''
assert old in v, 'printcore missing'
v = v.replace(old, new, 1)

open(p2, 'w', encoding='utf-8').write(v)
print('vm trips toggle OK')
