"""学习通（超星）客户端专用小工具：唤醒、整页读题、粘贴、暂存抓 toast、上传文件、提交弹窗截图。

依赖：Python 3 标准库 + Pillow；与 win_helper.py 放同一目录（会 import 它）。
坐标基准：2560x1600、学习通最大化窗口（物理像素）；窗口/布局不同可用参数覆盖。

Usage:
  python cx_tools.py wake   [--win 标题]
  python cx_tools.py read   [--win 标题] [--click X Y] [--save out.txt] [--no-wake]
  python cx_tools.py clip
  python cx_tools.py paste "文本"
  python cx_tools.py pastefile "文件路径"
  python cx_tools.py save   [--shot cx_toast.png] [--delay 0.15] [--xy 2354 142]
  python cx_tools.py submit [--shot cx_confirm.png] [--xy 2478 145]
  python cx_tools.py upload "result1.png" [--box 592 701]
  python cx_tools.py tabs   [--from 截图.png] [--save marked.png]
  python cx_tools.py closetab [N|all] [--shot cx_closed.png] [--min-left 380] [--xy X Y]
  python cx_tools.py click X Y | dblclick X Y | scroll X Y N | grab out.png | key enter [N] | combo ctrl+a

tabs / closetab（2026-12-27 新增，避免检查课程时顶部页面堆积）：
  学习通顶部标签栏底色 (242,244,247)，当前激活标签是白底带「×」；脚本从截图里认出激活标签，
  closetab 点它的「×」关闭，关后再认一次确认生效；激活标签到最左侧（首页/课程）自动停手不关。
  返回码：0 成功；2 学习通未运行（需用户手动打开后重试）；3 未读到文本；
          4 顶部认不出标签栏（不在学习通主界面或布局不同，先 tabs 看）；5 点了×但标签没变化（可能有确认框）。
"""
import ctypes
import os
import sys
import time
from ctypes import wintypes

from PIL import Image, ImageDraw, ImageGrab

import win_helper as wh

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

u = ctypes.windll.user32
k = ctypes.windll.kernel32

CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002

k.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
k.GlobalAlloc.restype = ctypes.c_void_p
k.GlobalLock.argtypes = [ctypes.c_void_p]
k.GlobalLock.restype = ctypes.c_void_p
k.GlobalUnlock.argtypes = [ctypes.c_void_p]
k.GlobalUnlock.restype = wintypes.BOOL
u.GetClipboardData.argtypes = [wintypes.UINT]
u.GetClipboardData.restype = ctypes.c_void_p
u.OpenClipboard.argtypes = [wintypes.HWND]
u.OpenClipboard.restype = wintypes.BOOL
u.SetClipboardData.argtypes = [wintypes.UINT, ctypes.c_void_p]
u.SetClipboardData.restype = ctypes.c_void_p

DEFAULT_TITLE = os.environ.get('CX_WIN', '学习通')
SENTINEL = '___CX_NO_TEXT___'
TAB_BG = (242, 244, 247)      # 非激活标签底色（2560x1600 最大化实测）
TAB_SCAN_Y = (40, 240)        # 标签栏纵向搜索范围
TAB_KEEP_LEFT = 380           # 激活标签左沿小于该值 => 最左侧「首页/课程」，不关


def _open_clip(retries=12, wait=0.05):
    for _ in range(retries):
        if u.OpenClipboard(None):
            return True
        time.sleep(wait)
    return False


def read_clip():
    if not _open_clip():
        return ''
    try:
        h = u.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return ''
        p = k.GlobalLock(h)
        if not p:
            return ''
        try:
            return ctypes.wstring_at(p)
        finally:
            k.GlobalUnlock(h)
    finally:
        u.CloseClipboard()


def set_clip(text):
    if not _open_clip():
        raise RuntimeError('OpenClipboard failed')
    u.EmptyClipboard()
    data = text.encode('utf-16-le') + b'\x00\x00'
    h = k.GlobalAlloc(GMEM_MOVEABLE, len(data))
    p = k.GlobalLock(h)
    ctypes.memmove(p, data, len(data))
    k.GlobalUnlock(h)
    u.SetClipboardData(CF_UNICODETEXT, h)
    u.CloseClipboard()


