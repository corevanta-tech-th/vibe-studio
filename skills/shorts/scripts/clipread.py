"""Read what a vibe-video page and voices.py's timeline.json say, without a browser.

Standard library only. The page's SHOTS array, captions and overlay calls are plain object
literals, so a bracket-aware scan is enough to get shot times, fades, sizes, caption text,
overlay text and the cue times of impacts, marks and pops. It does not run the page: a time may be
a number, a constant (`HIT`, `CUT[1]`, `T.hit`) or a sum of them; anything else (a function call, a
loop variable) is listed as unread, never guessed and never dropped without a word.
"""
import ast
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'director', 'scripts'))
from thaitext import HASHTAG, THAI, cells, compact, numbers, repeats, spoken_seconds  # noqa: E402,F401

WORD = r'[A-Za-z_$][\w$]*'
STR = r"'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"|`((?:[^`\\]|\\.)*)`"


def _block(src, start, open_ch='[', close_ch=']'):
    depth, i, quote = 0, start, None
    while i < len(src):
        ch = src[i]
        if quote:
            if ch == '\\':
                i += 2; continue
            if ch == quote:
                quote = None
        elif ch in '\'"`':
            quote = ch
        elif ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return src[start:i + 1]
        i += 1
    return src[start:]


def _entries(array_src):
    out, depth, start, quote, i = [], 0, None, None, 0
    while i < len(array_src):
        ch = array_src[i]
        if quote:
            if ch == '\\':
                i += 2; continue
            if ch == quote:
                quote = None
        elif ch in '\'"`':
            quote = ch
        elif ch == '{':
            if depth == 0:
                start = i
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0 and start is not None:
                out.append(array_src[start:i + 1]); start = None
        i += 1
    return out


def _strings(src):
    return [next(g for g in m if g is not None) for m in re.findall(STR, src)]


def strip_comments(src):
    """The source without // and /* */ comments, so a note in the page is never read as code. Strings are kept."""
    out, i, quote = [], 0, None
    while i < len(src):
        ch = src[i]
        if quote:
            if ch == '\\':
                out.append(src[i:i + 2]); i += 2; continue
            if ch == quote or (ch == '\n' and quote != '`'):  # an apostrophe in the page's text is not a string
                quote = None
        elif src.startswith('//', i) and src[i - 1:i] != ':':
            i = src.find('\n', i)
            if i < 0:
                break
            continue
        elif src.startswith('/*', i):
            j = src.find('*/', i + 2)
            i = len(src) if j < 0 else j + 2
            continue
        elif ch in '\'"`':
            quote = ch
        out.append(ch); i += 1
    return ''.join(out)


def _until(src, i, stops=',;)}]\n'):
    """The expression that starts at i, up to the first of `stops` outside brackets and strings."""
    depth, start, quote = 0, i, None
    while i < len(src):
        ch = src[i]
        if quote:
            if ch == '\\':
                i += 2; continue
            if ch == quote:
                quote = None
        elif ch in '\'"`':
            quote = ch
        elif depth == 0 and ch in stops:
            goes_on = ch == '\n' and (not src[start:i].strip() or src[start:i].rstrip()[-1] in '+-*/' or re.match(r'\s*[-+*/.]', src[i:i + 80]))
            if not goes_on:  # a sum may be broken over two lines
                break
        elif ch in '([{':
            depth += 1
        elif ch in ')]}':
            depth -= 1
        i += 1
    return src[start:i].strip()


OPS = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b if b else None}


def number(expr, names):
    """The value of `4.2`, `HIT`, `HIT + .4`, `CUT[1]` or `T.hit`; None for anything that needs the page to run."""
    try:
        tree = ast.parse(' '.join(expr.split()), mode='eval').body
    except (SyntaxError, ValueError):
        return None

    def val(n):
        if isinstance(n, ast.Constant):
            return float(n.value) if type(n.value) in (int, float) else None
        if isinstance(n, ast.Name):
            return names.get(n.id)
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
            return names.get(f'{n.value.id}.{n.attr}')
        if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and isinstance(n.slice, ast.Constant):
            return names.get(f'{n.value.id}[{n.slice.value}]')
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = val(n.operand)
            return v if v is None or isinstance(n.op, ast.UAdd) else -v
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            a, b = val(n.left), val(n.right)
            return None if a is None or b is None else OPS[type(n.op)](a, b)
        return None
    return val(tree)


