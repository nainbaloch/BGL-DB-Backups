p = r'src\BGLFreightFuel\Services\FreightImpact\FreightImpactService.cs'
s = open(p, encoding='utf-8').read()

# 1) Interface me 3 naye methods
old1 = '''    /// <summary>Ek mahine ki report — expected freight approved engine + database ke daily HSD rates se.</summary>
    FreightImpactReport Build(FreightImpactImport import, int year, int month);
}'''
new1 = '''    /// <summary>Manual rozana entry save (upsert by date — ek date = ek entry).</summary>
    void SaveDayEntry(DateOnly date, double tons, int? trips);

    /// <summary>Manual entry soft-delete.</summary>
    void DeleteDayEntry(long id);

    /// <summary>Saavi manual entries (date DESC).</summary>
    List<FreightImpactSavedEntry> GetSavedEntries();
}'''
assert old1 in s, 'iface pattern missing'
s = s.replace(old1, new1, 1)

# 2) SavedEntry model use + implementations — Fail method se pehle
old2 = '''    private static FreightImpactImport Fail(string fileName, string error) =>
        new() { FileName = fileName, Error = error };'''
new2 = '''    public void SaveDayEntry(DateOnly date, double tons, int? trips)
    {
        var now = DateTime.UtcNow.ToString("O", CultureInfo.InvariantCulture);
        using var conn = _database.CreateConnection();
        conn.Open();
        using var tx = conn.BeginTransaction();

        // Upsert by date (unique index) — same date par dobara save = update
        using (var chk = conn.CreateCommand())
        {
            chk.Transaction = tx;
            chk.CommandText = "SELECT id FROM freight_impact_days WHERE deleted_at IS NULL AND entry_date = @d";
            chk.Parameters.AddWithValue("@d", date.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture));
            var result = chk.ExecuteScalar();

            if (result is long id)
            {
                using var upd = conn.CreateCommand();
                upd.Transaction = tx;
                upd.CommandText = "UPDATE freight_impact_days SET tons = @t, trips = @tr, updated_at = @now, version = version + 1 WHERE id = @id";
                upd.Parameters.AddWithValue("@t", tons);
                upd.Parameters.AddWithValue("@tr", trips.HasValue ? trips.Value : DBNull.Value);
                upd.Parameters.AddWithValue("@now", now);
                upd.Parameters.AddWithValue("@id", id);
                upd.ExecuteNonQuery();
                tx.Commit();
                return;
            }
        }

        using (var ins = conn.CreateCommand())
        {
            ins.Transaction = tx;
            ins.CommandText = "INSERT INTO freight_impact_days (entry_date, tons, trips, created_at, updated_at) VALUES (@d, @t, @tr, @now, @now)";
            ins.Parameters.AddWithValue("@d", date.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture));
            ins.Parameters.AddWithValue("@t", tons);
            ins.Parameters.AddWithValue("@tr", trips.HasValue ? trips.Value : DBNull.Value);
            ins.Parameters.AddWithValue("@now", now);
            ins.ExecuteNonQuery();
        }

        tx.Commit();
    }

    public void DeleteDayEntry(long id)
    {
        var now = DateTime.UtcNow.ToString("O", CultureInfo.InvariantCulture);
        using var conn = _database.CreateConnection();
        conn.Open();
        using var cmd = conn.CreateCommand();
        cmd.CommandText = "UPDATE freight_impact_days SET deleted_at = @now, updated_at = @now, version = version + 1 WHERE id = @id";
        cmd.Parameters.AddWithValue("@now", now);
        cmd.Parameters.AddWithValue("@id", id);
        cmd.ExecuteNonQuery();
    }

    public List<FreightImpactSavedEntry> GetSavedEntries()
    {
        var list = new List<FreightImpactSavedEntry>();
        using var conn = _database.CreateConnection();
        conn.Open();
        using var cmd = conn.CreateCommand();
        cmd.CommandText = "SELECT id, entry_date, tons, trips FROM freight_impact_days WHERE deleted_at IS NULL ORDER BY entry_date DESC";
        using var r = cmd.ExecuteReader();
        while (r.Read())
        {
            list.Add(new FreightImpactSavedEntry
            {
                Id = (long)r.GetValue(0),
                Date = DateOnly.Parse(r.GetValue(1).ToString() ?? ""),
                Tons = Convert.ToDouble(r.GetValue(2)),
                Trips = r.IsDBNull(3) ? null : Convert.ToInt32(r.GetValue(3)),
            });
        }
        return list;
    }'''