def find_cx(title):
    """找标题含 title 的窗口：优先可见、面积最大的那个（避开隐藏辅助窗）。"""
    best = None
    for h, t, cls, r in wh.enum_windows(True):
        if title.lower() not in t.lower():
            continue
        w, hh = r[2] - r[0], r[3] - r[1]
        score = w * hh if (w > 0 and hh > 0) else -1
        if not u.IsWindowVisible(h):
            score -= 10 ** 9
        if best is None or score > best[3]:
            best = (h, t, r, score)
    return None if best is None else best[:3]


def wake(title=DEFAULT_TITLE, maximize=True, quiet=False):
    f = find_cx(title)
    if not f:
        if not quiet:
            print('NOT_RUNNING: 没找到标题含「%s」的窗口。学习通需用户手动打开（自动化启动会白屏），打开后重试。' % title)
        return None
    h, t, r = f
    if maximize:
        u.ShowWindow(h, 3)
    else:
        u.ShowWindow(h, 9)
    u.keybd_event(0x12, 0, 0, 0)
    u.keybd_event(0x12, 0, 2, 0)
    u.BringWindowToTop(h)
    u.SetForegroundWindow(h)
    time.sleep(0.5)
    fg = u.GetForegroundWindow() == h
    if not fg:
        u.SetForegroundWindow(h)
        time.sleep(0.3)
        fg = u.GetForegroundWindow() == h
    rr = wintypes.RECT()
    u.GetWindowRect(h, ctypes.byref(rr))
    if not quiet:
        print('WINDOW hwnd=%s title=%r rect=(%d,%d,%d,%d) foreground=%s' % (h, t, rr.left, rr.top, rr.right, rr.bottom, fg))
    return h


def grab_im():
    return ImageGrab.grab().convert('RGB')


def _is_dark(p, lim=225):
    return p[0] < lim and p[1] < lim and p[2] < lim


