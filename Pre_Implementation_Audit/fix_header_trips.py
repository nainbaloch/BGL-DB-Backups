# PDF header fix: FlowDocument table me star+fixed mix left column collapse karta hai
p = r'src\BGLFreightFuel\Services\Printing\FreightImpactPrintService.cs'
s = open(p, encoding='utf-8').read()

old = '''            var header = new Table { CellSpacing = 0 };
            header.Columns.Add(new TableColumn { Width = new GridLength(1, GridUnitType.Star) });
            header.Columns.Add(new TableColumn { Width = new GridLength(F(420)) });'''
new = '''            var header = new Table { CellSpacing = 0 };
            // NOTE: FlowDocument table me star+fixed mix header ke left column ko collapse karta tha
            // (letterhead text vertical ho jata tha) — dono fixed pixel rakhein.
            var headerLeft = _width - 2 * F(53) - F(420); // PagePadding (L+R) ke baad content width
            header.Columns.Add(new TableColumn { Width = new GridLength(headerLeft) });
            header.Columns.Add(new TableColumn { Width = new GridLength(F(420)) });'''
assert old in s, 'header columns pattern missing'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('header fix OK')

# VM: trips checkbox (tick) — off default, on par hi trips save hoti hai
p2 = r'src\BGLFreightFuel\ViewModels\FreightImpactViewModel.cs'
v = open(p2, encoding='utf-8').read()

old2 = '''    [ObservableProperty] private string _entryTrips = "";
    [ObservableProperty] private string _entryError = "";'''
new2 = '''    [ObservableProperty] private string _entryTrips = "";
    [ObservableProperty] private string _entryError = "";
    // Trips optional hai — tick on hone par hi trips field active/save hoti hai
    [ObservableProperty] private bool _entryTripsEnabled;'''
assert old2 in v, 'entry fields missing'
v = v.replace(old2, new2, 1)

old3 = '''        var trips = ParseNumF(EntryTrips);
        IsBusy = true;'''
new3 = '''        var trips = EntryTripsEnabled ? ParseNumF(EntryTrips) : null;
        if (EntryTripsEnabled && trips is null)
        {
            EntryError = "Trips tick hai to valid number likhein (ya tick hata dein).";
            return;
        }
        IsBusy = true;'''
assert old3 in v, 'trips parse missing'
v = v.replace(old3, new3, 1)

old4 = '''    [RelayCommand]
    private async Task LoadSavedAsync()'''
new4 = '''    partial void OnEntryTripsEnabledChanged(bool value)
    {
        if (!value) EntryTrips = "";
    }

    [RelayCommand]
    private async Task LoadSavedAsync()'''
assert old4 in v, 'loadsaved anchor missing'
v = v.replace(old4, new4, 1)

open(p2, 'w', encoding='utf-8').write(v)
print('vm trips tick OK')
