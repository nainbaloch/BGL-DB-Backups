p = r'src\BGLFreightFuel\Views\Pages\FreightHistoryPage.xaml'
s = open(p, encoding='utf-8').read()

anchor = '''                <TextBlock Text="{Binding StatusMessage}" FontSize="11.5"
                           Foreground="{StaticResource WtMuted}" Margin="0,3,0,14" />'''
addition = anchor + '''

                <!-- Add / Edit form card (inline toggle) -->
                <Border Style="{StaticResource WtCard}" Margin="0,0,0,14"
                        Visibility="{Binding IsFormOpen, Converter={StaticResource BoolToVisibility}}">
                    <StackPanel>
                        <DockPanel Margin="0,0,0,10">
                            <Button DockPanel.Dock="Right" Content="Cancel" Style="{StaticResource WtMiniBtn}"
                                    Command="{Binding CancelFormCommand}" />
                            <TextBlock Text="{Binding FormTitle}" FontSize="13" FontWeight="Bold"
                                       Foreground="{StaticResource WtNavy}" />
                        </DockPanel>
                        <UniformGrid Columns="4">
                            <StackPanel Margin="0,0,10,0">
                                <TextBlock Text="Effective date" Style="{StaticResource WtFormLabel}" />
                                <DatePicker SelectedDate="{Binding FormDate}" Style="{StaticResource WtDatePicker}" />
                            </StackPanel>
                            <StackPanel Margin="0,0,10,0">
                                <TextBlock Text="Market / Local Freight (Rs/T)" Style="{StaticResource WtFormLabel}" />
                                <TextBox Text="{Binding FormMarket, UpdateSourceTrigger=PropertyChanged}" Style="{StaticResource WtInput}" />
                            </StackPanel>
                            <StackPanel Margin="0,0,10,0">
                                <TextBlock Text="Retail Freight (Rs/T)" Style="{StaticResource WtFormLabel}" />
                                <TextBox Text="{Binding FormRetail, UpdateSourceTrigger=PropertyChanged}" Style="{StaticResource WtInput}" />
                            </StackPanel>
                            <StackPanel>
                                <TextBlock Text="Total (auto: Market + Retail)" Style="{StaticResource WtFormLabel}" />
                                <TextBlock Text="{Binding FormTotalDisplay}" FontSize="14" FontWeight="Bold"
                                           FontFamily="{StaticResource WtMono}" Foreground="{StaticResource WtGreen}"
                                           VerticalAlignment="Center" />
                            </StackPanel>
                        </UniformGrid>
                        <TextBlock Text="Remarks / Note (optional - announcement text)"
                                   Style="{StaticResource WtFormLabel}" Margin="0,10,0,4" />
                        <TextBox Text="{Binding FormRemarks, UpdateSourceTrigger=PropertyChanged}" Style="{StaticResource WtInput}" />
                        <TextBlock Text="{Binding FormError}" FontSize="12" FontWeight="SemiBold"
                                   Foreground="{StaticResource WtRed}" Margin="0,8,0,0"
                                   Style="{StaticResource HideWhenEmpty}" />
                        <Button Content="Save Rate" Style="{StaticResource WtBtnPrimary}"
                                Command="{Binding SaveFormCommand}" HorizontalAlignment="Left" Margin="0,12,0,0" />
                    </StackPanel>
                </Border>'''
assert anchor in s, 'status anchor missing'
s = s.replace(anchor, addition, 1)

anchor2 = '''            <StackPanel MaxWidth="1200" HorizontalAlignment="Stretch">
                <TextBlock Text="Freight rate history" Style="{StaticResource WtPageTitle}" />
                <TextBlock Style="{StaticResource WtPageSub}"
                           Text="Date-wise actual rate supplied by management, plus anything saved from the Calculator" />'''
addition2 = '''            <StackPanel HorizontalAlignment="Stretch">
                <DockPanel Margin="0,0,0,6">
                    <Button DockPanel.Dock="Right" Content="Add New Rate" Style="{StaticResource WtBtnPrimary}"
                            VerticalAlignment="Bottom" Command="{Binding OpenAddFormCommand}" />
                    <StackPanel>
                        <TextBlock Text="Freight rate history" Style="{StaticResource WtPageTitle}" />
                        <TextBlock Style="{StaticResource WtPageSub}"
                                   Text="Date-wise actual rate supplied by management, plus anything saved from the Calculator" />
                    </StackPanel>
                </DockPanel>
                <TextBlock Text="{Binding SaveStatus}" FontSize="12" FontWeight="SemiBold"
                           Foreground="{StaticResource WtGreen}" Margin="0,0,0,8"
                           Style="{StaticResource HideWhenEmpty}" />'''
assert anchor2 in s, 'title anchor missing'
s = s.replace(anchor2, addition2, 1)

anchor3 = '''                                    <GridViewColumn Header="SOURCE / NOTE" Width="420" HeaderContainerStyle="{StaticResource WtGridHeader}">
                                        <GridViewColumn.CellTemplate>
                                            <DataTemplate>
                                                <TextBlock Text="{Binding Note}" FontSize="11.5"
                                                           Foreground="{StaticResource WtMuted}" TextWrapping="Wrap" MaxWidth="400" />
                                            </DataTemplate>
                                        </GridViewColumn.CellTemplate>
                                    </GridViewColumn>'''
addition3 = anchor3 + '''
                                    <GridViewColumn Header="ACTIONS" Width="150" HeaderContainerStyle="{StaticResource WtGridHeader}">
                                        <GridViewColumn.CellTemplate>
                                            <DataTemplate>
                                                <StackPanel Orientation="Horizontal">
                                                    <Button Content="Edit" Style="{StaticResource WtMiniBtn}" Margin="0,0,4,0"
                                                            Command="{Binding DataContext.OpenEditFormCommand, RelativeSource={RelativeSource AncestorType=ListView}}"
                                                            CommandParameter="{Binding}" />
                                                    <Button Content="Delete" Style="{StaticResource WtMiniBtnDanger}"
                                                            Command="{Binding DataContext.DeleteRowCommand, RelativeSource={RelativeSource AncestorType=ListView}}"
                                                            CommandParameter="{Binding}" />
                                                </StackPanel>
                                            </DataTemplate>
                                        </GridViewColumn.CellTemplate>
                                    </GridViewColumn>'''
assert anchor3 in s, 'source col missing'
s = s.replace(anchor3, addition3, 1)

open(p, 'w', encoding='utf-8').write(s)
print('FreightHistoryPage updated OK')
