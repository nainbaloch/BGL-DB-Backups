# Freight & Fuel app ke Freight Impact menu par jaa kar screenshot
import ctypes, time, sys
from ctypes import wintypes

user32 = ctypes.windll.user32
ole32 = ctypes.windll.ole32
ole32.CoInitialize(None)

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
    print('main window nahi mila')
    sys.exit(1)
target = wins.GetElement(0)
hwnd = target.CurrentNativeWindowHandle
user32.ShowWindow(hwnd, 9)
time.sleep(0.6)

# saare ListItem + Button print karo
for ctype, label in [(UIA.UIA_ListItemControlTypeId, 'ITEM'), (UIA.UIA_ButtonControlTypeId, 'BTN')]:
    c2 = uia.CreatePropertyCondition(UIA.UIA_ControlTypePropertyId, ctype)
    els = target.FindAll(UIA.TreeScope_Descendants, c2)
    print(label, 'count', els.Length)
    for i in range(els.Length):
        nm = els.GetElement(i).CurrentName or ''
        if nm.strip():
            print(' ', i, nm)

# Freight Impact select
c2 = uia.CreatePropertyCondition(UIA.UIA_ControlTypePropertyId, UIA.UIA_ListItemControlTypeId)
els = target.FindAll(UIA.TreeScope_Descendants, c2)
hit = None
for i in range(els.Length):
    if (els.GetElement(i).CurrentName or '').strip().lower() == 'freight impact':
        hit = els.GetElement(i)
        break
if hit is None:
    print('freight impact item nahi mila')
    sys.exit(1)
pat = hit.GetCurrentPattern(UIA.UIA_SelectionItemPatternId)
pat.Select()
time.sleep(3)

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
img.convert('RGB').save('fi_manual_check.png')
print('saved', W, H)
