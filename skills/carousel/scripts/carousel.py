#!/usr/bin/env python3
"""carousel.py - check a carousel's copy, then build the pictures.

    python carousel.py deck.json                               # check the copy only, no browser
    python carousel.py deck.json --out outputs/my-post         # check, then write the pictures
    python carousel.py deck.json --out outputs/my-post --theme ~/.claude/vibe-studio/carousel-theme.json

deck.json (see ../assets/deck-example.json):
    {"handle": "@yourpage", "theme": {...}, "caption": "...",
     "slides": [{"role": "cover", "title": "...", "text": "...", "image": "still.png", "alt": "..."}, ...]}

role is cover, stake, idea, recap or cta. Without one: first = cover, second = stake, last = cta, the rest
= idea. A recap without "items" lists the idea titles. "\\n" in a text starts a new line. image paths are
relative to the deck; image_at is "full" (behind the words, the cover's default) or "top".

theme: bg, ink, muted, accent (hex colours), logo (picture), logo_at "top-left" or "top-right", bar (a line
of text along the bottom instead of the handle). --theme FILE holds the page's own look; the deck's theme
wins where both set a key.

--out writes slide-01.png ... (1080x1350), sheet.png (every slide, with the cover at profile-grid size
first), carousel.html and post.txt (caption and alt text). Exit 1 when a FAIL is left.

The slide structure and copy limits are adapted from ig-carousel in instagram-agent-skill by Jake
Schincariol (MIT, ../LICENSE-instagram-agent-skill). The Thai measures, the checks and the builder are new.
"""
import argparse
import base64
import html
import json
import mimetypes
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILLS = ROOT.parent
sys.path.insert(0, str(SKILLS / 'shorts/scripts'))
import caption as cap  # noqa: E402
import clipread as cr  # noqa: E402

W, H = 1080, 1350
MAX_ITEMS = 20                    # Instagram's documented limit
ROLES = ('cover', 'stake', 'idea', 'recap', 'cta')
COVER_WORDS, TITLE_WORDS, TEXT_WORDS = 6, 7, 25
MIN_PX = 32                       # smallest type on a slide: a phone shows it at about a third of this
THEME = dict(bg='#14171c', ink='#ffffff', muted='#b8c0cc', accent='#ffc14d', logo='', logo_at='top-left', bar='')
FONTS = SKILLS / 'vibe-video/assets/fonts'


def load(path, theme_path=None):
    path = pathlib.Path(path)
    deck = json.loads(path.read_text(encoding='utf-8-sig'))
    slides = deck.get('slides') or []
    theme = dict(THEME)
    if theme_path:
        file = pathlib.Path(theme_path).expanduser()
        own = json.loads(file.read_text(encoding='utf-8-sig'))
        if own.get('logo'):
            own['logo'] = str(file.parent / own['logo'])
        theme.update(own)
    own = dict(deck.get('theme') or {})
    if own.get('logo'):
        own['logo'] = str(path.parent / own['logo'])
    theme.update(own)
    for i, s in enumerate(slides):
        s.setdefault('role', 'cover' if i == 0 else 'cta' if i == len(slides) - 1 else 'stake' if i == 1 else 'idea')
        if s.get('image'):
            s['image'] = str(path.parent / s['image'])
    ideas = [s.get('title', '') for s in slides if s['role'] == 'idea']
    for s in slides:
        if s['role'] == 'recap' and not s.get('items'):
            s['items'] = [t for t in ideas if t]
    return dict(deck, slides=slides, theme=theme)


def words_on(s):
    return '\n'.join([s.get('title', ''), s.get('text', ''), *s.get('items', [])]).strip()


