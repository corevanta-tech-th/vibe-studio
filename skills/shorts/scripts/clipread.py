"""Read what a vibe-video page and voices.py's timeline.json say, without a browser.

Standard library only. The page's SHOTS array, captions and overlay calls are plain object
literals, so a bracket-aware scan is enough to get shot times, fades, sizes, caption text,
overlay text and the cue times of impacts, marks and pops. It does not run the page: dynamic
values (a time computed from a variable) are reported as unknown, never guessed.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'director', 'scripts'))
from thaitext import HASHTAG, THAI, cells, compact, numbers, repeats, spoken_seconds  # noqa: E402,F401

NUM = r'-?\d+(?:\.\d+)?|-?\.\d+'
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


def shots(page_src):
    m = re.search(r'\bSHOTS\s*=\s*\[', page_src)
    if not m:
        return []
    arr = _block(page_src, m.end() - 1)
    out = []
    for e in _entries(arr):
        t = re.search(rf'\bt\s*:\s*\[\s*({NUM})\s*,\s*({NUM})\s*\]', e)
        if not t:
            continue
        size = re.search(r"\bsize\s*:\s*['\"](\w+)['\"]", e)
        fade_in = re.search(rf'\bfadeIn\s*:\s*({NUM})', e)
        fade_out = re.search(rf'\bfadeOut\s*:\s*({NUM})', e)
        caps = []
        c = re.search(r'\bcaps\s*:\s*\[', e)
        if c:
            cap_src = _block(e, c.end() - 1)
            for item in re.finditer(rf"\{{[^{{}}]*?\btext\s*:\s*(?:{STR})[^{{}}]*\}}|(?:{STR})", cap_src):
                groups = [g for g in item.groups() if g is not None]
                if groups:
                    who = re.search(r"\bwho\s*:\s*['\"]([^'\"]+)", item.group(0))
                    caps.append(dict(text=groups[0], who=who.group(1) if who else None))
        out.append(dict(start=float(t.group(1)), end=float(t.group(2)), size=size.group(1) if size else None,
                        fade_in=float(fade_in.group(1)) if fade_in else 0.0,
                        fade_out=float(fade_out.group(1)) if fade_out else 0.0,
                        caps=caps, whip=bool(re.search(r'\bwhip\s*:', e)), jump=bool(re.search(r'\bjump\s*:', e))))
    return out


def cues(page_src):
    """Impacts, spells, marks and text pops with a literal t, and the texts the overlays show."""
    out = []
    for kind in ('impact', 'spell', 'mark', 'textPop', 'flash'):
        for m in re.finditer(rf'\bkit\.{kind}\s*\(', page_src):
            call = _block(page_src, m.end() - 1, '(', ')')
            t = re.search(rf'\bt\s*:\s*({NUM})', call)
            beat = re.search(r"\bbeat\s*:\s*['\"](\w+)", call)
            text = None
            if kind in ('textPop', 'mark'):
                s = _strings(call)
                text = s[0] if s else None
            out.append(dict(kind=kind, t=float(t.group(1)) if t else None, beat=beat.group(1) if beat else None, text=text))
    for m in re.finditer(r'\bkit\.motion\.caption\s*\(', page_src):
        call = _block(page_src, m.end() - 1, '(', ')')
        s = _strings(call)
        t = re.search(rf'\bt\s*:\s*({NUM})', call)
        out.append(dict(kind='caption', t=float(t.group(1)) if t else None, beat=None, text=s[0] if s else None))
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
