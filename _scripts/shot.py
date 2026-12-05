"""PrintWindow screenshot of the BGL app (no comtypes needed)."""
import ctypes, sys
from ctypes import wintypes
from PIL import Image

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
user32.SetProcessDPIAware()

title = sys.argv[1] if len(sys.argv) > 1 else "BGL Freight & Fuel Monitoring System"
out = sys.argv[2] if len(sys.argv) > 2 else "bgl_shot.png"

EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
hwnd_found = [None]


def cb(hwnd, lparam):
    if not user32.IsWindowVisible(hwnd):
        return True
    n = user32.GetWindowTextLengthW(hwnd)
    if n == 0:
        return True
    buf = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(hwnd, buf, n + 1)
    if title.lower() in buf.value.lower():
        hwnd_found[0] = hwnd
        return False
    return True


user32.EnumWindows(EnumWindowsProc(cb), 0)
hwnd = hwnd_found[0]
if not hwnd:
    print("WINDOW NOT FOUND")
    sys.exit(1)

# restore ONLY if minimized/iconic (do not un-maximize)
if user32.IsIconic(hwnd):
    user32.ShowWindow(hwnd, 9)   # SW_RESTORE
user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040)  # SWP_NOSIZE|SWP_NOMOVE|SWP_SHOWWINDOW

rect = wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
w, h = rect.right - rect.left, rect.bottom - rect.top
print(f"hwnd={hwnd} size={w}x{h}")

hdc = user32.GetWindowDC(hwnd)
memdc = gdi32.CreateCompatibleDC(hdc)
bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
gdi32.SelectObject(memdc, bmp)

# PrintWindow with PW_RENDERFULLCONTENT (0x2)
ok = user32.PrintWindow(hwnd, memdc, 2)
print("PrintWindow:", ok)

class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
                ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG), ("biYPelsPerMeter", wintypes.LONG),
                ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD)]

bi = BITMAPINFOHEADER()
bi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
bi.biWidth = w
bi.biHeight = -h
bi.biPlanes = 1
bi.biBitCount = 32
bi.biCompression = 0

buf = ctypes.create_string_buffer(w * h * 4)
lines = gdi32.GetDIBits(memdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
print("GetDIBits lines:", lines)

img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
img.save(out)
print("saved:", out, img.size)

gdi32.DeleteObject(bmp)
gdi32.DeleteDC(memdc)
user32.ReleaseDC(hwnd, hdc)
