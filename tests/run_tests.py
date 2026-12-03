#!/usr/bin/env python3
"""Run the MenuMarkup conformance suite against a parser.

Default: the Python reference parser.
Any other parser: pass a command that takes a .menu path and prints JSON,
exiting non-zero on a parse error.

    python3 tests/run_tests.py
    python3 tests/run_tests.py --cmd "node my-parser.js"

Copyright (c) 2026 The PlainTextMenus Authors. MIT License.
"""
import argparse, json, pathlib, shlex, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CASES = ROOT / 'tests' / 'conformance'
DEFAULT_CMD = f'{shlex.quote(sys.executable)} {shlex.quote(str(ROOT / "parser" / "python" / "menumarkup.py"))}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cmd', default=DEFAULT_CMD, help='parser command; the .menu path is appended')
    ap.add_argument('-v', '--verbose', action='store_true')
    args = ap.parse_args()

    passed = failed = 0
    for menu in sorted(CASES.glob('*.menu')):
        expected = json.loads(menu.with_suffix('.json').read_text(encoding='utf-8'))
        run = subprocess.run(shlex.split(args.cmd) + [str(menu)], capture_output=True, text=True, encoding='utf-8')
        if expected == {'error': True}:
            ok = run.returncode != 0
            detail = 'expected an error, parser accepted the input'
        else:
            try:
                ok = run.returncode == 0 and json.loads(run.stdout) == expected
            except json.JSONDecodeError:
                ok = False
            detail = run.stderr.strip() or 'output differs from expected JSON'
        if ok:
            passed += 1
            if args.verbose:
                print(f'PASS  {menu.stem}')
        else:
            failed += 1
            print(f'FAIL  {menu.stem}: {detail}')
    print(f'\n{passed} passed, {failed} failed, {passed + failed} total')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
