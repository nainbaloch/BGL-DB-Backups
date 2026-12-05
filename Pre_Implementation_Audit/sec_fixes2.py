# Security fixes 2-5 (FIX 1 already applied)
import io

def patch(path, pairs):
    s = io.open(path, encoding='utf-8').read()
    for old, new in pairs:
        if new in s and old not in s:
            continue  # already applied
        assert old in s, path + ' MISSING:\n' + old[:120]
        s = s.replace(old, new, 1)
    io.open(path, 'w', encoding='utf-8').write(s)
    print('OK', path)

# ---------- FIX 2: DateWiseImpactViewModel CSV ----------
patch(r'src\BGLFreightFuel\ViewModels\DateWiseImpactViewModel.cs', [
    ('''                        WtFmt.Iso(f.Date), b.Label,''',
     '''                        WtFmt.Iso(f.Date), SanitizeTextCell(b.Label),'''),
    ('''                        (ap - ep).ToString(CultureInfo.InvariantCulture), AuditEngine.Classify(ap, ep), f.Note,''',
     '''                        (ap - ep).ToString(CultureInfo.InvariantCulture), AuditEngine.Classify(ap, ep), SanitizeTextCell(f.Note),'''),
    ('''                        f.NewFreight.ToString(CultureInfo.InvariantCulture), "", "", "Basis Pending", f.Note });''',
     '''                        f.NewFreight.ToString(CultureInfo.InvariantCulture), "", "", "Basis Pending", SanitizeTextCell(f.Note) });'''),
    ('''    private static bool NeedsQuote(string v) => v.Contains('"') || v.Contains(',') || v.Contains('\\n');''',
     '''    /// <summary>CSV formula injection guard (TEXT cells only): = + - @ tab CR se shuru hone par single-quote prefix.
    /// Numeric columns is helper se guzarte nahi — negative numbers normal rehte hain.</summary>
    internal static string SanitizeTextCell(string v)
    {
        if (string.IsNullOrEmpty(v)) return v;
        return v[0] is '=' or '+' or '-' or '@' or '\\t' or '\\r' ? "'" + v : v;
    }

    private static bool NeedsQuote(string v) => v.Contains('"') || v.Contains(',') || v.Contains('\\n');'''),
])

# ---------- FIX 3: App.xaml.cs double start ----------
patch(r'src\BGLFreightFuel\App.xaml.cs', [
    ('''        await _host.StartAsync();

        HookGlobalExceptionHandlers();

        // Migrations hosted services (PSO auto-sync) se PEHLE — warna sync ko tables nahi milenge.
        ApplyDatabaseMigrationsSafely();

        await _host.StartAsync();''',
     '''        HookGlobalExceptionHandlers();

        // Migrations hosted services (PSO auto-sync) se PEHLE — warna sync ko tables nahi milenge.
        // Security FIX: host sirf AIK dafa, migrations ke BAAD start hota hai (pehle double-start tha).
        ApplyDatabaseMigrationsSafely();

        await _host.StartAsync();'''),
])

