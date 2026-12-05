p = r'src\BGLFreightFuel\Services\FreightImpact\FreightImpactService.cs'
s = open(p, encoding='utf-8').read()

# 1) Interface me Build wapis add karo (galati se hat gaya tha)
old1 = '''    /// <summary>Manual rozana entry save (upsert by date — ek date = ek entry).</summary>
    void SaveDayEntry(DateOnly date, double tons, int? trips);'''
new1 = '''    /// <summary>Ek mahine ki report — expected freight approved engine + database ke daily HSD rates se.</summary>
    FreightImpactReport Build(FreightImpactImport import, int year, int month);

    /// <summary>Manual rozana entry save (upsert by date — ek date = ek entry).</summary>
    void SaveDayEntry(DateOnly date, double tons, int? trips);'''
assert old1 in s, 'iface build missing'
s = s.replace(old1, new1, 1)

# 2) Class me Fail method wapis (meri new2 ne replace kar diya tha)
old2 = '''    public void SaveDayEntry(DateOnly date, double tons, int? trips)
    {'''
new2 = '''    private static FreightImpactImport Fail(string fileName, string error) =>
        new() { FileName = fileName, Error = error };

    public void SaveDayEntry(DateOnly date, double tons, int? trips)
    {'''
assert old2 in s, 'fail restore missing'
s = s.replace(old2, new2, 1)

open(p, 'w', encoding='utf-8').write(s)
print('Build + Fail restored')
