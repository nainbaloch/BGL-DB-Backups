p = r'src\BGLFreightFuel\Services\Printing\DailyImpactPrintService.cs'
s = open(p, encoding='utf-8').read()

old = '''        var group = new TableRowGroup();
        group.Rows.Add(HeaderRow(heads));
        var snapshot = _auditReader.Read(50);

        for (var i = 0; i < snapshot.Freight.Count; i++)
        {
            var f = snapshot.Freight[i];
            var next = i + 1 < snapshot.Freight.Count ? snapshot.Freight[i + 1].Date : (DateOnly?)null;
            var rangeEnd = next is DateOnly n ? n.AddDays(-1) : DateOnly.FromDateTime(DateTime.Today);
            var range = $"{FreightAuditReader.Fmt(f.Date)} \u2192 {FreightAuditReader.Fmt(rangeEnd)}";

            var audit = AuditEngine.Build(f, 50);
            var hasBasis = f.Basis is not null;
            var expected = hasBasis ? WtPrintMoney(audit.ExpectedNewFreight ?? 0) : "\u2014";
            var diff = hasBasis ? WtPrintMoney(audit.ActualFreight - (audit.ExpectedNewFreight ?? 0)) : "\u2014";

            var row = new TableRow();
            row.Cells.Add(BodyCell(range, bold: false));
            row.Cells.Add(BodyCell(WtPrintMoney(f.NewFreight)));
            row.Cells.Add(BodyCell("\u2014"));
            row.Cells.Add(BodyCell("\u2014"));
            row.Cells.Add(BodyCell(WtPrintMoney(f.NewFreight)));
            row.Cells.Add(BodyCell(expected));
            row.Cells.Add(DiffCell(hasBasis ? audit.ActualFreight - (audit.ExpectedNewFreight ?? 0) : null, diff));
            group.Rows.Add(row);
        }

        var totalRow = new TableRow();
        totalRow.Cells.Add(TotalCell(heads.Length == 7 ? "TOTAL" : "\u0679\u0648\u0679\u0644", bold: true));
        for (var i = 1; i < 7; i++)
        {
            totalRow.Cells.Add(TotalCell(""));
        }

        group.Rows.Add(totalRow);
        table.RowGroups.Add(group);
        return table;'''

new = '''        var group = new TableRowGroup();
        group.Rows.Add(HeaderRow(heads));
        var snapshot = _auditReader.Read(50);

        // Pehle periods jama karo (weighted rate ke liye days chahiye)
        var periods = new List<(DateOnly Start, DateOnly End, double Total, bool HasBasis, double Expected, double Diff)>();
        for (var i = 0; i < snapshot.Freight.Count; i++)
        {
            var f = snapshot.Freight[i];
            var next = i + 1 < snapshot.Freight.Count ? snapshot.Freight[i + 1].Date : (DateOnly?)null;
            var rangeEnd = next is DateOnly n ? n.AddDays(-1) : DateOnly.FromDateTime(DateTime.Today);
            if (rangeEnd < f.Date) rangeEnd = f.Date;
            var audit = AuditEngine.Build(f, 50);
            var hasBasis = f.Basis is not null;
            periods.Add((f.Date, rangeEnd, f.NewFreight, hasBasis,
                audit.ExpectedNewFreight ?? 0, audit.ActualFreight - (audit.ExpectedNewFreight ?? 0)));
        }

        foreach (var p in periods)
        {
            var range = $"{FreightAuditReader.Fmt(p.Start)} \u2192 {FreightAuditReader.Fmt(p.End)}";
            var expected = p.HasBasis ? WtPrintMoney(p.Expected) : "\u2014";
            var diff = p.HasBasis ? WtPrintMoney(p.Diff) : "\u2014";

            var row = new TableRow();
            row.Cells.Add(BodyCell(range, bold: false));
            row.Cells.Add(BodyCell(WtPrintMoney(p.Total)));
            row.Cells.Add(BodyCell("\u2014"));
            row.Cells.Add(BodyCell("\u2014"));
            row.Cells.Add(BodyCell(WtPrintMoney(p.Total)));
            row.Cells.Add(BodyCell(expected));
            row.Cells.Add(DiffCell(p.HasBasis ? p.Diff : null, diff));
            group.Rows.Add(row);
        }

        // TOTAL row \u2014 weighted rate: har period ka rate us ke dinon se weighted
        // (lamba period zyada weight \u2014 workbook ke period coverage jaisa)
        double weightedSum = 0, daysSum = 0;
        foreach (var p in periods)
        {
            var days = (p.End - p.Start).Days + 1;
            weightedSum += p.Total * days;
            daysSum += days;
        }

        var weightedRate = daysSum > 0 ? weightedSum / daysSum : 0;
        var totalLabel = heads.Length == 7 ? "TOTAL (weighted rate)" : "\u0679\u0648\u0679\u0644 (weighted rate)";
        var totalRow = new TableRow();
        totalRow.Cells.Add(TotalCell(totalLabel, bold: true));
        totalRow.Cells.Add(TotalCell(WtPrintMoney(weightedRate)));
        for (var i = 2; i < 7; i++)
        {
            totalRow.Cells.Add(TotalCell(""));
        }

        group.Rows.Add(totalRow);
        table.RowGroups.Add(group);
        return table;'''

assert old in s, 'pattern missing'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('weighted rate added')