# ---------- FIX 4: PsoScraper ----------
patch(r'src\BGLFreightFuel\Services\Pso\PsoScraper.cs', [
    ('''    public const string PsoUrl = "https://psopk.com/fuel-prices/pol/archives";''',
     '''    public const string PsoUrl = "https://psopk.com/fuel-prices/pol/archives";

    /// <summary>Security cap: is se bara download reject hota hai (DoS / memory guard).</summary>
    public const int MaxResponseBytes = 5 * 1024 * 1024;

    /// <summary>Security: downloaded HTML par har regex ka match timeout.</summary>
    public static readonly TimeSpan RegexTimeout = TimeSpan.FromMilliseconds(2000);'''),
    ('''    [GeneratedRegex(@"Effective\\s*From:\\s*([A-Za-z]{3,9}\\s+\\d{1,2},\\s+\\d{4}|\\d{1,2}-[A-Za-z]{3}-\\d{2,4})", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant)]''',
     '''    [GeneratedRegex(@"Effective\\s*From:\\s*([A-Za-z]{3,9}\\s+\\d{1,2},\\s+\\d{4}|\\d{1,2}-[A-Za-z]{3}-\\d{2,4})", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant, 2000)]'''),
    ('''    [GeneratedRegex(@"HI-CETANE\\s+DIESEL\\s+EURO\\s*5\\s*Rs\\.?\\s*([0-9]+(?:\\.[0-9]+)?)\\s*/?Ltr", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant | RegexOptions.Singleline)]''',
     '''    [GeneratedRegex(@"HI-CETANE\\s+DIESEL\\s+EURO\\s*5\\s*Rs\\.?\\s*([0-9]+(?:\\.[0-9]+)?)\\s*/?Ltr", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant | RegexOptions.Singleline, 2000)]'''),
    ('''        using var response = await Client.GetAsync(PsoUrl, cancellationToken);
        response.EnsureSuccessStatusCode();
        var html = await response.Content.ReadAsStringAsync(cancellationToken);
        return ExtractRates(html);''',
     '''        using var response = await Client.GetAsync(PsoUrl, cancellationToken);
        response.EnsureSuccessStatusCode();
        using var stream = await response.Content.ReadAsStreamAsync(cancellationToken);
        var html = await ReadCappedAsync(stream, cancellationToken);
        return ExtractRates(html);'''),
    ('''    /// <summary>HTML → parsed rates. Testable pure function — network se alag.</summary>''',
     '''    /// <summary>Security: response cap ke saath parhta hai — limit se bara ho to clear exception (error log handle karta hai).</summary>
    internal static async Task<string> ReadCappedAsync(Stream stream, CancellationToken cancellationToken)
    {
        var buffer = new MemoryStream();
        var chunk = new byte[81920];
        long total = 0;
        int n;
        while ((n = await stream.ReadAsync(chunk, cancellationToken)) > 0)
        {
            total += n;
            if (total > MaxResponseBytes)
            {
                throw new InvalidOperationException(
                    $"PSO response exceeds {MaxResponseBytes / (1024 * 1024)} MB limit ({total} bytes) — rejected");
            }

            buffer.Write(chunk, 0, n);
        }

        return Encoding.UTF8.GetString(buffer.ToArray());
    }

    /// <summary>HTML → parsed rates. Testable pure function — network se alag.</summary>'''),
    ('''        var noScripts = Regex.Replace(html, "<script[^>]*>.*?</script>|<style[^>]*>.*?</style>",
            " ", RegexOptions.IgnoreCase | RegexOptions.Singleline);
        var withBreaks = Regex.Replace(noScripts, "<[^>]+>", "\\n");
        var decoded = WebUtility.HtmlDecode(withBreaks);
        return Regex.Replace(decoded, "[ \\t\\r\\f]+", " ");''',
     '''        var noScripts = Regex.Replace(html, "<script[^>]*>.*?</script>|<style[^>]*>.*?</style>",
            " ", RegexOptions.IgnoreCase | RegexOptions.Singleline, RegexTimeout);
        var withBreaks = Regex.Replace(noScripts, "<[^>]+>", "\\n", RegexOptions.None, RegexTimeout);
        var decoded = WebUtility.HtmlDecode(withBreaks);
        return Regex.Replace(decoded, "[ \\t\\r\\f]+", " ", RegexOptions.None, RegexTimeout);'''),
    ('''        var cleaned = Regex.Replace(value.Trim(), @"\\s+", " ");''',
     '''        var cleaned = Regex.Replace(value.Trim(), @"\\s+", " ", RegexOptions.None, RegexTimeout);'''),
])

# ---------- FIX 5: DashboardReader ----------
patch(r'src\BGLFreightFuel\Services\Database\DashboardReader.cs', [
    ('''    private static long Count(SqliteConnection conn, string table)
    {''',
     '''    /// <summary>Security: sirf in tables par dynamic SQL allowed — koi aur naam ArgumentException deta hai.</summary>
    private static readonly HashSet<string> AllowedTables = new(StringComparer.Ordinal)
        { "freight_rates", "hsd_rates", "daily_impact" };

    private static long Count(SqliteConnection conn, string table)
    {
        if (!AllowedTables.Contains(table))
        {
            throw new ArgumentException($"Unexpected table name: {table}", nameof(table));
        }
'''),
    ('''    private static long Flagged(SqliteConnection conn, string table)
    {
        using var cmd = conn.CreateCommand();''',
     '''    private static long Flagged(SqliteConnection conn, string table)
    {
        if (!AllowedTables.Contains(table))
        {
            throw new ArgumentException($"Unexpected table name: {table}", nameof(table));
        }

        using var cmd = conn.CreateCommand();'''),
])
print('ALL PATCHES DONE')