def constants(src):
    """Numbers the page keeps in names: `const HIT = 4.2, END = HIT + 3`, `const CUT = [0, 2.2]` (CUT[1]) and
    `const T = { hit: 4.2 }` (T.hit). A name that is declared twice or changed later is left out: its value depends on when you ask."""
    raw, skip = {}, set()
    for m in re.finditer(rf'\b(?:const|let|var)\s+(?={WORD})', src):
        i = m.end()
        while True:
            d = re.compile(rf'({WORD})\s*=(?![=>])\s*').match(src, i)
            if not d:
                break
            expr = _until(src, d.end(), ',;\n')
            if d.group(1) in raw:
                skip.add(d.group(1))
            raw[d.group(1)] = expr
            i = src.find(expr, d.end()) + len(expr)
            sep = re.compile(r'\s*,\s*').match(src, i)
            if not sep:
                break
            i = sep.end()
    writes = Counter(re.findall(rf'(?<![\w$.])({WORD})(?:\[[^\]\n]*\]|\.{WORD})?\s*(?:[-+*/]?=(?![=>])|\+\+|--)', src))
    writes.update(re.findall(rf'(?:\+\+|--)\s*({WORD})', src))
    skip.update(n for n in raw if writes[n] > 1)
    # names that are also a loop variable, a parameter or taken out of a list somewhere: which one a line means can't be told from here
    for m in re.finditer(rf'\b(?:const|let|var)\s+({WORD})\s+(?:of|in)\b|\b(?:const|let|var)\s*([\[{{][^=;]*?[\]}}])\s*(?:=|of\b)|\(([^()]*)\)\s*=>|\bfunction\b[^(]*\(([^()]*)\)|(?<![\w$])({WORD})\s*=>', src):
        skip.update(re.findall(WORD, next(g for g in m.groups() if g is not None)))
    flat = {}
    for name, expr in raw.items():
        if name in skip:
            continue
        if expr[:1] == '[':
            for k, item in enumerate(_split(expr[1:-1])):
                flat[f'{name}[{k}]'] = item
        elif expr[:1] == '{':
            for item in _split(expr[1:-1]):
                kv = re.match(r"\s*['\"]?([A-Za-z_$][\w$]*)['\"]?\s*:\s*(.+)", item, re.S)
                if kv:
                    flat[f'{name}.{kv.group(1)}'] = kv.group(2)
        else:
            flat[name] = expr
    names = {}
    for _ in range(6):  # a constant may be made of others, in any order
        found = {k: v for k, v in ((k, number(e, names)) for k, e in flat.items() if k not in names) if v is not None}
        if not found:
            break
        names.update(found)
    return names


def _split(src):
    out, i = [], 0
    while i < len(src):
        item = _until(src, i, ',')
        out.append(item)
        i = src.find(item, i) + len(item)
        i = src.find(',', i) + 1
        if not i:
            break
    return [x for x in out if x]


def _field(src, name):
    """The source text of `name: …` in an object, or the bare name when it is written in short form ({ t, at })."""
    plain = re.sub(STR, lambda m: '"' + ' ' * (len(m.group(0)) - 2) + '"', src)
    level = lambda i: sum(plain.count(c, 0, i) for c in '([{') - sum(plain.count(c, 0, i) for c in ')]}')
    hits = [(level(m.end()), m.end()) for m in re.finditer(rf'[{{,]\s*{name}\s*:', plain)]
    if hits:  # the outermost one: `t` inside a key track is not the shot's own
        return _until(src, min(hits)[1])
    return name if re.search(rf'[{{,]\s*{name}\s*(?=[,}}])', plain) else None


def read(page_src):
    """Everything the checks need from a page: `shots`, `cues`, and `unread`, the times written in a way this can't follow
    (a function call, a loop variable). Callers say so instead of checking a clip with holes in it."""
    src = strip_comments(page_src)
    names, unread = constants(src), []
    return dict(shots=_shots(src, names, unread), cues=_cues(src, names, unread), unread=unread)


def shots(page_src):
    return read(page_src)['shots']


def cues(page_src):
    """Impacts, spells, marks and text pops with their time (None when it can't be read), and the texts the overlays show."""
    return read(page_src)['cues']


def say_unread(page_src):
    """One line on stderr for the tools that only need the shots and texts."""
    lost = [u for u in read(page_src)['unread'] if u['kind'] == 'shot']
    if lost:
        print(f"{len(lost)} shot(s) left out, their times can't be read from the source: " + '; '.join(u['src'] for u in lost), file=sys.stderr)


