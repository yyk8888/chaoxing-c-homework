r"""Launch Dev-C++ 5.11 with its own MinGW64 compiler first in PATH.

Why: another gcc installed on the system may shadow Dev-C++'s compiler, causing
link failures and the "source file not compiled" error. Starting devcpp.exe
with the bundled MinGW64\bin at the front of PATH fixes the whole tool chain.

What it also does (learned from real failures):
  * repairs the .dev project file first (see fix_dev.py) so the project tree
    lists the source file and Dev-C++ will not open with a blank editor;
  * when --code is given, passes BOTH the project and the source file to
    devcpp.exe, so the code shows in the editor right away (this is the only
    reliable way found: a project-only launch leaves the editor empty).

Usage:
  python launch_devcpp.py "C:\Users\<user>\Desktop\项目1.dev" --code "C:\Users\<user>\Desktop\main.c"
  python launch_devcpp.py "C:\Users\<user>\Desktop\项目1.dev"      (project only, tree shows the unit)
  options:  --cwd "<dir>"    working directory (default: project folder)
            --no-fix       skip fixing the .dev file
"""
import os
import subprocess
import sys
import time

DEVCPP_DIR = r'C:\Program Files (x86)\Dev-Cpp'
EXE = os.path.join(DEVCPP_DIR, 'devcpp.exe')
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def main():
    if not os.path.isfile(EXE):
        print('ERROR: devcpp.exe not found at', EXE)
        return 1

    project = code = cwd = None
    do_fix = True
    i = 1
    while i < len(sys.argv):
        a = sys.argv[i]
        if a == '--code':
            code = sys.argv[i + 1]; i += 2; continue
        if a == '--cwd':
            cwd = sys.argv[i + 1]; i += 2; continue
        if a == '--no-fix':
            do_fix = False; i += 1; continue
        if project is None:
            project = a
        elif code is None and a.lower().endswith(('.c', '.cpp', '.h')):
            code = a                      # tolerate  launch_devcpp.py proj main.c
        elif cwd is None:
            cwd = a
        i += 1

    if project and do_fix and os.path.isfile(project):
        try:
            import fix_dev
            fix_dev.fix_dev(project, code)
        except Exception as e:            # never block launching because of this
            print('[fix_dev] skipped:', e)

    if not cwd:
        cwd = os.path.dirname(project) if project else os.path.expanduser('~\\Desktop')
    env = os.environ.copy()
    env['PATH'] = (DEVCPP_DIR + r'\MinGW64\bin;' +
                   DEVCPP_DIR + r'\MinGW64\x86_64-w64-mingw32\bin;' +
                   env.get('PATH', ''))
    args = [EXE]
    if project:
        args.append(os.path.normpath(project))
    if code:
        args.append(os.path.normpath(code))
    subprocess.Popen(args, env=env, cwd=cwd,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL)
    time.sleep(3.0)
    print('launched', args, 'cwd', cwd)
    if code:
        print('editor should now show', os.path.basename(code),
              '(project tree loads the unit from the repaired .dev)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
