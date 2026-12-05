# Saved Entries: Edit support — service UpdateDayEntry + VM edit state
p = r'src\BGLFreightFuel\Services\FreightImpact\FreightImpactService.cs'
s = open(p, encoding='utf-8').read()

# interface: UpdateDayEntry after SaveDayEntry declaration
old1 = '''    /// <summary>Manual rozana entry save (upsert by date — ek date = ek entry).</summary>
    void SaveDayEntry(DateOnly date, double tons, int? trips);
'''
new1 = '''    /// <summary>Manual rozana entry save (upsert by date — ek date = ek entry).</summary>
    void SaveDayEntry(DateOnly date, double tons, int? trips);

    /// <summary>Existing entry ko id se update karo (date bhi badal sakti hai).</summary>
    void UpdateDayEntry(long id, DateOnly date, double tons, int? trips);
'''
assert old1 in s, 'iface save missing'
s = s.replace(old1, new1, 1)

# impl: UpdateDayEntry SaveDayEntry impl ke baad (DeleteDayEntry se pehle)
old2 = '''    public void DeleteDayEntry(long id)'''
new2 = '''    public void UpdateDayEntry(long id, DateOnly date, double tons, int? trips)
    {
        var now = DateTime.UtcNow.ToString("O", CultureInfo.InvariantCulture);
        using var conn = _database.CreateConnection();
        conn.Open();

        // Doosri entry isi date par ho to date shift reject (khamoshi se merge nahi karte)
        using (var chk = conn.CreateCommand())
        {
            chk.CommandText = "SELECT id FROM freight_impact_days WHERE deleted_at IS NULL AND entry_date = @d";
            chk.Parameters.AddWithValue("@d", date.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture));
            if (chk.ExecuteScalar() is long other && other != id)
            {
                throw new InvalidOperationException("Is date par pehle se ek entry maujood hai — usay delete karein ya doosri date chunein.");
            }
        }

        using var cmd = conn.CreateCommand();
        cmd.CommandText = "UPDATE freight_impact_days SET entry_date = @d, tons = @t, trips = @tr, updated_at = @now, version = version + 1 WHERE id = @id";
        cmd.Parameters.AddWithValue("@d", date.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture));
        cmd.Parameters.AddWithValue("@t", tons);
        cmd.Parameters.AddWithValue("@tr", trips.HasValue ? trips.Value : DBNull.Value);
        cmd.Parameters.AddWithValue("@now", now);
        cmd.Parameters.AddWithValue("@id", id);
        cmd.ExecuteNonQuery();
    }

    public void DeleteDayEntry(long id)'''
assert old2 in s, 'delete impl missing'
s = s.replace(old2, new2, 1)
open(p, 'w', encoding='utf-8').write(s)
print('service update OK')

# VM: edit state + EditEntry command + SaveEntry dispatch
p2 = r'src\BGLFreightFuel\ViewModels\FreightImpactViewModel.cs'
v = open(p2, encoding='utf-8').read()

old3 = '''    public sealed class SavedEntryRowVm
    {
        public long Id { get; init; }
        public string Date { get; init; } = "";
        public string Tons { get; init; } = "";
        public string Trips { get; init; } = "—";
    }'''
new3 = '''    public sealed class SavedEntryRowVm
    {
        public long Id { get; init; }
        public string Date { get; init; } = "";
        public string Tons { get; init; } = "";
        public string Trips { get; init; } = "—";
        // Edit ke liye raw values (form me load hote hain)
        public DateOnly RawDate { get; init; }
        public double RawTons { get; init; }
        public int? RawTrips { get; init; }
    }'''
assert old3 in v, 'rowvm missing'
v = v.replace(old3, new3, 1)

old4 = '''    // Trips optional hai — tick on hone par hi trips field active/save hoti hai
    [ObservableProperty] private bool _entryTripsEnabled;'''
new4 = '''    // Trips optional hai — tick on hone par hi trips field active/save hoti hai
    [ObservableProperty] private bool _entryTripsEnabled;
    // Edit mode: saved entry ke Edit par form bharta hai, Save ki jagah Update
    [ObservableProperty]
    [NotifyPropertyChangedFor(nameof(IsEditing))]
    private long? _entryEditId;

    public bool IsEditing => EntryEditId.HasValue;

    [ObservableProperty] private string _entrySaveLabel = "Save Tonnage";

    partial void OnEntryEditIdChanged(long? value) => EntrySaveLabel = value.HasValue ? "Update Tonnage" : "Save Tonnage";'''
