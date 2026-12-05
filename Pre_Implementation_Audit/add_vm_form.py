p = r'src\BGLFreightFuel\ViewModels\FreightImpactViewModel.cs'
s = open(p, encoding='utf-8').read()

# 1) using Database (FreightImpactSavedEntry model ke liye — model BGLFreightFuel.Models me hai)
if 'using BGLFreightFuel.Models;' not in s:
    s = s.replace('using BGLFreightFuel.Services.Calculation;', 'using BGLFreightFuel.Models;\nusing BGLFreightFuel.Services.Calculation;', 1)

# 2) Form properties + saved entries list — _previewDocument field ke baad
anchor = '    [ObservableProperty] private FlowDocument? _previewDocument;'
add = anchor + '''

    // ----- Add Tonnage form (rozana entry) -----
    [ObservableProperty] private DateTime? _entryDate;
    [ObservableProperty] private string _entryTons = "";
    [ObservableProperty] private string _entryTrips = "";
    [ObservableProperty] private string _entryError = "";

    public ObservableCollection<SavedEntryRowVm> SavedEntries { get; } = new();

    public sealed class SavedEntryRowVm
    {
        public long Id { get; init; }
        public string Date { get; init; } = "";
        public string Tons { get; init; } = "";
        public string Trips { get; init; } = "—";
    }

    private static double? ParseNumF(string? text) =>
        double.TryParse((text ?? "").Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var v) ? v : null;

    [RelayCommand]
    private async Task SaveEntryAsync()
    {
        EntryError = "";
        if (EntryDate is null)
        {
            EntryError = "Date zaroori hai.";
            return;
        }
        var tons = ParseNumF(EntryTons);
        if (tons is null || tons <= 0)
        {
            EntryError = "Ton (MT) valid positive number honi chahiye.";
            return;
        }
        var trips = ParseNumF(EntryTrips);
        IsBusy = true;
        BusyMessage = "Saving tonnage entry...";
        try
        {
            var date = DateOnly.FromDateTime(EntryDate.Value);
            await Task.Run(() => _service.SaveDayEntry(date, tons.Value, trips.HasValue ? (int?)Convert.ToInt32(trips.Value) : null));
            EntryTons = "";
            EntryTrips = "";
            EntryError = "";
            await LoadAsync();
            StatusMessage = "Tonnage entry save ho gayi — report me shamil ✓";
        }
        catch (Exception ex)
        {
            _errorLog.Error("Freight Impact save entry", ex);
            EntryError = "Save fail hua: " + ex.Message;
        }
        finally
        {
            IsBusy = false;
        }
    }

    [RelayCommand]
    private async Task DeleteEntryAsync(SavedEntryRowVm row)
    {
        try
        {
            await Task.Run(() => _service.DeleteDayEntry(row.Id));
            await LoadAsync();
            StatusMessage = "Entry delete ho gayi";
        }
        catch (Exception ex)
        {
            _errorLog.Error("Freight Impact delete entry", ex);
            StatusMessage = "Delete fail hua — details error_log.txt me";
        }
    }'''
assert anchor in s, 'preview anchor missing'
s = s.replace(anchor, add, 1)

# 3) LoadAsync me saved entries bhi populate karo — StatusMessage set se pehle
old3 = '''        StatusMessage = $"{Rows.Count} din (approved 21-day window) — engine se live calculated, Excel Daily Impact sheet format";'''
new3 = '''        // Manual saved entries (DB) — list me dikhao (date DESC)
        SavedEntries.Clear();
        foreach (var sv in _service.GetSavedEntries().OrderByDescending(e => e.Date))
        {
            SavedEntries.Add(new SavedEntryRowVm
            {
                Id = sv.Id,
                Date = sv.Date.ToString("dd-MMM-yyyy", CultureInfo.InvariantCulture),
                Tons = sv.Tons.ToString("N0", CultureInfo.InvariantCulture),
                Trips = sv.Trips.HasValue ? sv.Trips.Value.ToString(CultureInfo.InvariantCulture) : "—",
            });
        }

        StatusMessage = $"{Rows.Count} din (approved 21-day window) — engine se live calculated, Excel Daily Impact sheet format";'''
assert old3 in s, 'status pattern missing'
s = s.replace(old3, new3, 1)

open(p, 'w', encoding='utf-8').write(s)
print('VM updated: form + saved entries')
