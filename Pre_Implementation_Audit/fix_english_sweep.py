# Full-software English sweep: user-visible strings Roman Urdu -> English
import io

def patch(path, pairs):
    p = path
    s = io.open(p, encoding='utf-8').read()
    n = 0
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
            n += 1
        else:
            print('MISS:', p, '|', old[:60])
    io.open(p, 'w', encoding='utf-8').write(s)
    print(path, '->', n, '/', len(pairs), 'applied')

# 1) FreightImpactPage.xaml
patch(r'src\BGLFreightFuel\Views\Pages\FreightImpactPage.xaml', [
    ('Excel import karein — PDF jaisa daywise report banta hai, wahi print hota hai.',
     'Import an Excel file — a PDF-style daywise report is generated; the same gets printed.'),
    ('Optional — PDF me tabhi dikhti hain jab REPORT me \'Trips dikhao\' tick ho',
     'Optional — shows in the PDF only when "Show trips" is ticked in REPORT'),
    ('>Mahina<', '>Month<'),
    ('Trips dikhao (PDF me)', 'Show trips (in PDF)'),
    ('Market / Retail alag alag dikhao', 'Show Market / Retail separately'),
    ('>Kagaz<', '>Paper<'),
    ('Excel file import karein (Qty + Date zaroori, Truck # optional)',
     'Import Excel file (Qty + Date required, Truck # optional)'),
    ('ToolTip="Print karein"', 'ToolTip="Print"'),
    ('Tonnage add karein ya Excel import karein — yahan report ka preview aayega.',
     'Add tonnage or import an Excel file — the report preview appears here.'),
])

# 2) FreightImpactViewModel.cs
patch(r'src\BGLFreightFuel\ViewModels\FreightImpactViewModel.cs', [
    ('"Rozana tonnage Add Tonnage se likhein — ya Excel import karein (Truck #, Qty, TLA DateTime, Freight)"',
     '"Enter daily tonnage via Add Tonnage — or import an Excel file (Truck #, Qty, TLA DateTime, Freight)"'),
    ('"Koi file import nahi hui"', '"No file imported"'),
    ('EntryError = "Date zaroori hai.";', 'EntryError = "Date is required.";'),
    ('EntryError = "Ton (MT) valid positive number honi chahiye.";',
     'EntryError = "Ton (MT) must be a valid positive number.";'),
    ('? $"{date:dd-MMM-yyyy} ki entry update ho gayi"',
     '? $"{date:dd-MMM-yyyy} entry updated"'),
    (': $"{date:dd-MMM-yyyy} ki tonnage save ho gayi — neeche report me shamil";',
     ': $"{date:dd-MMM-yyyy} tonnage saved — included in the report below";'),
    ('EntryError = "Save fail hua: " + ex.Message;', 'EntryError = "Save failed: " + ex.Message;'),
    ('StatusMessage = $"{row.Date} ki entry edit ho rahi hai — badal kar Update Tonnage dabayein";',
     'StatusMessage = $"Editing {row.Date} entry — change the values and click Update Tonnage";'),
    ('StatusMessage = "Entry delete ho gayi";', 'StatusMessage = "Entry deleted";'),
    ('StatusMessage = "Delete fail hua — details error_log.txt me";',
     'StatusMessage = "Delete failed — details in error_log.txt";'),
    ('import.Error ?? "data nahi mila");', 'import.Error ?? "no data found");'),
    ('import.Error ?? "Data nahi mila.");', 'import.Error ?? "No data found.");'),
    ('StatusMessage = "Pehle Excel file import karein";', 'StatusMessage = "Import an Excel file first";'),
    ('? "Print cancel / PDF printer nahi mila"', '? "Print cancelled / PDF printer not found"'),
    ('? "PDF ke liye bhej diya — Windows ki Save As window me file ka naam dein"',
     '? "Sent to PDF — choose a file name in the Windows Save As dialog"'),
    (': "Print job bhej di gayi";', ': "Print job sent";'),
    ('din ka HSD rate database me nahi (Fuel / Diesel menu me PSO sync / import karein)',
     "days' HSD rates missing in database (use PSO sync / import in the Fuel / Diesel menu)"),
    ('$"{import.RowsRead} rows padhi — {import.Rows.Count} valid, {import.RowsSkipped} skip."',
     '$"{import.RowsRead} rows read — {import.Rows.Count} valid, {import.RowsSkipped} skipped."'),
    ('$"{months.Count} mahina(e) file me:', '$"{months.Count} month(s) in file:'),
    ('StatusMessage = "Working..."', 'StatusMessage = "Working..."'),
])

