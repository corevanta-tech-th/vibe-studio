#!/usr/bin/env python3
"""package.py - lint a clip's title, cover text, post caption and hashtags as ONE package.

    python package.py --title "เงินเดือนหายใน 1 วัน" --cover "฿0"
    python package.py titles.txt --cover "฿0"                  # one title per line, ranked
    python package.py --title "..." --cover "..." --caption "first line of the post" --tags "#เงินเดือน #ออมเงิน"
    python package.py --title "..." --clip clip.src.html --timeline out/voices/timeline.json   # promise check
    python package.py --title "..." --queries "เงินเดือนหมดเร็ว|เก็บเงินไม่อยู่" --json

On a vertical feed the viewer sees the cover frame, the title or the first line of the caption, and
the hook's overlay, all at once and for about a second. They are one unit. Writing them separately is
why half that space says the same thing twice. Checks, all Thai-aware (Thai vowels and tone marks
take no width, so a Thai title is measured in on-screen cells, not len()):

  length      YouTube's hard title limit is 100 characters; a phone feed shows about 40 cells
  front       the subject is in the first ~12 cells, not after an intro or a channel name
  concrete    a number, a time, a place or a name; vague words ("สุดยอด", "ห้ามพลาด") flagged
  shouting    more than two all-caps words, or "!!!"
  cover       at most 3 words or ~12 Thai cells; says what the title does not (no repeat)
  overlay     the hook overlay in the first frame does not repeat the title either
  promise     every number in the title or cover appears in the clip, and the title shares words
              with what the clip says in its first 3 s (confirm the click; never promise what is not there)
  caption     the first line works on its own (TikTok and Reels cut the rest), 3-5 hashtags;
              YouTube ignores every hashtag on a video that has more than 60, Instagram allows 5
              (the full Instagram caption, with the part shown before "more", is caption.py's job)
  queries     each search query you want the clip found by has its words in the title or first line

Adapted from title.py in youtube-agent-skill by Jake Schincariol (MIT, ../LICENSE-youtube-agent-skill),
merged with the description and query test of yt-seo. The Thai measures, the overlay and promise
checks against the clip, and the caption and hashtag rules for vertical feeds are new.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clipread as cr  # noqa: E402

HARD, FEED, FRONT = 100, 40, 12
VAGUE_TH = ['สุดยอด', 'ห้ามพลาด', 'ขั้นเทพ', 'โคตร', 'ปังมาก', 'เด็ดมาก', 'อลังการ', 'มหัศจรรย์', 'เหลือเชื่อ', 'ช็อก',
            'ช็อค', 'สุดๆ', 'เปลี่ยนชีวิต', 'เยอะมาก', 'ต้องดู', 'ดูให้จบ', 'คลิปนี้']
VAGUE_EN = {'amazing', 'incredible', 'insane', 'crazy', 'huge', 'massive', 'ultimate', 'best', 'powerful', 'secret',
            'revolutionary', 'mindblowing', 'epic', 'perfect', 'complete', 'everything'}
FILLER_FRONT = re.compile(r'^\s*(คลิปนี้|วันนี้|สวัสดี|ep\.?\s?\d+|ตอนที่\s?\d+|\[[^\]]*\]|【[^】]*】)', re.I)
CONCRETE = ['บาท', '฿', 'วินาที', 'นาที', 'ชั่วโมง', 'วัน', 'เดือน', 'ปี', 'โมง', 'ทุ่ม', 'กรุงเทพ', 'BTS', 'MRT', 'LINE']


def check(title, cover=None, overlay=None, caption=None, tags=None, clip_said='', hook_said='', queries=()):
    t = title.strip(); n = len(t); w = cr.cells(t)
    issues, good = [], []
    if n > HARD:
        issues.append(('length', f'{n} characters; YouTube stops at {HARD}'))
    if w > FEED:
        head = ''
        for ch in t:
            if cr.cells(head + ch) > FEED:
                break
            head += ch
        issues.append(('feed', f'a phone feed shows about "{head.strip()}…"; check the subject survives the cut'))
    else:
        good.append(f'{w} cells, inside the ~{FEED}-cell phone cut')
    front = ''
    for ch in t:
        if cr.cells(front + ch) > FRONT:
            break
        front += ch
    if FILLER_FRONT.search(t):
        issues.append(('front', f'opens with "{FILLER_FRONT.search(t).group(0).strip()}"; put the subject first'))
    caps = [x for x in t.split() if len(x) > 2 and x.isascii() and x.isupper()]
    if len(caps) > 2 or '!!!' in t:
        issues.append(('shouting', 'more than two all-caps words or "!!!" reads as spam'))
    vague = [v for v in VAGUE_TH if v in t] + [x for x in re.findall(r'[a-z]+', t.lower()) if x in VAGUE_EN]
    if vague:
        issues.append(('vague', f"{', '.join(sorted(set(vague)))}: swap for a number, a time or a name"))
    nums = cr.numbers(t)
    if nums or any(c in t for c in CONCRETE):
        good.append('carries something concrete' + (f" ({', '.join(sorted(nums)[:3])})" if nums else ''))
    else:
        issues.append(('concrete', 'no number, time, place or name: the most reliable single fix'))
    if t.endswith(('?', '？')):
        good.append('open question')
    if cover:
        rep = cr.repeats(t, cover, min_run=4)
        if rep:
            issues.append(('cover-repeat', f'cover repeats the title on "{rep}"; the cover should say what the title does not'))
        else:
            good.append('cover and title say different things')
        cw, cc = len(cover.split()), cr.cells(cover)
        if cw > 3 or cc > 14:
            issues.append(('cover-size', f'cover text is {cc} cells / {cw} words; at feed size keep it to 3 words or ~12 Thai cells'))
    if overlay and overlay != cover:
        rep = cr.repeats(t, overlay, min_run=4)
        if rep:
            issues.append(('overlay-repeat', f'the first-frame overlay repeats the title on "{rep}"'))
    if clip_said:
        missing = sorted((cr.numbers(t) | (cr.numbers(cover) if cover else set())) - cr.numbers(clip_said))
        if missing:
            issues.append(('promise', f"{', '.join(missing)} is in the package but never in the clip; don't promise what the clip does not say"))
        if hook_said and not cr.repeats(t, hook_said, min_run=3) and not (cr.numbers(t) & cr.numbers(hook_said)):
            issues.append(('confirm', 'the title shares no word or number with the first 3 s of the clip; the hook should confirm the click'))
    if caption is not None:
        first = caption.strip().splitlines()[0] if caption.strip() else ''
        if not first:
            issues.append(('caption', 'no caption first line; it is the only line TikTok and Reels show before "more"'))
        elif cr.cells(first) > 70:
            issues.append(('caption', f'the first caption line is {cr.cells(first)} cells; feeds cut it short, so lead with the point'))
        elif cr.repeats(t, first, min_run=8) and cr.compact(first) == cr.compact(t):
            issues.append(('caption', 'the caption first line is the title again; add what the clip gives them'))
    tag_list = cr.HASHTAG.findall(tags or '') + cr.HASHTAG.findall(caption or '')
    if tags is not None or tag_list:
        k = len(set(tag_list))
        if k > 60:
            issues.append(('hashtags', f'{k} hashtags: YouTube ignores all hashtags on a video with more than 60'))
        elif k > 5:
            issues.append(('hashtags', f'{k} hashtags; Instagram allows 5 per post, and 3-5 that name the topic and the viewer do the work anywhere'))
        elif k == 0:
            issues.append(('hashtags', 'no hashtags; add 3-5 for the topic and the viewer'))
        else:
            good.append(f'{k} hashtags')
    for q in queries:
        surface = cr.compact(t + ' ' + ((caption or '').splitlines()[0] if caption else ''))
        miss = []
        for p in [p for p in re.split(r'\s+', q.strip()) if p]:
            c = cr.compact(p)
            if cr.THAI.search(c) and len(c) > 4:   # Thai has no spaces: compare letter pairs
                pairs = {c[i:i + 2] for i in range(len(c) - 1)}
                if sum(1 for x in pairs if x in surface) < .8 * len(pairs):
                    miss.append(p)
            elif c not in surface:
                miss.append(p)
        if miss:
            issues.append(('query', f'"{q}": {", ".join(miss)} not in the title or first line'))
        else:
            good.append(f'carries the words of "{q}"')
    score = max(0, min(100, 100 - 13 * len(issues) + 4 * len(good)))
    return dict(title=t, cells=w, chars=n, score=score, issues=issues, good=good)


def show(r):
    print(f'\n  "{r["title"]}"')
    print(f"  {r['cells']} cells ({r['chars']} chars)   score {r['score']}/100")
    for k, m in r['issues']:
        print(f'    x  {k:<14} {m}')
    for m in r['good']:
        print(f'    ok                {m}')


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    def opt(name):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
        return None
    as_json = '--json' in a; a = [x for x in a if x != '--json']
    title, cover, overlay, caption, tags = opt('--title'), opt('--cover'), opt('--overlay'), opt('--caption'), opt('--tags')
    clip, tl_path, queries = opt('--clip'), opt('--timeline'), opt('--queries')
    clip_said = hook_said = ''
    if clip:
        src = cr.load_page(clip); cr.say_unread(src)
        tl = cr.timeline(tl_path) if tl_path else None
        clip_said = cr.clip_text(src, tl)
        caps = (tl['captions'] if tl and tl['captions'] else cr.plain_caption_times(cr.shots(src)))
        hook_said = ' '.join([c['text'] for c in caps if c['start'] < 3.0] +
                             [c['text'] for c in cr.cues(src) if c.get('text') and c['t'] is not None and c['t'] < 3.0])
        if overlay is None:
            pops = [c['text'] for c in cr.cues(src) if c['kind'] in ('textPop', 'caption') and c['t'] is not None and c['t'] < 3.0 and c['text']]
            overlay = pops[0] if pops else None
    if title:
        titles = [title]
    elif a and os.path.exists(a[0]):
        titles = [l for l in open(a[0], encoding='utf-8').read().splitlines() if l.strip()]
    else:
        print(__doc__); return 2
    qs = [q for q in (queries or '').split('|') if q.strip()]
    rows = [check(x, cover, overlay, caption, tags, clip_said, hook_said, qs) for x in titles]
    rows.sort(key=lambda r: -r['score'])
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=1)); return 0
    for r in rows:
        show(r)
    print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
