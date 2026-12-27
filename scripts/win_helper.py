"""Windows desktop control helper - portable, no vendor-specific dependencies.

Requirements: Python 3 + Pillow (for grab). Everything else uses ctypes/user32.
All coordinates are physical pixels (SetProcessDPIAware is called on import).

Usage:
  python win_helper.py list
  python win_helper.py activate "Dev-C++ 5.11" [--max]
  python win_helper.py move "Dev-C++ 5.11" 0 0 1280 1526
  python win_helper.py click 600 400
  python win_helper.py dblclick 320 140
  python win_helper.py scroll 1200 900 6
  python win_helper.py key enter 2
  python win_helper.py combo ctrl+s
  python win_helper.py paste "text"
  python win_helper.py pastefile "C:/path/code.txt"
  python win_helper.py grab "C:/path/shot.png" [bottom_cut]
  python win_helper.py minimize "标题"
  python win_helper.py restore "标题"
  python win_helper.py close "标题"
"""
import ctypes
import sys
import time
from ctypes import wintypes

from PIL import ImageGrab

u = ctypes.windll.user32
try:
    u.SetProcessDPIAware()
except Exception:
    pass

SW_MINIMIZE, SW_RESTORE, SW_MAXIMIZE = 6, 9, 3
HWND_TOPMOST, HWND_NOTOPMOST = -1, -2
SWP_NOSIZE, SWP_NOMOVE, SWP_SHOWWINDOW = 0x0001, 0x0002, 0x0040
WM_CLOSE = 0x0010

VK = {
    'enter': 0x0D, 'esc': 0x1B, 'tab': 0x09, 'space': 0x20,
    'pgdn': 0x22, 'pgup': 0x21, 'end': 0x23, 'home': 0x24,
    'down': 0x28, 'up': 0x26, 'left': 0x25, 'right': 0x27,
    'back': 0x08, 'del': 0x2E,
    'f1': 0x70, 'f2': 0x71, 'f3': 0x72, 'f4': 0x73, 'f5': 0x74,
    'f6': 0x75, 'f7': 0x76, 'f8': 0x77, 'f9': 0x78, 'f10': 0x79,
    'f11': 0x7A, 'f12': 0x7B,
}


def enum_windows(include_hidden=False):
    res = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(h, l):
        if include_hidden or u.IsWindowVisible(h):
            n = u.GetWindowTextLengthW(h)
            if n:
                b = ctypes.create_unicode_buffer(n + 1)
                u.GetWindowTextW(h, b, n + 1)
                cls = ctypes.create_unicode_buffer(256)
                u.GetClassNameW(h, cls, 256)
                r = wintypes.RECT()
                u.GetWindowRect(h, ctypes.byref(r))
                res.append((h, b.value, cls.value, (r.left, r.top, r.right, r.bottom)))
        return True

    u.EnumWindows(cb, 0)
    return res


def list_windows():
    return [(h, t, r) for h, t, c, r in enum_windows()]


def find(keyword, include_hidden=False):
    for h, t, r in list_windows() if not include_hidden else [(a, b, d) for a, b, c, d in enum_windows(True)]:
        if keyword.lower() in t.lower():
            return h, t, r
    return None


def find_all(keyword, include_hidden=True):
    return [(h, t, r) for h, t, c, r in enum_windows(include_hidden) if keyword.lower() in t.lower()]


def activate(keyword, maximize=False):
    f = find(keyword, include_hidden=True)
    if not f:
        return None
    h, title, rect = f
    if maximize:
        u.ShowWindow(h, SW_MAXIMIZE)
    else:
        u.ShowWindow(h, SW_RESTORE)
    # Alt key trick improves SetForegroundWindow success on Windows
    u.keybd_event(0x12, 0, 0, 0)
    u.keybd_event(0x12, 0, 2, 0)
    u.BringWindowToTop(h)
    u.SetForegroundWindow(h)
    time.sleep(0.4)
    return h, title


def move(keyword, x, y, w, h):
    f = find(keyword, include_hidden=True)
    if not f:
        return None
    hwnd = f[0]
    u.ShowWindow(hwnd, SW_RESTORE)
    u.MoveWindow(hwnd, int(x), int(y), int(w), int(h), True)
    time.sleep(0.3)
    return hwnd, find(keyword, include_hidden=True)[2]


def minimize(keyword):
    for h, t, r in find_all(keyword):
        u.ShowWindow(h, SW_MINIMIZE)
    time.sleep(0.3)
    return True


def restore(keyword):
    for h, t, r in find_all(keyword):
        u.ShowWindow(h, SW_RESTORE)
    time.sleep(0.3)
    return True


def close(keyword):
    for h, t, r in find_all(keyword):
        u.PostMessageW(h, WM_CLOSE, 0, 0)
    time.sleep(0.3)
    return True


