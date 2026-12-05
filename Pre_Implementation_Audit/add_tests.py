p = r'tests\BGLFreightFuel.Tests\PsoSyncTests.cs'
s = open(p, encoding='utf-8').read()

anchor = '    private class FakeErrorLogPso : IErrorLogService'
tests = '''    [Fact]
    public void AddFreightRate_Inserts_With_Auto_Total_And_Rejects_Duplicate()
    {
        var writer = new CalculatorEntryWriter(_db, new FakeErrorLogPso());

        writer.AddFreightRate(new DateOnly(2026, 11, 2), 3200, 575, "new announcement");

        using var conn = _db.CreateConnection();
        conn.Open();
        using var cmd = conn.CreateCommand();
        cmd.CommandText = "SELECT new_market, new_retail, total_freight, source_sheet FROM freight_rates WHERE effective_date = '2026-11-02'";
        using var r = cmd.ExecuteReader();
        r.Read();
        r.GetDouble(0).Should().Be(3200);
        r.GetDouble(1).Should().Be(575);
        r.GetDouble(2).Should().Be(3775, "total = market + retail (workbook M column jaisa)");
        r.GetString(3).Should().Be("Manual");

        // duplicate reject — friendly message
        var act = () => writer.AddFreightRate(new DateOnly(2026, 11, 2), 3300, 575, "dupe");
        act.Should().Throw<InvalidOperationException>().WithMessage("*pehle se freight rate maujood*");
    }

    [Fact]
    public void UpdateFreightRate_Updates_And_Bumps_Version()
    {
        var writer = new CalculatorEntryWriter(_db, new FakeErrorLogPso());
        writer.AddFreightRate(new DateOnly(2026, 11, 2), 3200, 575, "first");

        writer.UpdateFreightRate(GetId("2026-11-02"), new DateOnly(2026, 11, 2), 3250, 580, "corrected");

        using var conn = _db.CreateConnection();
        conn.Open();
        using var cmd = conn.CreateCommand();
        cmd.CommandText = "SELECT new_market, new_retail, total_freight, version, remarks FROM freight_rates WHERE effective_date = '2026-11-02'";
        using var r = cmd.ExecuteReader();
        r.Read();
        r.GetDouble(0).Should().Be(3250);
        r.GetDouble(2).Should().Be(3830);
        r.GetInt64(3).Should().Be(2, "edit par version +1 (audit trail)");
        r.GetString(4).Should().Be("corrected");
    }

    private long GetId(string date)
    {
        using var conn = _db.CreateConnection();
        conn.Open();
        using var cmd = conn.CreateCommand();
        cmd.CommandText = "SELECT id FROM freight_rates WHERE effective_date = @d";
        cmd.Parameters.AddWithValue("@d", date);
        return (long)cmd.ExecuteScalar()!;
    }

''' + anchor
assert anchor in s, 'anchor missing'
s = s.replace(anchor, tests, 1)
open(p, 'w', encoding='utf-8').write(s)
print('tests added')
