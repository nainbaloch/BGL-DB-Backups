# Freight Impact menu par navigate kar ke app window ki screenshot (PrintWindow + UIA)
import ctypes, time, sys
from ctypes import wintypes

user32 = ctypes.windll.user32
ole32 = ctypes.windll.ole32
ole32.CoInitialize(None)

try:
    import comtypes.client
    from comtypes.client import GetModule
    GetModule('UIAutomationCore.dll')
    from comtypes.gen import UIAutomationClient as UIA
except Exception as e:
    print('comtypes import fail:', e)
    sys.exit(1)

uia = comtypes.client.CreateObject('{ff48dba4-60ef-4201-aa87-54103eef594e}',
                                   interface=UIA.IUIAutomation)
root = uia.GetRootElement()

# BGL window dhoondo
def walk(el, depth=0, out=None):
    if out is None:
        out = []
    if depth > 6:
        return out
    try:
        cond = uia.CreatePropertyCondition(UIA.UIA_ControlTypePropertyId, UIA.UIA_WindowControlTypeId)
        children = el.FindAll(UIA.TreeScope_Children, cond)
        for i in range(children.Length):
            c = children.GetElement(i)
            name = c.CurrentName or ''
            if 'BGL' in name:
                out.append(c)
            walk(c, depth + 1, out)
    except Exception:
        pass
    return out

wins = walk(root)
target = None
for w in wins:
    print('window:', w.CurrentName)
    if 'Freight' in (w.CurrentName or '') or 'BGL' in (w.CurrentName or ''):
        target = w
if target is None:
    print('BGL window Nahi mila')
    sys.exit(1)

hwnd = target.CurrentNativeWindowHandle
user32.ShowWindow(hwnd, 9)
time.sleep(0.6)

# menu buttons dhoondo (ListBox items / buttons)
def find_buttons(el, out=None):
    if out is None:
        out = []
    try:
        cond = uia.CreatePropertyCondition(UIA.UIA_ControlTypePropertyId, UIA.UIA_ListItemControlTypeId)
        items = el.FindAll(UIA.TreeScope_Descendants, cond)
        for i in range(items.Length):
            out.append(items.GetElement(i))
    except Exception:
        pass
    return out

items = find_buttons(target)
idx = None
for n, it in enumerate(items):
    print(n, it.CurrentName)
    if (it.CurrentName or '').strip().lower() == 'freight impact':
        idx = n
if idx is not None:
    pattern = items[idx].GetCurrentPattern(UIA.UIA_SelectionItemPatternId)
    pattern.Select()
    time.sleep(2.5)
    print('freight impact selected: idx', idx)
else:
    print('freight impact item nahi mila')

# screenshot (PrintWindow)
user32.SetProcessDPIAware()
rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
W, H = rect.right - rect.left, rect.bottom - rect.top
gdi32 = ctypes.windll.gdi32
hdc = user32.GetWindowDC(hwnd)
mem = gdi32.CreateCompatibleDC(hdc)
bmp = gdi32.CreateCompatibleBitmap(hdc, W, H)
gdi32.SelectObject(mem, bmp)
user32.PrintWindow(hwnd, mem, 2)
class BMIH(ctypes.Structure):
    _fields_ = [('biSize', wintypes.DWORD), ('biWidth', wintypes.LONG), ('biHeight', wintypes.LONG),
                ('biPlanes', wintypes.WORD), ('biBitCount', wintypes.WORD), ('biCompression', wintypes.DWORD),
                ('biSizeImage', wintypes.DWORD), ('biXPelsPerMeter', wintypes.LONG), ('biYPelsPerMeter', wintypes.LONG),
                ('biClrUsed', wintypes.DWORD), ('biClrImportant', wintypes.DWORD), ('bmiColors', ctypes.c_char * 16)]
bmi = BMIH()
bmi.biSize = ctypes.sizeof(BMIH) - 16
bmi.biWidth, bmi.biHeight, bmi.biPlanes, bmi.biBitCount = W, -H, 1, 32
bmi.biCompression = 0
buf = ctypes.create_string_buffer(W * H * 4)
gdi32.GetDIBits(mem, bmp, 0, H, buf, ctypes.byref(bmi), 0)

try:
    from PIL import Image
    img = Image.frombuffer('RGBX', (W, H), buf, 'raw', 'RGBX', 0, 1)
    img.convert('RGB').save(r'C:\Users\BGL Test T1\Downloads\BGL_Freight_Fuel_New_Integrated_App\Pre_Implementation_Audit\fi_manual_check.png')
    print('saved fi_manual_check.png', W, H)
except ImportError:
    print('PIL nahi hai')
    sys.exit(1)