def set_top(keyword, topmost=True):
    for h, t, r in find_all(keyword):
        u.SetWindowPos(h, HWND_TOPMOST if topmost else HWND_NOTOPMOST,
                       0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
    time.sleep(0.2)
    return True


def click(x, y):
    u.SetCursorPos(int(x), int(y))
    time.sleep(0.12)
    u.mouse_event(0x0002, 0, 0, 0, 0)
    time.sleep(0.05)
    u.mouse_event(0x0004, 0, 0, 0, 0)
    time.sleep(0.25)


def dblclick(x, y):
    u.SetCursorPos(int(x), int(y))
    time.sleep(0.12)
    for _ in range(2):
        u.mouse_event(0x0002, 0, 0, 0, 0)
        time.sleep(0.03)
        u.mouse_event(0x0004, 0, 0, 0, 0)
        time.sleep(0.06)
    time.sleep(0.3)


def scroll(x, y, amount):
    u.SetCursorPos(int(x), int(y))
    time.sleep(0.1)
    for _ in range(abs(amount)):
        u.mouse_event(0x0800, 0, 0, -120 if amount > 0 else 120, 0)
        time.sleep(0.05)
    time.sleep(0.25)


def key(name, times=1):
    for _ in range(int(times)):
        vk = VK.get(name.lower())
        if vk is None:
            continue
        u.keybd_event(vk, 0, 0, 0)
        time.sleep(0.04)
        u.keybd_event(vk, 0, 2, 0)
        time.sleep(0.08)


def combo(spec):
    mods = {'ctrl': 0x11, 'alt': 0x12, 'shift': 0x10}
    parts = spec.split('+')
    for m in parts[:-1]:
        u.keybd_event(mods[m.lower()], 0, 0, 0)
    k = VK.get(parts[-1].lower()) or ord(parts[-1].upper())
    u.keybd_event(k, 0, 0, 0)
    time.sleep(0.05)
    u.keybd_event(k, 0, 2, 0)
    for m in reversed(parts[:-1]):
        u.keybd_event(mods[m.lower()], 0, 2, 0)
    time.sleep(0.25)


def set_clipboard(text):
    CF_UNICODETEXT, GMEM_MOVEABLE = 13, 0x0002
    k = ctypes.windll.kernel32
    k.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    k.GlobalAlloc.restype = ctypes.c_void_p
    k.GlobalLock.argtypes = [ctypes.c_void_p]
    k.GlobalLock.restype = ctypes.c_void_p
    k.GlobalUnlock.argtypes = [ctypes.c_void_p]
    u.SetClipboardData.argtypes = [wintypes.UINT, ctypes.c_void_p]
    u.SetClipboardData.restype = ctypes.c_void_p
    u.OpenClipboard(None)
    u.EmptyClipboard()
    data = text.encode('utf-16-le') + b'\x00\x00'
    h = k.GlobalAlloc(GMEM_MOVEABLE, len(data))
    p = k.GlobalLock(h)
    ctypes.memmove(p, data, len(data))
    k.GlobalUnlock(h)
    u.SetClipboardData(CF_UNICODETEXT, h)
    u.CloseClipboard()


def paste(text):
    set_clipboard(text)
    combo('ctrl+v')


def grab(path, bottom_cut=0):
    im = ImageGrab.grab()
    if bottom_cut:
        im = im.crop((0, 0, im.width, im.height - int(bottom_cut)))
    im.save(path)
    return im.size


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'list':
        for h, t, r in list_windows():
            print(h, repr(t), r)
    elif cmd == 'activate':
        print(activate(sys.argv[2], '--max' in sys.argv))
    elif cmd == 'move':
        print(move(sys.argv[2], *[float(v) for v in sys.argv[3:7]]))
    elif cmd == 'click':
        click(float(sys.argv[2]), float(sys.argv[3]))
    elif cmd == 'dblclick':
        dblclick(float(sys.argv[2]), float(sys.argv[3]))
    elif cmd == 'scroll':
        scroll(float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]))
    elif cmd == 'key':
        key(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    elif cmd == 'combo':
        combo(sys.argv[2])
    elif cmd == 'paste':
        paste(sys.argv[2])
    elif cmd == 'pastefile':
        paste(open(sys.argv[2], encoding='utf-8').read())
    elif cmd == 'grab':
        cut = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        print(grab(sys.argv[2], cut))
    elif cmd == 'minimize':
        print(minimize(sys.argv[2]))
    elif cmd == 'restore':
        print(restore(sys.argv[2]))
    elif cmd == 'close':
        print(close(sys.argv[2]))
    elif cmd == 'settop':
        print(set_top(sys.argv[2], '--off' not in sys.argv))
