r"""Run a compiled .exe in a persistent console and optionally feed input text.

* cmd /k keeps the console window open after the program exits, so the output
  can be captured in a same-screen screenshot together with the Dev-C++ window.
* Only consoles started by THIS script are tracked (state file in %TEMP%) and
  closed on the next run; the user's own cmd windows are never touched.
* Input text is pasted (Ctrl+V, then Enter) after bringing the new console to
  the foreground; the console is located as "the new console window that
  appeared after launch" (its window belongs to conhost, not to cmd.exe, so
  matching by process id is not reliable).

Usage:
  python run_console.py "C:\Users\<user>\Desktop\项目1.exe" [input_text]
"""
import ctypes
import json
import os
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes

u = ctypes.windll.user32
k = ctypes.windll.kernel32
try:
    u.SetProcessDPIAware()
except Exception:
    pass

STATE = os.path.join(tempfile.gettempdir(), 'cx_console_state.json')
WM_CLOSE = 0x0010
SW_RESTORE = 9
CONSOLE_CLASSES = ('ConsoleWindowClass', 'CASCADIA_HOSTING_WINDOW_CLASS')


def class_name(h):
    b = ctypes.create_unicode_buffer(128)
    u.GetClassNameW(h, b, 128)
    return b.value


def list_consoles():
    res = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def cb(h, l):
        if u.IsWindowVisible(h) and class_name(h) in CONSOLE_CLASSES:
            res.append(h)
        return True

    u.EnumWindows(cb, 0)
    return res


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return []


def save_state(items):
    try:
        json.dump(items, open(STATE, 'w'))
    except Exception:
        pass


def close_own_consoles():
    """Close only the console windows recorded from previous runs of this script."""
    n = 0
    for it in load_state():
        h = it.get('hwnd') if isinstance(it, dict) else it
        if h and u.IsWindow(h) and class_name(h) in CONSOLE_CLASSES:
            u.PostMessageW(h, WM_CLOSE, 0, 0)
            n += 1
    if n:
        time.sleep(0.6)
    save_state([])
    return n


def wait_new_console(before, timeout=5.0):
    end = time.time() + timeout
    while time.time() < end:
        new = [h for h in list_consoles() if h not in before]
        if new:
            return new[0]
        time.sleep(0.15)
    return None


def click(x, y):
    u.SetCursorPos(int(x), int(y))
    u.mouse_event(0x0002, 0, 0, 0, 0)   # left down
    u.mouse_event(0x0004, 0, 0, 0, 0)   # left up


def focus_console(h):
    u.ShowWindow(h, SW_RESTORE)
    u.SetForegroundWindow(h)
    time.sleep(0.3)
    if u.GetForegroundWindow() != h:
        r = wintypes.RECT()
        u.GetWindowRect(h, ctypes.byref(r))
        click((r.left + r.right) // 2, r.top + 12)   # title bar only (keeps QuickEdit off the text)
        time.sleep(0.3)


def type_text(text):
    """Paste text into the foreground console via clipboard + Ctrl+V, then Enter."""
    CF_UNICODETEXT, GMEM_MOVEABLE = 13, 0x0002
    k.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
    k.GlobalAlloc.restype = ctypes.c_void_p
    k.GlobalLock.argtypes = [ctypes.c_void_p]
    k.GlobalLock.restype = ctypes.c_void_p
    k.GlobalUnlock.argtypes = [ctypes.c_void_p]
    k.GlobalUnlock.restype = ctypes.c_int
    k.GlobalFree.argtypes = [ctypes.c_void_p]
    k.GlobalFree.restype = ctypes.c_void_p
    u.OpenClipboard.argtypes = [ctypes.c_void_p]
    u.OpenClipboard.restype = ctypes.c_int
    u.EmptyClipboard.restype = ctypes.c_int
    u.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
    u.SetClipboardData.restype = ctypes.c_void_p
    u.CloseClipboard.restype = ctypes.c_int

    opened = False
    for _ in range(10):
        if u.OpenClipboard(None):
            opened = True
            break
        time.sleep(0.1)
    if not opened:
        raise RuntimeError('cannot open clipboard')
    u.EmptyClipboard()
    data = text.encode('utf-16-le') + b'\x00\x00'
    h = k.GlobalAlloc(GMEM_MOVEABLE, len(data))
    p = k.GlobalLock(h)
    ctypes.memmove(p, data, len(data))
    k.GlobalUnlock(h)
    if not u.SetClipboardData(CF_UNICODETEXT, h):
        k.GlobalFree(h)
    u.CloseClipboard()
    time.sleep(0.1)

    u.keybd_event(0x11, 0, 0, 0)          # Ctrl down
    u.keybd_event(0x56, 0, 0, 0)          # V down
    time.sleep(0.05)
    u.keybd_event(0x56, 0, 2, 0)          # V up
    u.keybd_event(0x11, 0, 2, 0)          # Ctrl up
    time.sleep(0.2)
    u.keybd_event(0x0D, 0, 0, 0)          # Enter down
    u.keybd_event(0x0D, 0, 2, 0)          # Enter up
    time.sleep(0.4)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    exe = sys.argv[1]
    text = sys.argv[2] if len(sys.argv) > 2 else ''
    closed = close_own_consoles()

    before = set(list_consoles())
    p = subprocess.Popen(['cmd.exe', '/k', exe],
                         creationflags=subprocess.CREATE_NEW_CONSOLE,
                         cwd=os.path.dirname(os.path.abspath(exe)))
    hwnd = wait_new_console(before)
    save_state([{'hwnd': hwnd or 0, 'exe': exe}])
    print('launched cmd /k', exe, 'console hwnd', hwnd, 'closed_prev', closed)

    if text:
        if not hwnd:
            print('WARN: new console window not found; cannot type input')
            return 1
        focus_console(hwnd)
        time.sleep(1.0)                    # let the program print its prompt
        type_text(text)
        print('typed input:', repr(text))
    return 0


if __name__ == '__main__':
    sys.exit(main())
