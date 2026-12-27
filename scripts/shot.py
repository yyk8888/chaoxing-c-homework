"""Clean same-screen screenshot helper for Dev-C++ code + console output.

Safety rules baked in (learned from a desktop-side-effect incident):
  * minimizes ONLY ordinary visible application windows (never hidden helper
    windows, IME windows, tray/driver windows, tool windows, system windows or
    emulator windows) and records them so `restore` can put them back;
  * TOPMOST is applied only while arranging/capturing and removed by grab/restore;
  * never sends keyboard/mouse events globally; never touches system settings;
  * picture is cropped at the taskbar top edge so the taskbar/AI icons stay out.

Usage:
  python shot.py info
  python shot.py prep
  python shot.py grab "C:/path/result1.png"
  python shot.py restore
"""
import ctypes
import json
import os
import sys
import tempfile
import time
from ctypes import wintypes

from PIL import ImageGrab

u = ctypes.windll.user32
try:
    u.SetProcessDPIAware()
except Exception:
    pass

SW_MINIMIZE, SW_RESTORE = 6, 9
HWND_TOPMOST, HWND_NOTOPMOST = -1, -2
SWP_NOMOVE, SWP_NOSIZE, SWP_SHOWWINDOW = 0x0002, 0x0001, 0x0040
GWL_STYLE, GWL_EXSTYLE, GW_OWNER = -16, -20, 4
WS_MINIMIZEBOX = 0x00020000
WS_EX_TOOLWINDOW = 0x00000080

SYSTEM_CLASSES = ('Progman', 'WorkerW', 'Shell_TrayWnd', 'Shell_SecondaryTrayWnd')
SKIP_CLASSES = SYSTEM_CLASSES + (
    'IME', 'MSCTFIME UI', 'XamlExplorerHostIslandWindow', 'Windows.UI.Core.CoreWindow',
    'NativeHWNDHost', 'CASCADIA_HOSTING_WINDOW_CLASS', 'Chrome_WidgetWin_0',
    'SynTPEnhTFPWndClass', 'SynTPEnhTrayWndClass', 'SynTPEnhWndClass', 'SynTPEnhClass',
    'ScrollerooWindowClass', 'TabletPenServiceHelperClass', 'SOUIHOST', 'SysShadow',
    'Qt5156QWindowIcon',  # MuMu emulator window: minimizing it can blank its surface
)
SKIP_TITLES = ('', 'Default IME', 'MSCTFIME UI', 'Program Manager', '任务切换', '任务视图', 'Windows 输入体验')
STATE_FILE = os.path.join(tempfile.gettempdir(), 'cx_shot_state.json')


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


def screen_size():
    return u.GetSystemMetrics(0), u.GetSystemMetrics(1)


def tray_top():
    h = u.FindWindowW('Shell_TrayWnd', None)
    r = wintypes.RECT()
    if h:
        u.GetWindowRect(h, ctypes.byref(r))
        # bottom taskbar: its top edge defines the work-area bottom
        if r.top > 0:
            return r.top
    _, H = screen_size()
    return H - 72


def pick(include_hidden=True):
    dev = console = None
    for h, t, c, r in enum_windows(include_hidden):
        if dev is None and ('Dev-C++ 5.11' in t or 'Dev-Cpp' in c):
            dev = h
        if console is None and ('cmd.exe' in t.lower() or 'ConsolePauser' in t):
            console = h
    return dev, console


def is_normal_app(h, t, c, r):
    """Only real, visible application windows the user would recognize."""
    if not u.IsWindowVisible(h):
        return False
    if c in SKIP_CLASSES or t in SKIP_TITLES:
        return False
    ex = u.GetWindowLongW(h, GWL_EXSTYLE)
    if ex & WS_EX_TOOLWINDOW:
        return False
    if u.GetWindow(h, GW_OWNER):
        return False
    st = u.GetWindowLongW(h, GWL_STYLE)
    if not (st & WS_MINIMIZEBOX):
        return False
    if (r[2] - r[0]) < 300 or (r[3] - r[1]) < 150:
        return False
    return True


def minimize_others(skip):
    done = []
    for h, t, c, r in enum_windows(False):
        if h in skip or u.IsIconic(h):
            continue
        if is_normal_app(h, t, c, r):
            u.ShowWindow(h, SW_MINIMIZE)
            done.append(h)
    return done


def save_state(minimized):
    try:
        json.dump({'minimized': minimized}, open(STATE_FILE, 'w'))
    except Exception:
        pass


def load_state():
    try:
        return json.load(open(STATE_FILE)).get('minimized', [])
    except Exception:
        return []


def place(h, x, y, w, height, topmost=True):
    if not h:
        return
    u.ShowWindow(h, SW_RESTORE)
    u.MoveWindow(h, int(x), int(y), int(w), int(height), True)
    if topmost:
        u.SetWindowPos(h, HWND_TOPMOST, 0, 0, 0, 0,
                       SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
    time.sleep(0.3)


def untopmost():
    for h in pick(include_hidden=True):
        if h:
            u.SetWindowPos(h, HWND_NOTOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)


def prep():
    W, _ = screen_size()
    H = tray_top()
    dev, console = pick(include_hidden=True)
    minimized = minimize_others({dev, console})
    save_state(minimized)
    # slight overlap / overhang hides window borders, shadows and the desktop
    place(dev, -10, 0, W // 2 + 20, H + 4)
    place(console, W // 2, 0, W - W // 2 + 10, H + 4)
    print('dev hwnd:', dev, 'console hwnd:', console)
    print('work area:', W, 'x', H, 'minimized:', len(minimized))
    for h, t, c, r in enum_windows(False):
        if h not in (dev, console) and c not in SYSTEM_CLASSES and c not in SKIP_CLASSES:
            print('WIN', repr(t), r)


def restore():
    """Put back the windows this script minimized and drop TOPMOST."""
    n = 0
    for h in load_state():
        if u.IsWindow(h):
            u.ShowWindow(h, SW_RESTORE)
            n += 1
    untopmost()
    try:
        os.remove(STATE_FILE)
    except Exception:
        pass
    print('restored', n)


def grab(path):
    W, _ = screen_size()
    H = tray_top()
    im = ImageGrab.grab().crop((0, 0, W, H - 2))
    im.save(path)
    untopmost()
    print('saved', path, im.size, '(taskbar top =', H, ')')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'info'
    if cmd == 'info':
        W, SH = screen_size()
        H = tray_top()
        print('screen', W, SH, 'tray_top', H, 'shot', (W, H - 2))
        print('dev/console hwnds', pick(True))
    elif cmd == 'prep':
        prep()
    elif cmd == 'grab':
        grab(sys.argv[2])
    elif cmd == 'restore':
        restore()
    else:
        print(__doc__)