def detect_tab(im):
    """定位顶部标签栏里的「当前激活标签」及其关闭「×」的点击坐标；认不出返回 None。

    依据（2560x1600 学习通最大化窗口实测）：标签栏在 y≈66~118，非激活标签底色恒为
    (242,244,247)，激活标签是纯白底；在标签栏中线那一行，连续近白的区段就是激活标签，
    其最右端（右沿以内 ~75px）出现的一小簇深色像素即关闭按钮「×」。"""
    px = im.load()
    W, H = im.size
    step = 4
    n = max(1, (W - 200) // step)
    good = []
    for y in range(TAB_SCAN_Y[0], min(TAB_SCAN_Y[1], H)):
        c = 0
        for x in range(200, W, step):
            if px[x, y] == TAB_BG:
                c += 1
        if c / n > 0.25:
            good.append(y)
    y0 = y1 = None
    s = p = None
    for y in good + [None]:
        if y is not None and s is None:
            s = p = y
        elif y is not None and y == p + 1:
            p = y
        else:
            if s is not None and (y0 is None or p - s > y1 - y0):
                y0, y1 = s, p
            s = p = y
    if y0 is None or y1 - y0 < 20:
        return None
    ymid = (y0 + y1) // 2
    runs = []
    s = None
    gap = 0
    for x in range(180, W):
        r, g, b = px[x, ymid]
        if r >= 248 and g >= 248 and b >= 248:
            if s is None:
                s = x
            gap = 0
        elif s is not None:
            gap += 1
            if gap > 34:
                runs.append((s, x - gap))
                s = None
                gap = 0
    if s is not None:
        runs.append((s, W))
    runs = [(a, b) for a, b in runs if b - a >= 80]
    if not runs:
        return None
    left, right = max(runs, key=lambda r: r[1] - r[0])
    # 「×」：从右往左扫出最靠右的深色簇；空白间隔 >=5 列即到该簇左沿
    lo = max(left, right - 75)
    hi = right - 6
    xr = None
    for x in range(hi, lo - 1, -1):
        if any(_is_dark(px[x, y]) for y in range(y0 + 4, y1 - 2)):
            xr = x
            break
    cx = cy = None
    if xr is not None:
        xl = xr
        gap = 0
        x = xr - 1
        while x >= lo:
            if any(_is_dark(px[x, y]) for y in range(y0 + 4, y1 - 2)):
                xl = x
                gap = 0
            else:
                gap += 1
                if gap >= 5:
                    break
            x -= 1
        ys = [y for y in range(y0 + 4, y1 - 2) for xx in range(xl, xr + 1) if _is_dark(px[xx, y])]
        if ys:
            cx, cy = (xl + xr) // 2, (min(ys) + max(ys)) // 2
    if cx is None:
        cx, cy = right - 31, ymid
    return dict(left=left, right=right, y0=y0, y1=y1, ymid=ymid, cx=cx, cy=cy, runs=runs)


def read_page(title=DEFAULT_TITLE, click=None, no_wake=False):
    if not no_wake and wake(title) is None:
        return None
    if click:
        wh.click(click[0], click[1])
        time.sleep(0.3)
    set_clip(SENTINEL)
    wh.combo('ctrl+a')
    time.sleep(0.35)
    wh.combo('ctrl+c')
    time.sleep(0.45)
    t = read_clip()
    if t == SENTINEL:
        return ''
    return t


def parse(argv):
    pos, opts = [], {}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith('--'):
            key = a[2:]
            vals = []
            i += 1
            while i < len(argv) and not argv[i].startswith('--'):
                vals.append(argv[i])
                i += 1
            opts[key] = vals
        else:
            pos.append(a)
            i += 1
    return pos, opts


def opt(opts, key, default=None):
    v = opts.get(key)
    return v[0] if v else default


def opt_xy(opts, key, default):
    v = opts.get(key)
    if v and len(v) >= 2:
        return float(v[0]), float(v[1])
    return default


def main(argv):
    if not argv:
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]
    pos, opts = parse(args)
    title = opt(opts, 'win', DEFAULT_TITLE)

    if cmd == 'wake':
        return 0 if wake(title) is not None else 2

    if cmd == 'read':
        c = opt_xy(opts, 'click', None)
        t = read_page(title, click=c, no_wake=('no-wake' in opts))
        if t is None:
            return 2
        if not t.strip():
            print('NO_TEXT: Ctrl+A/C 没取到文本。先 --click X Y 点一下页面内容区（别点在输入框里），或检查窗口是否已最大化。')
            return 3
        out = opt(opts, 'save')
        if out:
            with open(out, 'w', encoding='utf-8', newline='\n') as f:
                f.write(t)
            print('SAVED %s chars=%d' % (os.path.abspath(out), len(t)))
        print(t)
        return 0

    if cmd == 'clip':
        print(read_clip())
        return 0

    if cmd == 'paste':
        set_clip(pos[0] if pos else '')
        wh.combo('ctrl+v')
        return 0

    if cmd == 'pastefile':
        with open(pos[0], encoding='utf-8') as f:
            set_clip(f.read())
        wh.combo('ctrl+v')
        return 0

    if cmd == 'save':
        x, y = opt_xy(opts, 'xy', (2354.0, 142.0))
        delay = float(opt(opts, 'delay', '0.15'))
        shot = opt(opts, 'shot', 'cx_toast.png')
        wh.click(x, y)
        time.sleep(delay)
        wh.grab(shot)
        print('TOAST_SHOT %s（约 %.2f 秒处截图；没拍到 toast 不代表失败，退出重进验证）' % (os.path.abspath(shot), 0.42 + delay))
        return 0

    if cmd == 'submit':
        x, y = opt_xy(opts, 'xy', (2478.0, 145.0))
        shot = opt(opts, 'shot', 'cx_confirm.png')
        wh.click(x, y)
        time.sleep(0.9)
        wh.grab(shot)
        print('SUBMIT_DIALOG %s' % os.path.abspath(shot))
        print('已点「提交」并截图确认弹窗；看截图确认无误后再人工点弹窗里的「确定」（常见约 1576~1588, 927~931），脚本不代点。')
        return 0

    if cmd == 'upload':
        if not pos:
            print('需要文件名，如: cx_tools.py upload result1.png')
            return 1
        x, y = opt_xy(opts, 'box', (592.0, 701.0))
        wh.click(x, y)
        time.sleep(0.2)
        wh.combo('ctrl+a')
        set_clip(pos[0])
        wh.combo('ctrl+v')
        time.sleep(0.3)
        wh.key('enter')
        time.sleep(1.2)
        print('UPLOAD_SUBMITTED %r（前提：系统「打开」对话框已弹出并停在该框；只填文件名，别填绝对路径）' % pos[0])
        return 0

    if cmd == 'tabs':
        src = opt(opts, 'from')
        if src:
            im = Image.open(src).convert('RGB')
        else:
            if find_cx(title) is None:
                print('NOT_RUNNING: 没找到标题含「%s」的窗口。学习通需用户手动打开（自动化启动会白屏），打开后重试。' % title)
                return 2
            wake(title, quiet=True)
            time.sleep(0.35)
            im = grab_im()
        info = detect_tab(im)
        if info is None:
            print('NO_TABBAR: 顶部没认出标签栏（当前页面可能不是学习通主界面，或窗口没最大化/布局不同）。先 grab 截图看。')
            return 4
        print('TABBAR y=(%d,%d) ACTIVE_TAB left=%d right=%d close_xy=(%d,%d) closable=%s' % (
            info['y0'], info['y1'], info['left'], info['right'], info['cx'], info['cy'],
            info['left'] >= TAB_KEEP_LEFT))
        out = opt(opts, 'save')
        if out:
            im2 = im.copy()
            d = ImageDraw.Draw(im2)
            d.ellipse((info['cx'] - 16, info['cy'] - 16, info['cx'] + 16, info['cy'] + 16), outline=(255, 0, 0), width=3)
            im2.save(out)
            print('SAVED %s（红圈=识别到的关闭×）' % os.path.abspath(out))
        return 0

    if cmd == 'closetab':
        if find_cx(title) is None:
            print('NOT_RUNNING: 没找到标题含「%s」的窗口。学习通需用户手动打开（自动化启动会白屏），打开后重试。' % title)
            return 2
        want = 1
        if pos:
            want = 40 if pos[0].lower() == 'all' else int(pos[0])
        keep_left = float(opt(opts, 'min-left', str(TAB_KEEP_LEFT)))
        xy = opt_xy(opts, 'xy', None)
        shot = opt(opts, 'shot', '')
        wake(title, quiet=True)
        time.sleep(0.35)
        closed = 0
        while closed < want:
            info = detect_tab(grab_im())
            if info is None:
                print('NO_TABBAR: 顶部没认出标签栏（当前不在学习通主界面或布局不同）。先 tabs 看。')
                return 4 if closed == 0 else 0
            if xy is None and info['left'] < keep_left:
                print('KEEP_FIRST: 激活标签已在最左侧（left=%d < %d，首页/课程），不关；本轮共关 %d 个。' % (
                    info['left'], int(keep_left), closed))
                break
            cx, cy = (int(xy[0]), int(xy[1])) if xy is not None else (info['cx'], info['cy'])
            wh.click(cx, cy)
            time.sleep(0.55)
            im2 = grab_im()
            info2 = detect_tab(im2)
            closed += 1
            if info2 is None:
                if shot:
                    im2.save(shot)
                print('CLOSE#%d 已点(%d,%d)，关后顶部认不出标签栏（页面可能整页跳走/弹了弹窗），停手，请看截图。' % (closed, cx, cy))
                return 5
            print('CLOSE#%d 点(%d,%d) 原激活标签=(%d,%d) → 新激活标签=(%d,%d)' % (
                closed, cx, cy, info['left'], info['right'], info2['left'], info2['right']))
            if shot:
                base, ext = os.path.splitext(shot)
                p = '%s_%d%s' % (base, closed, ext or '.png')
                im2.save(p)
                print('SHOT %s' % os.path.abspath(p))
            if (info2['left'], info2['right']) == (info['left'], info['right']):
                print('NOCHANGE: 点了×但激活标签没变——可能弹了确认框/点到了标题文字/布局不同。已停手，请截图确认。')
                return 5
        print('DONE closed=%d' % closed)
        return 0

    if cmd == 'click':
        wh.click(float(pos[0]), float(pos[1]))
        return 0
    if cmd == 'dblclick':
        wh.dblclick(float(pos[0]), float(pos[1]))
        return 0
    if cmd == 'scroll':
        wh.scroll(float(pos[0]), float(pos[1]), int(pos[2]))
        return 0
    if cmd == 'grab':
        print(wh.grab(pos[0], int(pos[1]) if len(pos) > 1 else 0))
        return 0
    if cmd == 'key':
        wh.key(pos[0], int(pos[1]) if len(pos) > 1 else 1)
        return 0
    if cmd == 'combo':
        wh.combo(pos[0])
        return 0

    print('未知子命令: %s' % cmd)
    print(__doc__)
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