assert old4 in v, 'trips enabled missing'
v = v.replace(old4, new4, 1)

# LoadSavedAsync: raw values populate
old5 = '''                SavedEntries.Add(new SavedEntryRowVm
                {
                    Id = sv.Id,
                    Date = sv.Date.ToString("dd-MMM-yyyy", CultureInfo.InvariantCulture),
                    Tons = sv.Tons.ToString("N0", CultureInfo.InvariantCulture),
                    Trips = sv.Trips.HasValue ? sv.Trips.Value.ToString(CultureInfo.InvariantCulture) : "—",
                });'''
new5 = '''                SavedEntries.Add(new SavedEntryRowVm
                {
                    Id = sv.Id,
                    Date = sv.Date.ToString("dd-MMM-yyyy", CultureInfo.InvariantCulture),
                    Tons = sv.Tons.ToString("N0", CultureInfo.InvariantCulture),
                    Trips = sv.Trips.HasValue ? sv.Trips.Value.ToString(CultureInfo.InvariantCulture) : "—",
                    RawDate = sv.Date,
                    RawTons = sv.Tons,
                    RawTrips = sv.Trips,
                });'''
assert old5 in v, 'rows add missing'
v = v.replace(old5, new5, 1)

# SaveEntryAsync: edit mode branch
old6 = '''            var date = DateOnly.FromDateTime(EntryDate.Value);
            await Task.Run(() => _service.SaveDayEntry(date, tons.Value, trips.HasValue ? (int?)Convert.ToInt32(trips.Value) : null));
            EntryTons = "";
            EntryTrips = "";
            await LoadSavedAsync();
            await RefreshMonthsAsync(date);
            StatusMessage = $"{date:dd-MMM-yyyy} ki tonnage save ho gayi — neeche report me shamil";'''
new6 = '''            var date = DateOnly.FromDateTime(EntryDate.Value);
            var tripVal = trips.HasValue ? (int?)Convert.ToInt32(trips.Value) : null;
            if (EntryEditId.HasValue)
            {
                var editId = EntryEditId.Value;
                await Task.Run(() => _service.UpdateDayEntry(editId, date, tons.Value, tripVal));
                EntryEditId = null;
                EntryDate = null;
            }
            else
            {
                await Task.Run(() => _service.SaveDayEntry(date, tons.Value, tripVal));
            }
            EntryTons = "";
            EntryTrips = "";
            await LoadSavedAsync();
            await RefreshMonthsAsync(date);
            StatusMessage = EntryEditId.HasValue
                ? $"{date:dd-MMM-yyyy} ki entry update ho gayi"
                : $"{date:dd-MMM-yyyy} ki tonnage save ho gayi — neeche report me shamil";'''
assert old6 in v, 'save body missing'
v = v.replace(old6, new6, 1)

# EditEntry + CancelEdit commands — LoadSaved command se pehle
old7 = '''    [RelayCommand]
    private async Task LoadSavedAsync()'''
new7 = '''    [RelayCommand]
    private void EditEntry(SavedEntryRowVm row)
    {
        EntryEditId = row.Id;
        EntryDate = row.RawDate.ToDateTime(TimeOnly.MinValue);
        EntryTons = row.RawTons.ToString("0.##", CultureInfo.InvariantCulture);
        EntryTripsEnabled = row.RawTrips.HasValue;
        EntryTrips = row.RawTrips.HasValue ? row.RawTrips.Value.ToString(CultureInfo.InvariantCulture) : "";
        EntryError = "";
        StatusMessage = $"{row.Date} ki entry edit ho rahi hai — badal kar Update Tonnage dabayein";
    }

    [RelayCommand]
    private void CancelEdit()
    {
        EntryEditId = null;
        EntryDate = null;
        EntryTons = "";
        EntryTrips = "";
        EntryTripsEnabled = false;
        EntryError = "";
    }

    [RelayCommand]
    private async Task LoadSavedAsync()'''
assert old7 in v, 'loadsaved anchor2 missing'
v = v.replace(old7, new7, 1)

open(p2, 'w', encoding='utf-8').write(v)
print('vm edit OK')
