r"""Build a Dev-C++ project's exe with the bundled MinGW64 compiler.

Why a script: `mingw32-make -f Makefile.win` can print
"Nothing to be done for 'all'" with exit code 0 while the exe is stale, because
make thinks main.o is up to date (e.g. after the .dev / main.c were rewritten
without touching object timestamps).  This script always passes -B (full
rebuild), falls back to gcc directly when Makefile.win belongs to another
project, and verifies the exe timestamp is not older than the source.

Usage:
  python build_project.py "项目2"
  python build_project.py "项目2" --dir "C:\Users\<user>\Desktop"
  python build_project.py --dir "C:\Users\<user>\Desktop" "项目2"
"""
import os
import subprocess
import sys
import time

DEVCPP_DIR = r'C:\Program Files (x86)\Dev-Cpp'
BIN_DIR = os.path.join(DEVCPP_DIR, 'MinGW64', 'bin')
MAKE = os.path.join(BIN_DIR, 'mingw32-make.exe')
GCC = os.path.join(BIN_DIR, 'gcc.exe')


def main():
    args = sys.argv[1:]
    name = ''
    work = os.path.join(os.path.expanduser('~'), 'Desktop')
    i = 0
    while i < len(args):
        if args[i] == '--dir' and i + 1 < len(args):
            work = args[i + 1]; i += 2; continue
        if not name:
            name = args[i]
        i += 1
    if not name:
        devs = [f for f in os.listdir(work) if f.lower().endswith('.dev')]
        if len(devs) == 1:
            name = devs[0][:-4]
        else:
            print('usage: build_project.py <项目名> [--dir <目录>]')
            return 2

    env = os.environ.copy()
    env['PATH'] = BIN_DIR + ';' + env.get('PATH', '')
    exe = os.path.join(work, name + '.exe')
    src = os.path.join(work, 'main.c')
    mk = os.path.join(work, 'Makefile.win')
    log = []

    # 1) prefer the project's own Makefile.win (only if BIN matches this project)
    make_ok = False
    if os.path.isfile(mk):
        txt = open(mk, 'rb').read().decode('gbk', 'ignore')
        if ('BIN' in txt) and (name + '.exe') in txt:
            r = subprocess.run([MAKE, '-B', '-f', 'Makefile.win'], cwd=work, env=env,
                               capture_output=True, text=True, errors='ignore')
            out = ((r.stdout or '') + (r.stderr or '')).strip().splitlines()
            log.append('make -B -> rc=%d' % r.returncode)
            log += ['  ' + l for l in out[-3:]]
            make_ok = (r.returncode == 0 and os.path.isfile(exe))
        else:
            log.append('Makefile.win belongs to another project -> use gcc directly')

    # 2) fallback: compile the source straight to the exe
    if not make_ok:
        if not os.path.isfile(src):
            print('\n'.join(log))
            print('ERROR: source not found:', src)
            return 1
        r = subprocess.run([GCC, '-o', exe, src], cwd=work, env=env,
                           capture_output=True, text=True, errors='ignore')
        log.append('gcc -> rc=%d %s' % (r.returncode, (r.stderr or '').strip()[:200]))
        make_ok = (r.returncode == 0 and os.path.isfile(exe))

    print('\n'.join(log))
    if not make_ok or not os.path.isfile(exe):
        print('BUILD FAILED')
        return 1
    mt = os.path.getmtime(exe)
    print('exe:', exe, os.path.getsize(exe), 'bytes, mtime',
          time.strftime('%H:%M:%S', time.localtime(mt)))
    if os.path.isfile(src) and mt < os.path.getmtime(src):
        print('WARNING: exe is older than', os.path.basename(src), '- rebuild may be stale')
        return 1
    print('BUILD OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