def _shots(src, names, unread):
    m = re.search(r'\bSHOTS\s*=\s*\[', src)
    if not m:
        return []
    out = []
    for n, e in enumerate(_entries(_block(src, m.end() - 1)), 1):
        span = _field(e, 't')
        if span is None:
            continue
        pair = _split(span[1:-1]) if span[:1] == '[' and span[-1:] == ']' else []
        a, b = (number(x, names) for x in pair) if len(pair) == 2 else (None, None)
        if a is None or b is None:
            unread.append(dict(kind='shot', n=n, src=f't: {span}', beat=None))
            continue
        size = re.search(r"\bsize\s*:\s*['\"](\w+)['\"]", e)
        fade = {k: number(_field(e, k) or '0', names) or 0.0 for k in ('fadeIn', 'fadeOut')}
        caps = []
        c = re.search(r'\bcaps\s*:\s*\[', e)
        if c:
            cap_src = _block(e, c.end() - 1)
            for item in re.finditer(rf"\{{[^{{}}]*?\btext\s*:\s*(?:{STR})[^{{}}]*\}}|(?:{STR})", cap_src):
                groups = [g for g in item.groups() if g is not None]
                if groups:
                    who = re.search(r"\bwho\s*:\s*['\"]([^'\"]+)", item.group(0))
                    caps.append(dict(text=groups[0], who=who.group(1) if who else None))
        out.append(dict(start=round(a, 3), end=round(b, 3), size=size.group(1) if size else None,
                        fade_in=fade['fadeIn'], fade_out=fade['fadeOut'],
                        caps=caps, whip=bool(re.search(r'\bwhip\s*:', e)), jump=bool(re.search(r'\bjump\s*:', e))))
    return out


def _cues(src, names, unread):
    out = []
    for kind, call in (('impact', r'impact'), ('spell', r'spell'), ('mark', r'mark'), ('textPop', r'textPop'), ('flash', r'flash'), ('caption', r'motion\.caption')):
        for m in re.finditer(rf'\bkit\.{call}\s*\(', src):
            args = _block(src, m.end() - 1, '(', ')')
            t = _field(args, 't')
            at = None if t is None else number(t, names)
            beat = re.search(r"\bbeat\s*:\s*['\"](\w+)", args)
            beat = beat.group(1) if beat else None
            text = (_strings(args) or [None])[0] if kind in ('textPop', 'mark', 'caption') else None
            if t is not None and at is None:
                unread.append(dict(kind=kind, n=None, src=f't: {t}', beat=beat))
            out.append(dict(kind=kind, t=None if at is None else round(at, 3), beat=beat, text=text))
    return sorted(out, key=lambda c: (c['t'] is None, c['t'] or 0))


def timeline(path):
    """voices.py's timeline.json, or None when no voice has been made yet (the callers then time captions by shot span and say so)."""
    if not path or not os.path.exists(path):
        print(f'no voice timeline at {path}: run voices.py for the narrator first (clip skill, Sound). Timing by shot span for now.', file=sys.stderr)
        return None
    d = json.load(open(path, encoding='utf-8'))
    caps = sorted(d.get('captions', []), key=lambda c: c['start'])
    return dict(duration=float(d.get('duration', 0) or 0), captions=caps, tracks=d.get('tracks', []))


def load_page(path):
    return open(path, encoding='utf-8').read() if path and os.path.exists(path) else ''


def plain_caption_times(shot_list):
    """Without a timeline, spread a shot's plain captions evenly across it (the kit's default)."""
    out = []
    for s in shot_list:
        n = len(s['caps'])
        for i, c in enumerate(s['caps']):
            a = s['start'] + (s['end'] - s['start']) * i / n
            b = s['start'] + (s['end'] - s['start']) * (i + 1) / n
            out.append(dict(text=c['text'], who=c['who'], start=a, end=b, timing='shot'))
    return out


def clip_text(page_src, tl=None):
    """Everything the clip says or shows in words: captions, voice lines and overlays."""
    words = [c['text'] for s in shots(page_src) for c in s['caps']]
    words += [c['text'] for c in cues(page_src) if c.get('text')]
    if tl:
        words += [c['text'] for c in tl['captions']]
    return ' '.join(w for w in words if w)
