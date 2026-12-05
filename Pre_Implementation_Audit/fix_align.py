# Alignment fixes: saved-entries list widths fit card + PDF cell horizontal padding
p = r'src\BGLFreightFuel\Views\Pages\FreightImpactPage.xaml'
s = open(p, encoding='utf-8').read()

old = '''                        <ListView ItemsSource="{Binding SavedEntries}" BorderThickness="0" MaxHeight="180">
                            <ListView.View>
                                <GridView>
                                    <GridViewColumn Header="Date" DisplayMemberBinding="{Binding Date}" Width="92" />
                                    <GridViewColumn Header="Ton (MT)" DisplayMemberBinding="{Binding Tons}" Width="78" />
                                    <GridViewColumn Header="Trips" DisplayMemberBinding="{Binding Trips}" Width="52" />
                                    <GridViewColumn Header="" Width="92">'''
new = '''                        <ListView ItemsSource="{Binding SavedEntries}" BorderThickness="0" MaxHeight="180"
                                  ScrollViewer.HorizontalScrollBarVisibility="Disabled">
                            <ListView.View>
                                <GridView>
                                    <GridViewColumn Header="Date" DisplayMemberBinding="{Binding Date}" Width="88" />
                                    <GridViewColumn Header="Ton (MT)" DisplayMemberBinding="{Binding Tons}" Width="60" />
                                    <GridViewColumn Header="Trips" DisplayMemberBinding="{Binding Trips}" Width="42" />
                                    <GridViewColumn Header="" Width="96">'''
assert old in s, 'list columns missing'
s = s.replace(old, new, 1)
open(p, 'w', encoding='utf-8').write(s)
print('list widths OK')

p2 = r'src\BGLFreightFuel\Services\Printing\FreightImpactPrintService.cs'
v = open(p2, encoding='utf-8').read()
old2 = '''                Padding = new Thickness(F(5), F(padV), F(5), F(padV)),'''
new2 = '''                Padding = new Thickness(F(9), F(padV), F(9), F(padV)),'''
assert old2 in v, 'cell padding missing'
v = v.replace(old2, new2, 1)
open(p2, 'w', encoding='utf-8').write(v)
print('cell padding OK')