# 3) FreightImpactService.cs
patch(r'src\BGLFreightFuel\Services\FreightImpact\FreightImpactService.cs', [
    ('"Excel me Truck #, Qty, TLA DateTime (ya Date) aur Freight columns nahi mile."',
     '"Could not find Truck #, Qty, TLA DateTime (or Date) and Freight columns in the Excel file."'),
    ('"Excel file nahi khuli: " + ex.Message', '"Could not open the Excel file: " + ex.Message'),
    ('"Is date par pehle se ek entry maujood hai — usay delete karein ya doosri date chunein."',
     '"An entry already exists for this date — delete it first or choose another date."'),
    ('warnings.Add($"{skippedRows.Count} row(s) skip hui (truck / qty / date / freight galat ya khali) — Excel rows: {sample}" +',
     'warnings.Add($"{skippedRows.Count} row(s) skipped (truck / qty / date / freight invalid or empty) — Excel rows: {sample}" +'),
    ('warnings.Add($"{zeroQty} row(s) me Qty = 0 hai — ye include hain (trip count me aati hain), Excel me check kar lein.");',
     'warnings.Add($"{zeroQty} row(s) have Qty = 0 — these are included (they count in trip totals); please verify in Excel.");'),
    ('warnings.Add($"{duplicates} row(s) pichli kisi row jaisi bilkul same hain (truck, qty, date, freight) — remove nahi ki gayi; " +',
     'warnings.Add($"{duplicates} row(s) are exact duplicates of an earlier row (truck, qty, date, freight) — not removed; " +'),
    ('Error = rows.Count == 0 ? "Excel me ek bhi valid trip row nahi mili." : null,',
     'Error = rows.Count == 0 ? "No valid trip row found in the Excel file." : null,'),
])

# 4) HistoryViewModels.cs (Freight Rates + HSD pages)
patch(r'src\BGLFreightFuel\ViewModels\HistoryViewModels.cs', [
    ('FormError = "Effective date zaroori hai.";', 'FormError = "Effective date is required.";'),
    ('FormError = "Market aur Retail dono valid positive numbers honi chahiye.";',
     'FormError = "Market and Retail must both be valid positive numbers.";'),
    ('ShowSaveStatus("Entry update ho gayi ✓");', 'ShowSaveStatus("Entry updated ✓");'),
    ('ShowSaveStatus("Naya freight rate add ho gaya ✓");', 'ShowSaveStatus("New freight rate added ✓");'),
    ('FormError = "Save fail hua — details error_log.txt me";',
     'FormError = "Save failed — details in error_log.txt";'),
    ('"Kya aap waqai ye freight rate DELETE karna chahte hain?\\n\\n" +',
     '"Do you really want to DELETE this freight rate?\\n\\n" +'),
    ('"Yes = Delete ho jayegi  |  No = Kuch nahi hoga",',
     '"Yes = Delete it  |  No = Do nothing",'),
    ('ShowSaveStatus("Delete fail hua — details error_log.txt me");',
     'ShowSaveStatus("Delete failed — details in error_log.txt");'),
    (': "Data nahi hai — Dashboard se approved workbook import karein";',
     ': "No data — import the approved workbook from the Dashboard";'),
])