def contrast(a, b):
    def light(c):
        c = c.lstrip('#')
        c = ''.join(x * 2 for x in c) if len(c) == 3 else c
        v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    hi, lo = sorted((light(a), light(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def check(deck):
    """Everything that can be judged from the copy, as (level, slide number or 0, message)."""
    slides, theme, out = deck['slides'], deck['theme'], []
    add = lambda level, n, msg: out.append((level, n, msg))  # noqa: E731
    roles = [s['role'] for s in slides]
    n = len(slides)
    if n < 2 or n > MAX_ITEMS:
        add('FAIL', 0, f'{n} slides; a carousel takes 2 to {MAX_ITEMS}')
    elif n < 5:
        add('WARN', 0, f'{n} slides; under 5 there is little to swipe for, one picture may do')
    elif n > 10:
        add('WARN', 0, f'{n} slides; 6 to 10 get finished, consider two posts')
    for i, r in enumerate(roles, 1):
        if r not in ROLES:
            add('FAIL', i, f'unknown role "{r}"; use {", ".join(ROLES)}')
    if not slides:
        return out
    if roles[0] != 'cover' or roles.count('cover') != 1:
        add('FAIL', 1, 'slide 1, and only slide 1, is the cover')
    if roles[-1] != 'cta':
        add('WARN', n, 'the last slide asks for nothing; end on one action or one question')
    if roles.count('idea') >= 3 and 'recap' not in roles:
        add('WARN', 0, 'no recap; the slide with the whole list is the one people save and send')
    for i, s in enumerate(slides, 1):
        title, text, role = s.get('title', ''), s.get('text', ''), s['role']
        if not words_on(s):
            add('FAIL', i, 'no words on it')
            continue
        limit = COVER_WORDS if role == 'cover' else TITLE_WORDS
        if cr.word_estimate(title) > limit:
            add('WARN', i, f'headline is about {cr.word_estimate(title)} words; keep it to {limit}')
        if cr.word_estimate(text) > TEXT_WORDS:
            add('WARN', i, f'about {cr.word_estimate(text)} words under the headline; over {TEXT_WORDS} is two slides')
        if s.get('image') and not pathlib.Path(s['image']).is_file():
            add('FAIL', i, f'picture not found: {s["image"]}')
    cover = slides[0]
    if n > 1:
        rest = '\n'.join(words_on(s) for s in slides[1:])
        kept = cr.numbers(rest) | {str(roles.count('idea'))}
        for num in sorted(cr.numbers(words_on(cover)) - kept):
            add('WARN', 1, f'the cover says {num}, and no later slide does ({roles.count("idea")} idea slides)')
        same = cr.repeats(words_on(cover), words_on(slides[1]), min_run=12)
        if same and cr.cells(same) >= 12:
            add('WARN', 2, f'repeats the cover ("{same}"); slide 2 can be shown on its own, so give it its own point')
    if not cover.get('alt'):
        add('WARN', 1, 'no alt text; write what the picture shows for screen readers')
    if roles[-1] == 'cta':
        asks = cap.find_asks(words_on(slides[-1]))
        if len(asks) > 1:
            add('WARN', n, f'{len(asks)} asks ({", ".join(asks)}); keep one')
        elif not asks:
            add('NOTE', n, 'no action or question recognised here; check that it asks for one thing')
    if not (deck.get('handle') or theme['bar']):
        add('WARN', 0, 'no handle; screenshots travel without the page name')
    for key in ('ink', 'muted', 'accent'):
        try:
            ratio = contrast(theme[key], theme['bg'])
        except (ValueError, IndexError):
            add('FAIL', 0, f'theme {key} or bg is not a hex colour')
            continue
        if ratio < 4.5:
            add('FAIL', 0, f'theme {key} on bg has contrast {ratio:.1f}:1; text needs 4.5:1')
    if theme['logo'] and not pathlib.Path(theme['logo']).is_file():
        add('FAIL', 0, f'logo not found: {theme["logo"]}')
    return out


def data_uri(path):
    path = pathlib.Path(path)
    kind = 'font/woff2' if path.suffix == '.woff2' else mimetypes.guess_type(path.name)[0] or 'image/png'
    return f'data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}'


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#777}
.slide{position:relative;width:1080px;height:1350px;overflow:hidden;background:var(--bg);color:var(--ink);
  font-family:Kanit,sans-serif;font-weight:500;display:flex;flex-direction:column;--k:1;--t:1}
.pic{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.shade{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,.35),rgba(0,0,0,.45) 40%,rgba(0,0,0,.82))}
.over{color:#fff}.over .text{color:#fff}
.top{width:100%;height:620px;object-fit:cover;flex:none}
.head{position:relative;flex:none;height:150px;padding:56px 120px 0;display:flex}
.head.right{justify-content:flex-end}
.head img{height:76px;max-width:360px;object-fit:contain}
.main{position:relative;flex:1;min-height:0;padding:0 120px;display:flex;flex-direction:column;justify-content:center}
.over .main{justify-content:flex-end;padding-bottom:36px}
.haspic .head{position:absolute;inset:0 0 auto}
.box{display:flex;flex-direction:column;gap:calc(40px*var(--k));overflow-wrap:break-word}
h1,h2{font-weight:800;text-wrap:balance}
h1{font-size:calc(152px*var(--k)*var(--t));line-height:1.26}
h2{font-size:calc(104px*var(--k)*var(--t));line-height:1.3}
h1 span,h2 span{display:inline-block}
.text{font-size:calc(60px*var(--k));line-height:1.5;color:var(--muted);text-wrap:pretty}
.cover .text{color:var(--accent)}
.stake .text,.cta .text{color:var(--ink)}
.num{font-weight:800;font-size:calc(170px*var(--k));line-height:1;color:var(--accent)}
.haspic .num{font-size:calc(96px*var(--k))}
ol{list-style:none;display:flex;flex-direction:column;gap:calc(26px*var(--k))}
li{display:flex;gap:28px;font-size:calc(60px*var(--k));line-height:1.35}
li b{font-weight:800;color:var(--accent);min-width:1.1em}
.foot{position:relative;flex:none;height:130px;padding:20px 120px 0;display:flex;justify-content:space-between;
  font-size:32px;color:var(--muted)}
.over .foot{color:#fff}
"""

FIT = """() => [...document.querySelectorAll('.slide')].map(s => {
  const main = s.querySelector('.main'), box = s.querySelector('.box');
  const over = () => box.offsetHeight > main.clientHeight || box.scrollWidth > box.clientWidth + 1;
  // first a slightly smaller headline that keeps each phrase on one line; if that is not enough, let it wrap
  const wraps = () => [...box.querySelectorAll('h1 span,h2 span')].some(
    e => e.offsetHeight > 1.6 * parseFloat(getComputedStyle(e).lineHeight));
  let t = 1, k = 1;
  while (wraps() && t > .77) { t -= .04; s.style.setProperty('--t', t); }
  if (wraps()) s.style.setProperty('--t', 1);
  while (over() && k > .56) { k -= .04; s.style.setProperty('--k', k); }
  const px = [...box.querySelectorAll('h1,h2,.text,li')].map(e => parseFloat(getComputedStyle(e).fontSize));
  return {scale: Math.round(k * 100) / 100, overflow: over(), smallest: Math.min(...px)};
})"""


def page(deck):
    esc = lambda t: html.escape(t).replace('\n', '<br>')  # noqa: E731
    # A headline breaks at its spaces first: Thai puts spaces between phrases, not words
    phrases = lambda t: '<br>'.join(' '.join(f'<span>{html.escape(x)}</span>' for x in l.split()) for l in t.split('\n'))  # noqa: E731
    t, slides = deck['theme'], deck['slides']
    faces = ''.join(
        f"@font-face{{font-family:Kanit;font-weight:{w};src:url({data_uri(FONTS / f'kanit-{sub}-{w}-normal.woff2')}) format('woff2');unicode-range:{rng}}}"
        for w in (500, 800)
        for sub, rng in (('thai', 'U+0E01-0E5B,U+200C-200D,U+25CC'), ('latin', 'U+0000-00FF,U+2000-206F,U+20AC,U+2122')))
    logo = f'<img src="{data_uri(t["logo"])}" alt="">' if t['logo'] else ''
    out, idea = [], 0
    for i, s in enumerate(slides, 1):
        role, pic = s['role'], s.get('image')
        at = s.get('image_at') or ('full' if role == 'cover' else 'top')
        over = bool(pic) and at == 'full'
        parts = []
        if role == 'idea':
            idea += 1
            parts.append(f'<div class="num">{idea}</div>')
        tag = 'h1' if role == 'cover' else 'h2'
        if s.get('title'):
            parts.append(f'<{tag}>{phrases(s["title"])}</{tag}>')
        if s.get('text'):
            parts.append(f'<div class="text">{esc(s["text"])}</div>')
        if s.get('items'):
            parts.append('<ol>' + ''.join(f'<li><b>{j}</b><span>{esc(x)}</span></li>' for j, x in enumerate(s['items'], 1)) + '</ol>')
        classes = ' '.join(['slide', role, 'over' if over else '', 'haspic' if pic and not over else '']).split()
        picture = '' if not pic else (f'<img class="pic" src="{data_uri(pic)}" alt=""><div class="shade"></div>' if over
                                      else f'<img class="top" src="{data_uri(pic)}" alt="">')
        out.append(f'<section class="{" ".join(classes)}" aria-label="{html.escape(s.get("alt", ""), quote=True)}">{picture}'
                   f'<div class="head{" right" if t["logo_at"] == "top-right" else ""}">{logo}</div>'
                   f'<div class="main"><div class="box">{"".join(parts)}</div></div>'
                   f'<div class="foot"><span>{esc(t["bar"] or deck.get("handle", ""))}</span><span>{i}/{len(slides)}</span></div></section>')
    colours = ';'.join(f'--{k}:{t[k]}' for k in ('bg', 'ink', 'muted', 'accent'))
    return (f'<!doctype html><html lang="th"><meta charset="utf-8"><title>carousel</title>'
            f'<style>{faces}:root{{{colours}}}{CSS}</style><body>{"".join(out)}</body></html>')


def build(deck, out):
    """Write the page and one PNG per slide. Returns findings about how the words fit."""
    from PIL import Image
    from playwright.sync_api import sync_playwright
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('slide-*.png'):      # a shorter deck must not leave slides of the longer one behind
        old.unlink()
    file = out / 'carousel.html'
    file.write_text(page(deck), encoding='utf-8')
    shots, notes = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        tab = browser.new_page(viewport=dict(width=W, height=H))
        tab.goto(file.resolve().as_uri())
        tab.evaluate('document.fonts.ready.then(() => true)')
        fits = tab.evaluate(FIT)
        for i, el in enumerate(tab.query_selector_all('.slide'), 1):
            shots.append(out / f'slide-{i:02d}.png')
            el.screenshot(path=str(shots[-1]))
        browser.close()
    for i, f in enumerate(fits, 1):
        if f['overflow'] or f['smallest'] < MIN_PX - .5:
            notes.append(('FAIL', i, f'too much text: the words do not fit at {MIN_PX}px; split the slide'))
        elif f['scale'] < .8:
            notes.append(('WARN', i, f'type shrank to {f["scale"]:.0%} to fit; fewer words would read better'))
    thumb, gap, cols = (360, 450), 20, 4
    rows = -(-(len(shots) + 1) // cols)
    sheet = Image.new('RGB', (cols * (thumb[0] + gap) + gap, rows * (thumb[1] + gap) + gap), '#777777')
    for j, (shot, size) in enumerate([(shots[0], (130, 162)), *((s, thumb) for s in shots)]):
        with Image.open(shot) as im:
            sheet.paste(im.convert('RGB').resize(size, Image.LANCZOS),
                        (gap + (j % cols) * (thumb[0] + gap), gap + (j // cols) * (thumb[1] + gap)))
    sheet.save(out / 'sheet.png')
    alts = [f'{i}. {s["alt"]}' for i, s in enumerate(deck['slides'], 1) if s.get('alt')]
    (out / 'post.txt').write_text('\n'.join([(deck.get('caption') or '').strip(), '', 'ALT TEXT', *alts]) + '\n', encoding='utf-8')
    return notes


def show_copy(deck):
    print(f"\n  CAROUSEL  {len(deck['slides'])} slides\n")
    for i, s in enumerate(deck['slides'], 1):
        lines = [x for x in words_on(s).split('\n') if x]
        print(f"  {i:>2}  {s['role']:<6} {lines[0] if lines else ''}")
        for x in lines[1:]:
            print(f"             {x}")


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):           # Windows consoles are not UTF-8 by default
        sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Check a carousel and build its pictures.')
    ap.add_argument('deck'); ap.add_argument('--out'); ap.add_argument('--theme')
    a = ap.parse_args(argv)
    deck = load(a.deck, a.theme)
    show_copy(deck)
    found = check(deck)
    if deck.get('caption'):
        r = cap.analyse(deck['caption'])
        found += [(c['status'], 0, f"caption {c['check']}: {c['detail']}") for c in r['checks'] if c['status'] != 'PASS']
    else:
        found.append(('NOTE', 0, 'no caption in the deck; write it and check it with shorts/scripts/caption.py'))
    failed = any(level == 'FAIL' for level, _, _ in found)
    if a.out and not failed:
        found += build(deck, a.out)
    print()
    for level, i, msg in found:
        print(f"  {level:<5} {'slide ' + str(i) if i else 'deck':<9} {msg}")
    if a.out:
        print('\n  ' + (f'pictures not written: fix every FAIL first' if failed else f'wrote {a.out}: look at sheet.png before posting'))
    print()
    return int(any(level == 'FAIL' for level, _, _ in found))


if __name__ == '__main__':
    sys.exit(main())
