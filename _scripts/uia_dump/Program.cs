using System.Windows.Automation;
using System.Runtime.InteropServices;
using System.Text;

var title = args.Length > 0 ? args[0] : "BGL Freight & Fuel Monitoring System";
var clickText = args.Length > 1 ? args[1] : null;
var filter = args.Length > 2 ? args[2] : null;

[DllImport("user32.dll")] static extern bool SetCursorPos(int x, int y);
[DllImport("user32.dll")] static extern void mouse_event(uint f, uint dx, uint dy, uint d, IntPtr e);
[DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);

AutomationElement? Find(string t)
{
    foreach (AutomationElement w in AutomationElement.RootElement.FindAll(TreeScope.Children, Condition.TrueCondition))
    {
        try { if ((w.Current.Name ?? "").Contains(t, StringComparison.OrdinalIgnoreCase)) return w; } catch { }
    }
    return null;
}

var root = Find(title);
if (root == null) { Console.WriteLine("WINDOW NOT FOUND"); return; }
Console.WriteLine($"[WINDOW] '{root.Current.Name}' pid={root.Current.ProcessId}");

if (clickText != null)
{
    AutomationElement? target = null;
    foreach (AutomationElement e in root.FindAll(TreeScope.Descendants, Condition.TrueCondition))
    {
        try { if ((e.Current.Name ?? "").Equals(clickText, StringComparison.OrdinalIgnoreCase)) { target = e; break; } } catch { }
    }
    if (target == null)
    {
        Console.WriteLine($"[TEXT '{clickText}' NOT FOUND]");
    }
    else
    {
        var r = target.Current.BoundingRectangle;
        int cx = (int)(r.Left + r.Width / 2), cy = (int)(r.Top + r.Height / 2);
        Console.WriteLine($"[CLICK] '{clickText}' at {cx},{cy} (rect {r.Left},{r.Top} {r.Width}x{r.Height})");
        SetForegroundWindow(root.Current.NativeWindowHandle);
        System.Threading.Thread.Sleep(300);
        SetCursorPos(cx, cy);
        mouse_event(0x0002, 0, 0, 0, IntPtr.Zero);
        mouse_event(0x0004, 0, 0, 0, IntPtr.Zero);
        System.Threading.Thread.Sleep(3000);
        root = Find(title) ?? root;
    }
}

var sb = new StringBuilder();
var all = root.FindAll(TreeScope.Descendants, Condition.TrueCondition);
foreach (AutomationElement e in all)
{
    try
    {
        var n = e.Current.Name ?? "";
        if (string.IsNullOrWhiteSpace(n)) continue;
        if (filter != null && !n.Contains(filter, StringComparison.OrdinalIgnoreCase)) continue;
        sb.AppendLine($"[{e.Current.ControlType.ProgrammaticName.Replace("ControlType.", "")}] {n}");
    }
    catch { }
}
Console.WriteLine("---- TEXT ----");
Console.WriteLine(sb.ToString());
Console.WriteLine($"---- TOTAL: {all.Count} ----");