# 5) DailyImpact / DailyImpactExcel / RevisionReview / DateWise / Dashboard VMs
patch(r'src\BGLFreightFuel\ViewModels\DailyImpactViewModel.cs', [
    ('StatusMessage = "Database me HSD data nahi hai — Dashboard se approved workbook import karein";',
     'StatusMessage = "No HSD data in the database — import the approved workbook from the Dashboard";'),
    ('StatusMessage = $"{Rows.Count} din ka date-wise impact " +\n                        $"(window {report.WindowDays} — approved Automation Settings B19) — engine se live calculated";',
     'StatusMessage = $"Date-wise impact for {Rows.Count} days " +\n                        $"(window {report.WindowDays} — approved Automation Settings B19) — calculated live by the engine";'),
])
patch(r'src\BGLFreightFuel\ViewModels\DailyImpactExcelViewModel.cs', [
    ('StatusMessage = "Database me HSD data nahi hai — Dashboard se approved workbook import karein";',
     'StatusMessage = "No HSD data in the database — import the approved workbook from the Dashboard";'),
])
patch(r'src\BGLFreightFuel\ViewModels\RevisionReviewViewModel.cs', [
    ('StatusMessage = "Database me freight data nahi hai — Dashboard se approved workbook import karein";',
     'StatusMessage = "No freight data in the database — import the approved workbook from the Dashboard";'),
])
patch(r'src\BGLFreightFuel\ViewModels\DateWiseImpactViewModel.cs', [
    (': "Data nahi hai — Dashboard se approved workbook import karein";',
     ': "No data — import the approved workbook from the Dashboard";'),
    ('StatusMessage = "Load failed — details error_log.txt me";',
     'StatusMessage = "Load failed — details in error_log.txt";'),
])
patch(r'src\BGLFreightFuel\ViewModels\DashboardViewModel.cs', [
    (': "Database khali hai — approved workbook import karein";',
     ': "Database is empty — import the approved workbook from the Dashboard";'),
    ('StatusMessage = "Import failed — import_runs me status record hua";',
     'StatusMessage = "Import failed — status recorded in import_runs";'),
])

# 6) MainWindowViewModel menu descriptions
patch(r'src\BGLFreightFuel\ViewModels\MainWindowViewModel.cs', [
    ('Description = "Overall summary, current freight, HSD rate aur key indicators"',
     'Description = "Overall summary, current freight, HSD rate and key indicators"'),
    ('Description = "Market, Retail aur Total freight rates aur history"',
     'Description = "Market, Retail and Total freight rates and history"'),
    ('Description = "HSD rates, old/new diesel prices aur effective-date history"',
     'Description = "HSD rates, old/new diesel prices and effective-date history"'),
    ('Description = "Diesel rate ke daily impact sheet aur audit"',
     'Description = "Diesel rate daily impact sheet and audit"'),
    ('Description = "Report email format me prepare aur send karna"',
     'Description = "Prepare and send reports in the report email format"'),
    ('Description = "PSO HSD rate check aur scheduled automation"',
     'Description = "PSO HSD rate check and scheduled automation"'),
    ('Description = "Application data ka backup aur restore"',
     'Description = "Application data backup and restore"'),
])

# 7) DashboardPage.xaml + PlaceholderPage.xaml
patch(r'src\BGLFreightFuel\Views\Pages\DashboardPage.xaml', [
    ('Master workbook read-only import hoti hai (Freight, HSD Fuel, Daily Impact). Repeat import idempotent hai — duplicates nahi bante; anomalies flagged hote hain.',
     'The master workbook is imported read-only (Freight, HSD Fuel, Daily Impact). Repeat imports are idempotent — no duplicates are created; anomalies are flagged.'),
])
patch(r'src\BGLFreightFuel\Views\Pages\PlaceholderPage.xaml', [
    ('Ye module aane wale steps me functional hoga (calculator UI, reports, email, automation). Core services — database, importer aur calculation engine — already tested aur ready hain.',
     'This module will become functional in upcoming steps (calculator UI, reports, email, automation). Core services — database, importer and calculation engine — are already tested and ready.'),
])

print('DONE')
