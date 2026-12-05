# Test update: naya print behavior — sirf data days + showTrips toggle test
p = r'tests\BGLFreightFuel.Tests\FreightImpactTests.cs'
s = open(p, encoding='utf-8').read()

old = '''        text.Should().Contain("FREIGHT RATE PERIOD SUMMARY");
        text.Should().Contain("DAYS 1–15");
        text.Should().Contain("DAYS 16–31");'''
new = '''        text.Should().Contain("FREIGHT RATE PERIOD SUMMARY");
        // Sirf data wale din: sample me 3 din hain, isliye heading DAYS 1–3 — khali 16–31 nahi
        text.Should().Contain("DAYS 1–3");
        text.Should().NotContain("DAYS 16");'''
assert old in s, 'test days pattern missing'
s = s.replace(old, new, 1)

# Naya test: showTrips false par trips kahin nahi
anchor = '''    [Fact]
    public void Print_A3_Document_Uses_Template_A3_Size()'''
newtest = '''    [Fact]
    public void Print_Hides_Trips_When_Toggle_Off()
    {
        var report = BuildSampleReport(out _);

        var doc = new FreightImpactPrintService().Build(report, FreightImpactLayout.Combined, FreightImpactPageSize.A4Landscape, showTrips: false);

        var text = FlattenText(doc);
        text.Should().NotContain("TOTAL TRIPS");
        text.Should().NotContain("TRIPS");
        text.Should().NotContain("5 Trips");
        text.Should().Contain("MONTHLY TOTAL:  190 MT");
        // Baki sab mehfooz rahe
        text.Should().Contain("TOTAL TONNAGE (MT)");
        text.Should().Contain("TOTAL DIFFERENCE (Rs)");
    }

    [Fact]
    public void Print_A3_Document_Uses_Template_A3_Size()'''
assert anchor in s, 'a3 test anchor missing'
s = s.replace(anchor, newtest, 1)

open(p, 'w', encoding='utf-8').write(s)
print('tests updated OK')
