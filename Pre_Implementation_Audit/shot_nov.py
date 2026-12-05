# Freight Impact menu + July 2026 month select + screenshot
import ctypes, time, sys
from ctypes import wintypes

user32 = ctypes.windll.user32
ctypes.windll.ole32.CoInitialize(None)
import comtypes.client
from comtypes.client import GetModule
GetModule('UIAutomationCore.dll')
from comtypes.gen import UIAutomationClient as UIA

uia = comtypes.client.CreateObject('{ff48dba4-60ef-4201-aa87-54103eef594e}',
                                   interface=UIA.IUIAutomation)
root = uia.GetRootElement()
TARGET = 'BGL Freight & Fuel Monitoring System'
cond = uia.CreatePropertyCondition(UIA.UIA_NamePropertyId, TARGET)
wins = root.FindAll(UIA.TreeScope_Children, cond)
if wins.Length == 0:
    print('main window nahi mila'); sys.exit(1)
target = wins.GetElement(0)
hwnd = target.CurrentNativeWindowHandle
user32.ShowWindow(hwnd, 9)
time.sleep(0.4)
user32.SetWindowPos(hwnd, None, 50, 50, 1500, 900, 0x0040)
time.sleep(0.6)

c2 = uia.CreatePropertyCondition(UIA.UIA_ControlTypePropertyId, UIA.UIA_ListItemControlTypeId)
els = target.FindAll(UIA.TreeScope_Descendants, c2)
tx = uia.CreatePropertyCondition(UIA.UIA_ControlTypePropertyId, UIA.UIA_TextControlTypeId)
hit = None
for i in range(els.Length):
    it = els.GetElement(i)
    texts = it.FindAll(UIA.TreeScope_Descendants, tx)
    label = ' '.join((texts.GetElement(j).CurrentName or '') for j in range(texts.Length) if (texts.GetElement(j).CurrentName or '').strip())
    if 'freight impact' in label.lower():
        hit = it
        break
if hit is None:
    print('menu nahi mila'); sys.exit(1)
raw = hit.GetCurrentPattern(UIA.UIA_SelectionItemPatternId)
raw.QueryInterface(UIA.IUIAutomationSelectionItemPattern).Select()
time.sleep(4)

# Month ComboBox dhoondo aur July select karo
cb = uia.CreatePropertyCondition(UIA.UIA_ControlTypePropertyId, UIA.UIA_ComboBoxControlTypeId)
boxes = target.FindAll(UIA.TreeScope_Descendants, cb)
combo = None
for i in range(boxes.Length):
    b = boxes.GetElement(i)
    if 'rows' in (b.CurrentName or '') or b.FindAll(UIA.TreeScope_Children, uia.CreateTrueCondition()).Length > 0:
        combo = b
        break
if combo is None and boxes.Length > 0:
    combo = boxes.GetElement(0)
if combo is None:
    print('combo nahi mila'); sys.exit(1)
exp = combo.GetCurrentPattern(UIA.UIA_ExpandCollapsePatternId).QueryInterface(UIA.IUIAutomationExpandCollapsePattern)
exp.Expand()
time.sleep(1)
items = combo.FindAll(UIA.TreeScope_Descendants, uia.CreatePropertyCondition(UIA.UIA_ControlTypePropertyId, UIA.UIA_ListItemControlTypeId))
names = []
sel = None
for i in range(items.Length):
    nm = items.GetElement(i).CurrentName or ''
    names.append(nm)
    if i == 3:
        sel = items.GetElement(i)
if sel is None:
    print('July item nahi mila. Months:', names)
    exp.Collapse()
    sys.exit(1)
sel.GetCurrentPattern(UIA.UIA_SelectionItemPatternId).QueryInterface(UIA.IUIAutomationSelectionItemPattern).Select()
time.sleep(5)
exp.Collapse()
time.sleep(1)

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
from PIL import Image
img = Image.frombuffer('RGBX', (W, H), buf, 'raw', 'RGBX', 0, 1)
img.convert('RGB').save('fi_sep_check.png')
print('saved', W, H)
