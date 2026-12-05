# Print service: showTrips toggle + sirf data wale din (khali rows nahi)
p = r'src\BGLFreightFuel\Services\Printing\FreightImpactPrintService.cs'
s = open(p, encoding='utf-8').read()

# 1) Interface + Build with showTrips
old = '''    /// <summary>Approved Daywise PDF look ka FlowDocument — screen preview aur print dono isi se.</summary>
    FlowDocument Build(FreightImpactReport report, FreightImpactLayout layout, FreightImpactPageSize pageSize);'''
new = '''    /// <summary>Approved Daywise PDF look ka FlowDocument — screen preview aur print dono isi se.
    /// showTrips = false ho to PDF me TRIPS column/card nahi aata (trips optional display).</summary>
    FlowDocument Build(FreightImpactReport report, FreightImpactLayout layout, FreightImpactPageSize pageSize, bool showTrips = true);'''
assert old in s, 'iface build missing'
s = s.replace(old, new, 1)

old = '''    public FlowDocument Build(FreightImpactReport report, FreightImpactLayout layout, FreightImpactPageSize pageSize) =>
        new DocumentBuilder(report, layout, pageSize).Build();'''
new = '''    public FlowDocument Build(FreightImpactReport report, FreightImpactLayout layout, FreightImpactPageSize pageSize, bool showTrips = true) =>
        new DocumentBuilder(report, layout, pageSize, showTrips).Build();'''
assert old in s, 'build ctor missing'
s = s.replace(old, new, 1)

old = '''        public DocumentBuilder(FreightImpactReport report, FreightImpactLayout layout, FreightImpactPageSize pageSize)
        {
            _report = report;'''
new = '''        public DocumentBuilder(FreightImpactReport report, FreightImpactLayout layout, FreightImpactPageSize pageSize, bool showTrips)
        {
            _report = report;
            _trips = showTrips;'''
assert old in s, 'ctor missing'
s = s.replace(old, new, 1)

old = '''        private readonly FreightImpactReport _report;
        private readonly bool _split;'''
new = '''        private readonly FreightImpactReport _report;
        private readonly bool _split;
        private readonly bool _trips;'''
assert old in s, 'fields missing'
s = s.replace(old, new, 1)

# 2) TotalLine
old = '''        private string TotalLine() =>
            $"MONTHLY TOTAL:  {_report.Trips} Trips | {N0(_report.Tons)} MT | Actual Rs {N0(_report.ActualAmount)} | " +
            $"Expected Rs {N0(_report.ExpectedAmount)} | Difference Rs {Diff(_report.Difference)}";'''
new = '''        private string TotalLine() =>
            (_trips ? $"{_report.Trips} Trips | " : "") +
            $"MONTHLY TOTAL:  {N0(_report.Tons)} MT | Actual Rs {N0(_report.ActualAmount)} | " +
            $"Expected Rs {N0(_report.ExpectedAmount)} | Difference Rs {Diff(_report.Difference)}";'''
assert old in s, 'totalline missing'
s = s.replace(old, new, 1)

# 3) KPI cards
old = '''                items.Add(new Kpi("TRIPS / TONNAGE (MT)", $"{_report.Trips} / {N0(_report.Tons)}", null));'''
new = '''                items.Add(_trips
                    ? new Kpi("TRIPS / TONNAGE (MT)", $"{_report.Trips} / {N0(_report.Tons)}", null)
                    : new Kpi("TONNAGE (MT)", N0(_report.Tons), null));'''
assert old in s, 'kpi split missing'
s = s.replace(old, new, 1)

old = '''                items.Add(new Kpi("TOTAL TRIPS", _report.Trips.ToString(Inv), null));
                items.Add(new Kpi("TOTAL TONNAGE (MT)", N0(_report.Tons), null));'''
new = '''                if (_trips) items.Add(new Kpi("TOTAL TRIPS", _report.Trips.ToString(Inv), null));
                items.Add(new Kpi("TOTAL TONNAGE (MT)", N0(_report.Tons), null));'''
assert old in s, 'kpi combined missing'
s = s.replace(old, new, 1)

# 4) Period summary — TRIPS column conditional
old = '''            var heads = new[] { "DATE RANGE", "RATE / TON", "TRIPS", "TONNAGE", "ACTUAL FREIGHT", "EXPECTED FREIGHT", "DIFFERENCE" };'''
new = '''            var heads = _trips
                ? new[] { "DATE RANGE", "RATE / TON", "TRIPS", "TONNAGE", "ACTUAL FREIGHT", "EXPECTED FREIGHT", "DIFFERENCE" }
                : new[] { "DATE RANGE", "RATE / TON", "TONNAGE", "ACTUAL FREIGHT", "EXPECTED FREIGHT", "DIFFERENCE" };'''
assert old in s, 'period heads missing'
s = s.replace(old, new, 1)

old = '''        private TableRow SummaryRow(string first, bool total)
        {
            var values = new[]
            {
                first,
                total ? "—" : N0(_report.ActualRate),
                _report.Trips.ToString(Inv),
                N0(_report.Tons),
                N0(_report.ActualAmount),
                N0(_report.ExpectedAmount),
                Diff(_report.Difference),
            };

            var row = new TableRow();
            for (var i = 0; i < values.Length; i++)
            {
                var isDiff = i == 6;'''
new = '''        private TableRow SummaryRow(string first, bool total)
        {
            var values = new List<string> { first, total ? "—" : N0(_report.ActualRate) };
            if (_trips) values.Add(_report.Trips.ToString(Inv));
            values.AddRange(new[] { N0(_report.Tons), N0(_report.ActualAmount), N0(_report.ExpectedAmount), Diff(_report.Difference) });

            var row = new TableRow();
            for (var i = 0; i < values.Count; i++)
            {
                var isDiff = i == values.Count - 1;'''
assert old in s, 'summaryrow missing'
s = s.replace(old, new, 1)
# values[i] access after loop change
old = '''                row.Cells.Add(Cell(values[i], 12.5, i == 0 ? TextAlignment.Left : TextAlignment.Right,'''
new = '''                row.Cells.Add(Cell(values[i], 12.5, i == 0 ? TextAlignment.Left : TextAlignment.Right,'''
assert old in s  # unchanged reference still valid (values is List<string> now)
open(p, 'w', encoding='utf-8').write(s)
print('part1 OK')
