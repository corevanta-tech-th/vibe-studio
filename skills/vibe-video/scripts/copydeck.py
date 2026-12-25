"""Keep a clip's words in one JSON file, apart from its code, and check a replacement before it is built.

A page declares its copy once, between two markers:
    const COPY = /*@COPY*/{"open": ["…", "…"], "end": ["…"]}/*@END*/;
and reads COPY.open[0] etc. The JSON between the markers is the default. Remix the words without touching the code:
    python3 copydeck.py page.src.html --dump > copy.json        (edit the words, keep the keys and list lengths)
    python3 copydeck.py page.src.html copy.json                 (check only)
    python3 build.py page.src.html out.html --copy copy.json    (check, then build with the new words)
A replacement must have exactly the same keys, types and list lengths as the default: a missing or extra line would silently shift
every caption after it. Empty text is an error; a line much longer than the one it replaces is a warning (it may overflow the caption).
"""
import argparse, json, pathlib, re, sys

BLOCK = re.compile(r'/\*@COPY\*/(.*?)/\*@END\*/', re.S)

def defaults(src):
    m = BLOCK.search(src)
    if not m: return None
    try: return json.loads(m.group(1))
    except ValueError as e: raise SystemExit(f'the /*@COPY*/ block is not valid JSON: {e}')

def compare(want, got, path='copy', errors=None, warnings=None):
    errors = [] if errors is None else errors; warnings = [] if warnings is None else warnings
    if isinstance(want, dict):
        if not isinstance(got, dict): errors.append(f'{path} must be an object'); return errors, warnings
        for k in sorted(set(want) - set(got)): errors.append(f'{path}.{k} is missing')
        for k in sorted(set(got) - set(want)): errors.append(f'{path}.{k} is not in the page (unknown key)')
        for k in want.keys() & got.keys(): compare(want[k], got[k], f'{path}.{k}', errors, warnings)
    elif isinstance(want, list):
        if not isinstance(got, list): errors.append(f'{path} must be a list'); return errors, warnings
        if len(got) != len(want): errors.append(f'{path} needs {len(want)} item(s), has {len(got)}')
        for i, (a, b) in enumerate(zip(want, got)): compare(a, b, f'{path}[{i}]', errors, warnings)
    elif isinstance(want, str):
        if not isinstance(got, str): errors.append(f'{path} must be text'); return errors, warnings
        if not got.strip(): errors.append(f'{path} is empty')
        elif '</script' in got.lower(): errors.append(f'{path} contains </script')
        elif len(got) > max(len(want) * 1.6, len(want) + 8): warnings.append(f'{path} is {len(got)} characters, the default has {len(want)}: check it fits')
    elif type(want) is not type(got): errors.append(f'{path} must be {type(want).__name__}')
    return errors, warnings

def apply(src, copy):
    """Return the page source with its COPY block replaced; raises SystemExit listing every problem."""
    want = defaults(src)
    if want is None: raise SystemExit('--copy needs a /*@COPY*/{…}/*@END*/ block in the page')
    errors, warnings = compare(want, copy)
    for w in warnings: print('warning:', w, file=sys.stderr)
    if errors: raise SystemExit('copy does not fit the page:\n  - ' + '\n  - '.join(errors))
    literal = json.dumps(copy, ensure_ascii=False).replace('<', '\\u003c')
    return BLOCK.sub(lambda m: '/*@COPY*/' + literal + '/*@END*/', src, count=1)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('page'); ap.add_argument('copy', nargs='?'); ap.add_argument('--dump', action='store_true')
    a = ap.parse_args()
    src = pathlib.Path(a.page).read_text(encoding='utf-8-sig'); want = defaults(src)
    if want is None: sys.exit('no /*@COPY*/{…}/*@END*/ block in ' + a.page)
    if a.dump or not a.copy:
        sys.stdout.reconfigure(encoding='utf-8'); print(json.dumps(want, ensure_ascii=False, indent=2)); sys.exit(0)
    apply(src, json.loads(pathlib.Path(a.copy).read_text(encoding='utf-8-sig'))); print('copy fits the page')
