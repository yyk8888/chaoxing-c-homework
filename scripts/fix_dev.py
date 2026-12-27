r"""Repair a Dev-C++ 5.11 .dev project file so its source unit loads properly.

Problem this solves
-------------------
A hand-made or half-saved .dev often has no [Unit1] section, or has it in the
wrong position / with an absolute path.  Dev-C++ then opens the project with
an EMPTY editor (and no file under the project node), so no "code + output"
screenshot is possible.

What Dev-C++ 5.11 itself writes (verified by creating a real project):
  * lines end with CRLF;
  * [Project] contains a UnitCount=1 line;
  * the [Unit1] section comes at the END of the file, AFTER [VersionInfo];
  * FileName is the plain file name relative to the project folder.

This script normalizes a .dev to that layout (byte-level, keeps GBK/ANSI).

Usage:
  python fix_dev.py "C:\Users\<user>\Desktop\项目1.dev" [main.c]
"""
import os
import re
import sys


def fix_dev(path, source=None):
    raw = open(path, 'rb').read()
    lines = raw.replace(b'\r\n', b'\n').replace(b'\r', b'\n').split(b'\n')

    # strip every existing [UnitN] block, remember the last FileName seen
    out, existing = [], None
    i = 0
    while i < len(lines):
        if re.match(rb'^\[Unit\d+\]', lines[i].strip()):
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(b'['):
                if lines[i].startswith(b'FileName=') and existing is None:
                    existing = lines[i].split(b'=', 1)[1].decode('gbk', 'ignore').strip()
                i += 1
            continue
        out.append(lines[i])
        i += 1
    while out and not out[-1].strip():
        out.pop()

    # Dev-C++ also needs "UnitCount=N" inside [Project], otherwise the unit
    # section is ignored and the project opens with an empty editor.
    p = next((i for i, l in enumerate(out) if l.strip() == b'[Project]'), None)
    if p is not None:
        end = len(out)
        for j in range(p + 1, len(out)):
            if out[j].strip().startswith(b'['):
                end = j
                break
        have = [j for j in range(p + 1, end) if out[j].startswith(b'UnitCount=')]
        if have:
            out[have[0]] = b'UnitCount=1'
            for j in reversed(have[1:]):
                del out[j]
        else:
            cs = [j for j in range(p + 1, end) if out[j].startswith(b'CompilerSettings=')]
            out.insert(cs[-1] + 1 if cs else end, b'UnitCount=1')

    # pick the unit file name
    if source:
        name = os.path.basename(source.replace('\\', '/'))
    else:
        old = (existing or '').replace('\\', '/')
        old = old.replace('//', '/').rstrip('/').split('/')[-1]
        name = old or 'main.c'

    unit = ['', '[Unit1]', 'FileName=' + name, 'CompileCpp=0', 'Folder=',
            'Compile=1', 'Link=1', 'Priority=1000', 'OverrideBuildCmd=0',
            'BuildCmd=', '']
    new = b'\r\n'.join(out + [u.encode('ascii') for u in unit]) + b'\r\n'

    # is the file already in the canonical shape?
    changed = new != raw
    if changed:
        open(path, 'wb').write(new)
    if not os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(path)), name)):
        print('[fix_dev] warning:', name, 'not found next to', os.path.basename(path))
    print('[fix_dev]', os.path.basename(path), '-> [Unit1] FileName=' + name,
          '(rewritten, CRLF, unit at end)' if changed else '(already OK)')
    lay = ensure_layout(path)
    print('[fix_dev]', os.path.basename(os.path.splitext(path)[0] + '.layout'),
          '(created/canonical)' if lay else '(already OK)')
    return name


LAYOUT = (b'[Editors]\r\nOrder=0\r\nFocused=0\r\n[Editor_0]\r\n'
          b'CursorCol=1\r\nCursorRow=1\r\nTopLine=1\r\nLeftChar=1\r\n')


def ensure_layout(dev_path):
    """Dev-C++ restores open editor tabs from <project>.layout.

    A stale layout from a blank-editor save looks like  Order=  / Focused=-1
    and prevents the source from opening even when the unit is correct, and a
    missing layout also leaves the editor empty. Replace with a canonical one.
    """
    lay = os.path.splitext(dev_path)[0] + '.layout'
    raw = open(lay, 'rb').read() if os.path.isfile(lay) else b''
    norm = raw.replace(b'\r\n', b'\n')
    good = (b'Editor_0' in norm and b'Order=\n' not in norm
            and b'Order= ' not in norm and b'Focused=-1' not in norm)
    if good:
        return False
    open(lay, 'wb').write(LAYOUT)
    return True


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    fix_dev(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