assert old2 in s, 'fail pattern missing'
s = s.replace(old2, new2, 1)

# 3) Build call: saved entries pass
old3 = 'return Build(import, year, month, d => byDate.TryGetValue(d, out var rate) ? rate : null);'
new3 = '''var saved = GetSavedEntries();
        return Build(import, year, month, d => byDate.TryGetValue(d, out var rate) ? rate : null, saved);'''
assert old3 in s, 'build call missing'
s = s.replace(old3, new3, 1)

# 4) internal Build: wrapper + savedEntries param
old4 = '''    internal FreightImpactReport Build(FreightImpactImport import, int year, int month, Func<DateOnly, double?> hsdLookup)
    {
        var settings = CalculationSettings.ApprovedDefaults;
        var monthRows = import.Rows.Where(r => r.Date.Year == year && r.Date.Month == month).ToList();'''
new4 = '''    internal FreightImpactReport Build(FreightImpactImport import, int year, int month, Func<DateOnly, double?> hsdLookup)
    {
        return Build(import, year, month, hsdLookup, GetSavedEntries());
    }

    internal FreightImpactReport Build(FreightImpactImport import, int year, int month, Func<DateOnly, double?> hsdLookup, List<FreightImpactSavedEntry> savedEntries)
    {
        var settings = CalculationSettings.ApprovedDefaults;
        var monthRows = import.Rows.Where(r => r.Date.Year == year && r.Date.Month == month).ToList();'''
assert old4 in s, 'build pattern missing'
s = s.replace(old4, new4, 1)

# 5) Manual entries merge — return se pehle
old5 = '''        return new FreightImpactReport { Year = year, Month = month, Days = days, SplitAvailable = split };
    }'''
new5 = '''        // Manual rozana entries (DB) — jin dates par Excel ka data nahi hai wo add karo
        // (Excel wali dates par Excel jeet — double count nahi hota)
        var excelDates = new HashSet<DateOnly>(days.Select(d => d.Date));
        foreach (var sv in savedEntries.OrderByDescending(e => e.Date))
        {
            if (excelDates.Contains(sv.Date)) continue;
            var era = EraRate(sv.Date);
            var tonsSv = sv.Tons;
            double? mkt = null, ret = null, mktExp = null, retExp = null;
            var hsd = hsdLookup(sv.Date);
            if (hsd is double h && h > 0)
            {
                var calc = _calculator.CalculateRecommendation(h, settings);
                mkt = calc.CalculatedMarketExact;
                ret = calc.CalculatedRetailExact;
                mktExp = RoundRupee(tonsSv * calc.CalculatedMarketExact);
                retExp = RoundRupee(tonsSv * calc.CalculatedRetailExact);
            }

            days.Add(new FreightImpactDay
            {
                Date = sv.Date,
                Trips = sv.Trips ?? 1,
                Tons = tonsSv,
                ActualAmount = tonsSv * (era > 0 ? era : 0),
                Hsd = hsd,
                MarketRate = mkt,
                RetailRate = ret,
                MarketExpected = mktExp,
                RetailExpected = retExp,
                MarketActual = null,
                RetailActual = null,
            });
        }

        days = days.OrderBy(d => d.Date).ToList();

        return new FreightImpactReport { Year = year, Month = month, Days = days, SplitAvailable = split };
    }'''
assert old5 in s, 'return pattern missing'
s = s.replace(old5, new5, 1)

# 6) SavedEntry model — FreightImpactModels.cs me add karo
p2 = r'src\BGLFreightFuel\Models\FreightImpactModels.cs'
s2 = open(p2, encoding='utf-8').read()
if 'FreightImpactSavedEntry' not in s2:
    s2 = s2.rstrip() + '''

/// <summary>Freight Impact ki manual rozana entry (DB freight_impact_days se).</summary>
public sealed class FreightImpactSavedEntry
{
    public long Id { get; init; }
    public DateOnly Date { get; init; }
    public double Tons { get; init; }
    public int? Trips { get; init; }
}
'''
    open(p2, 'w', encoding='utf-8').write(s2)
    print('model added')

open(p, 'w', encoding='utf-8').write(s)
print('service updated OK')
