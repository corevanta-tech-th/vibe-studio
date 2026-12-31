#!/usr/bin/env python3
"""hookscore.py - score hook lines (Thai or English) before you build a clip around one.

    python hookscore.py hooks.txt                          # one candidate per line, ranked
    python hookscore.py --hook "เงินเดือนเพิ่งเข้าเมื่อวาน แล้วทำไมเหลือศูนย์บาท?"
    python hookscore.py hooks.txt --overlay "฿0" --audience "มนุษย์เงินเดือน"
    python hookscore.py --hook "..." --timeline out/voices/timeline.json   # real timing instead of an estimate
    python hookscore.py hooks.txt --channel ~/.claude/vibe-studio/channel.md --json
    python hookscore.py --story hooks.txt                  # fiction: only what can be measured, no score

Five properties, 0-100 each. The verdict is 60 % the mean and 40 % the weakest one, because a hook
with four strong properties and one dead one leaks at the dead one, and an average hides that.

  SPECIFIC  a number, a time, a name; no "สุดยอด", "เยอะมาก", no channel intro
  VIEWER    speaks to the viewer ("คุณ") or names who it is for (an audience word)
  STAKES    what it costs them, or what is in the way
  GAP       a question left open; a line that answers itself scores low
  FIT       said inside the 3-second hook window (estimated, or measured with --timeline)

Each line is also matched to one of the 21 formulas in ../references/hook-formulas.json and its
levers from hooks.md. With --overlay the tool checks the on-screen text is the other half of the gap,
not a copy of the line, and fits at feed size.

WHAT IT CAN AND CANNOT TELL YOU. It is a set of word patterns, not a model of viewers, and it has not
been calibrated against view data: it was tuned so most of the 21 example lines in hook-formulas.json land
WORKABLE or better and lazy openers ("นี่คือต้น พนักงานออฟฟิศธรรมดาคนหนึ่ง", "สวัสดีครับ วันนี้จะ...")
land WEAK. It knows words about money, work and "you", so it says nothing about a line from a story: use --story
for fiction. A line stuffed with its words scores well. It cannot tell which of two good hooks will win. A low score is a reason to look again;
a high score is not a promise.

Adapted from hookscore.py in youtube-agent-skill by Jake Schincariol (MIT, ../LICENSE-youtube-agent-skill):
the five-property panel and weakest-link verdict are his; the Thai patterns, the timing window, the
audience check, the overlay check and the formula levers are new for vibe-studio.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from thaitext import cells, numbers, spoken_seconds, repeats  # noqa: E402

FORMULAS = json.load(open(os.path.join(HERE, '..', 'references', 'hook-formulas.json'), encoding='utf-8'))['hooks']
LEVERS = {1: 'curiosity gap', 2: 'emotional mirror', 3: 'conflict', 4: 'relatability', 5: 'pattern + surprise', 6: 'three-act'}

HOOK_WINDOW = 3.0   # hooks.md: the line is finished by ~3 s
FIRST_WORDS = 1.0   # and the first words land by ~1 s

VAGUE_TH = ['สุดยอด', 'ที่สุด', 'ขั้นเทพ', 'เทพ', 'โคตร', 'ปังมาก', 'ห้ามพลาด', 'เด็ดมาก', 'อลังการ', 'มหัศจรรย์',
            'เหลือเชื่อ', 'ช็อก', 'ช็อค', 'สุดๆ', 'เปลี่ยนชีวิต', 'เยอะมาก', 'นิดหน่อย', 'มากมาย', 'ความลับ']
PLACES = ['กรุงเทพ', 'เชียงใหม่', 'ภูเก็ต', 'พัทยา', 'สยาม', 'สีลม', 'สุขุมวิท', 'อโศก', 'จตุจักร', 'เยาวราช', 'ขอนแก่น', 'หาดใหญ่']
# Everyday Thai moments the target viewer has lived (hooks.md lever 4). A story clip rarely says "คุณ";
# it puts the viewer in a moment they know instead, so these count towards VIEWER.
RELATABLE = ['เงินเดือน', 'สิ้นเดือน', 'ค่าไฟ', 'ค่าน้ำ', 'ค่าเช่า', 'BTS', 'MRT', 'วินมอไซค์', 'รถติด', 'ร้านสะดวกซื้อ',
             'เซเว่น', 'LINE', 'ไลน์', 'แอปธนาคาร', 'สลิป', 'โอนเงิน', 'หัวหน้า', 'เจ้านาย', 'ออฟฟิศ', 'OT', 'นาฬิกาปลุก',
             'กดปลุก', 'ตื่นมา', 'ห้องนอน', 'ป้า', 'ข้างบ้าน', 'ซอย', 'ตลาด', 'ส้มตำ', 'ข้าวเช้า', 'ค่าส่ง', 'ของออนไลน์', 'หม้อหุงข้าว']
VAGUE_EN = {'amazing', 'incredible', 'insane', 'crazy', 'huge', 'massive', 'game', 'changer', 'secret',
            'powerful', 'ultimate', 'best', 'revolutionary', 'mind', 'blowing', 'unbelievable', 'epic'}
FILLER_TH = ['สวัสดี', 'วันนี้เรา', 'วันนี้จะ', 'คลิปนี้จะ', 'กดติดตาม', 'กดไลก์', 'กดซับ', 'ฝากกด', 'แบบว่า', 'ประมาณว่า']
FILLER_EN = {'basically', 'actually', 'literally', 'just', 'really', 'very', 'guys', 'hey', 'welcome', 'subscribe', 'channel'}
INTRO = re.compile(r'^\s*(นี่คือ(?!สลิป|แชท|ข้อความ|บิล|ใบ)|ผมชื่อ|ฉันชื่อ|หนูชื่อ|เราชื่อ|สวัสดี|ยินดีต้อนรับ|คลิปนี้|วันนี้|hi\b|hey\b|hello\b|welcome\b|in this video)', re.I)
CONCRETE_TH = ['บาท', '฿', 'วินาที', 'นาที', 'ชั่วโมง', 'สัปดาห์', 'อาทิตย์', 'เดือน', 'ปี', 'โมง', 'ทุ่ม', 'ตีสาม', 'ตีห้า',
               'เมื่อวาน', 'พรุ่งนี้', 'เมื่อคืน', 'มกราคม', 'ธันวาคม', 'BTS', 'MRT', 'LINE']
CONCRETE_EN = re.compile(r'(\$\d|\d+\s?(second|minute|hour|day|week|month|year)s?\b|\b\d[\d,.]*\s?(%|k|m|x)\b)', re.I)
YOU_TH = ['คุณ', 'เธอ', 'แก', 'ตัวเอง']
YOU_EN = re.compile(r"\b(you|your|you're|youre|yourself)\b", re.I)
AUDIENCE = ['มนุษย์เงินเดือน', 'พนักงานออฟฟิศ', 'คนทำงาน', 'เด็กจบใหม่', 'นักศึกษา', 'นักเรียน', 'คนขายของ', 'แม่ค้า',
            'พ่อค้า', 'ฟรีแลนซ์', 'เจ้าของร้าน', 'พ่อแม่', 'คุณแม่', 'ทาสแมว', 'คนเลี้ยงแมว', 'สายกิน', 'เงินเดือน', 'ออฟฟิศ', 'หัวหน้า']
STAKE_TH = ['เสีย', 'หาย', 'หมด', 'พัง', 'เจ๊ง', 'ขาดทุน', 'โดน', 'หยุด', 'อย่า', 'ไม่เคย', 'พลาด', 'ตาย', 'แพง', 'โกง',
            'หลอก', 'ไล่ออก', 'สาย', 'ทัน', 'เหลือ', 'เกิน', 'ผิด', 'เหนื่อย', 'กิน', 'ก่อน', 'ระวัง', 'ศูนย์']
STAKE_EN = re.compile(r'\b(lose|lost|wasting|waste|quit|fail|broke|cost|risk|before|stop|never|die|dying|dead)\b', re.I)
GAP_TH = ['ทำไม', 'ยังไง', 'อย่างไร', 'อะไร', 'อันไหน', 'ไหน', 'ใคร', 'แต่', 'ไม่มีใคร', 'เกือบ', 'จนกระทั่ง', 'จริงๆ แล้ว',
          'ที่แท้', 'ไม่ใช่อย่างที่คิด', 'เหตุผล', 'ปรากฏว่า', 'ยกเว้น', 'เดี๋ยว', 'ทุกอย่างเปลี่ยน', 'ซ่อน', 'ข้างใน',
          'ไม่เหมือนเดิม', 'หรือเปล่า', 'จริงไหม', 'ล่ะ', 'ทุกที', 'ยังต้อง', 'เริ่มจาก', 'เดียว']
GAP_EN = re.compile(r'\b(why|how|what|which|until|before|but|nobody|almost|except|reason|actually)\b', re.I)
CLOSED = re.compile(r'(เพราะ|ก็เลย|ซึ่งทำให้|นั่นคือ|คำตอบคือ|\bbecause\b|\bso that\b|\bwhich means\b)', re.I)


# Thai has no spaces, so a listed word can turn up inside another one: กิน in เกิน, แก in แก้ว. A vowel written
# in front, or a vowel or tone mark right after, means it is a different word. The rest are named.
INSIDE = {'สาย': 'ไฟ|ตา|กิน|ชาร์จ|พาน|ยาง|น้ำ|ลม', 'ทัน': 'ที|ตแพทย์', 'แก': 'ง|น|ล้ง|ะ', 'หาย': 'ใจ', 'เธอ': None}
WORD = {}


def word(w):
    if w not in WORD:
        other = INSIDE.get(w)
        thai = re.match('[\u0e01-\u0e2e]', w)
        WORD[w] = re.compile(('(?<![เแโใไ])' if thai else '') + re.escape(w) + '(?![\u0e31\u0e34-\u0e3a\u0e47-\u0e4e])' + (f'(?!{other})' if other else ''))
    return WORD[w]


def hits(text, words):
    return sum(len(word(w).findall(text)) for w in words)


QUESTIONS = re.compile(r'ทำไม|ยังไง|อย่างไร|อะไร|อันไหน|ใคร|เมื่อไหร่|ที่ไหน|กี่|\b(?:why|how|what|which|who|when|where)\b', re.I)


def questions(t):
    return len({m.lower() for m in QUESTIONS.findall(re.sub('ไม่มีใคร|ใคร ?ๆ', '', t))})


def specific(t):
    n = len(numbers(t)) + hits(t, CONCRETE_TH) + hits(t, PLACES) + len(CONCRETE_EN.findall(t))
    vague = hits(t, VAGUE_TH) + sum(1 for w in re.findall(r'[a-z]+', t.lower()) if w in VAGUE_EN)
    filler = hits(t, FILLER_TH) + sum(1 for w in re.findall(r'[a-z]+', t.lower()) if w in FILLER_EN)
    s = 34 + min(n, 3) * 20 - vague * 16 - filler * 8 - (24 if INTRO.search(t) else 0)
    s += min(18, 6 * sum(1 for x in t.split()[1:] if x[:1].isupper() and x.isascii()))  # a named thing
    return max(0, min(100, s))


def viewer(t, audience):
    head = t[:max(12, len(t) // 3)]
    you = hits(t, YOU_TH) + len(YOU_EN.findall(t))
    named = [w for w in audience if hits(t, [w])]
    lived = [w for w in RELATABLE if hits(t, [w])]
    s = 26 + min(you, 2) * 22 + (26 if (hits(head, YOU_TH) or YOU_EN.search(head) or any(w in head for w in named)) else 0)
    s += 24 if named else 0
    s += min(len(lived), 2) * 18
    return max(0, min(100, s))


def stakes(t):
    n = hits(t, STAKE_TH) + len(STAKE_EN.findall(t))
    return max(0, min(100, 22 + min(n, 3) * 24 + (14 if numbers(t) else 0)))


def gap(t):
    n = hits(t, GAP_TH) + len(GAP_EN.findall(t))
    q = 16 if t.strip().endswith(('?', '？')) else 8 if t.strip().endswith(('…', '...')) else 0
    closed = -22 if CLOSED.search(t) else 0
    intro = -20 if INTRO.search(t) else 0
    two = -40 if questions(t) > 1 else 0      # one gap per hook
    return max(0, min(100, 30 + min(n, 3) * 20 + q + closed + intro + two))


def fit(seconds):
    if seconds <= 0:
        return 0
    if seconds < .6:
        return 60          # a lone "หยุด!" opens nothing
    if seconds <= HOOK_WINDOW - .2:
        return 100
    return max(10, round(100 - (seconds - (HOOK_WINDOW - .2)) * 45))


def classify(t):
    best, n_best = None, 0
    for f in FORMULAS:
        n = sum(1 for p in f['match'] if re.search(p, t, re.I))
        if n > n_best:
            best, n_best = f, n
    return best, n_best


FIX = {
    'SPECIFIC': 'swap one adjective for a number, a time or a name (฿0, 3 วัน, สี่ทุ่ม); drop any intro',
    'VIEWER': 'say "คุณ" early, or put one word that names who it is for (มนุษย์เงินเดือน, แม่ค้า...)',
    'STAKES': 'name what it costs them, or what is in the way of what they want',
    'GAP': 'cut the half that answers itself; end on the open question',
    'FIT': 'shorten it to what can be said by 3 s; move the rest to the overlay or shot 2',
}


def score(t, audience, seconds=None, starts=None):
    est = seconds if seconds is not None else spoken_seconds(t)
    end = (starts or 0) + est
    parts = {'SPECIFIC': specific(t), 'VIEWER': viewer(t, audience), 'STAKES': stakes(t),
             'GAP': gap(t), 'FIT': fit(end)}
    vals = list(parts.values())
    verdict = round(.6 * sum(vals) / len(vals) + .4 * min(vals))
    f, n = classify(t)
    return dict(hook=t.strip(), properties=parts, verdict=verdict, band=band(verdict),
                seconds=round(est, 2), timing='measured' if seconds is not None else 'estimated',
                formula=f['name'] if f else 'Unclassified', formula_th=f['th'] if f else '',
                levers=[LEVERS[x] for x in f['levers']] if f else [], matched=n,
                weakest=min(parts, key=parts.get))


def band(v):
    return 'STRONG' if v >= 68 else 'WORKABLE' if v >= 45 else 'WEAK'


def overlay_issues(line, overlay):
    issues = []
    rep = repeats(line, overlay, min_run=4)
    if rep:
        issues.append(f'overlay repeats the line ("{rep}"); make it the other half: the number, the stake or the viewer')
    w = len(overlay.split())
    c = cells(overlay)
    if w > 3 or c > 14:
        issues.append(f'overlay is {c} cells / {w} words; at feed size keep it to 3 words or about 12 Thai cells')
    return issues


def story_check(t, overlay=None, seconds=None, starts=None):
    """Fiction: the measurable faults only. Which line is best is for a reader, not for a word list."""
    est = seconds if seconds is not None else spoken_seconds(t)
    faults = []
    if (starts or 0) + est > HOOK_WINDOW:
        faults.append(f'ends at {(starts or 0) + est:.1f} s; the hook is over at {HOOK_WINDOW:.0f} s')
    if INTRO.search(t):
        faults.append('opens by introducing someone or the clip; start on what is happening')
    if CLOSED.search(t):
        faults.append('answers itself; cut the half that explains')
    if questions(t) > 1:
        faults.append('asks two questions; keep one')
    if overlay:
        faults += overlay_issues(t, overlay)
    return dict(hook=t.strip(), seconds=round(est, 2), timing='measured' if seconds is not None else 'estimated', faults=faults)


def channel_audience(path):
    words = []
    for line in open(os.path.expanduser(path), encoding='utf-8'):
        m = re.match(r'\s*[-*]?\s*(คำที่เรียกคนดู|audience words?)\s*:\s*(.+)', line, re.I)
        if m:
            words += [w.strip() for w in re.split(r'[,，、]', m.group(2)) if w.strip()]
    return words


def timeline_first(path):
    d = json.load(open(path, encoding='utf-8'))
    caps = sorted(d.get('captions', []), key=lambda c: c['start'])
    if not caps:
        return None
    first = caps[0]
    return dict(text=first['text'], start=first['start'], end=first['end'])


def report(r, overlay=None):
    print(f"\n  {r['hook']}")
    print(f"  {'-' * min(72, max(20, len(r['hook'])))}")
    for k, v in r['properties'].items():
        print(f'    {k:<9} {v:3d}  {"#" * (v // 5)}')
    print(f"    {'VERDICT':<9} {r['verdict']:3d}  {r['band']}")
    print(f"    said in   {r['seconds']:.1f} s ({r['timing']})" + (f", first words at {r['starts']:.2f} s" if r.get('starts') is not None else ''))
    if r['matched']:
        print(f"    formula   {r['formula']} / {r['formula_th']}  levers: {', '.join(r['levers'])}")
    else:
        print('    formula   none matched: that is usually a description, not a hook')
    print(f"    weakest   {r['weakest']} - {FIX[r['weakest']]}")
    for i in r.get('overlay_issues', []):
        print(f'    overlay   x {i}')
    for i in r.get('notes', []):
        print(f'    note      {i}')


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    def opt(name):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
        return None
    as_json = '--json' in a
    story = '--story' in a
    a = [x for x in a if x not in ('--json', '--story')]
    one, overlay, aud, chan, tl = opt('--hook'), opt('--overlay'), opt('--audience'), opt('--channel'), opt('--timeline')
    audience = list(AUDIENCE)
    if aud:
        audience += [w.strip() for w in aud.split(',') if w.strip()]
    if chan and os.path.exists(os.path.expanduser(chan)):
        audience += channel_audience(chan)
    measured = timeline_first(tl) if tl else None
    if one:
        lines = [one]
    elif a and os.path.exists(a[0]):
        lines = [l for l in open(a[0], encoding='utf-8').read().splitlines() if l.strip() and not l.startswith('#')]
    elif measured:
        lines = [measured['text']]
    else:
        print(__doc__); return 1
    if story:
        out = []
        for t in lines:
            use = measured if measured and measured['text'].strip() == t.strip() else None
            out.append(story_check(t, overlay, use['end'] - use['start'] if use else None, use['start'] if use else None))
        if as_json:
            print(json.dumps(out, ensure_ascii=False, indent=1)); return 0
        for r in out:
            print(f"\n  {r['hook']}\n    said in   {r['seconds']:.1f} s ({r['timing']})")
            for f in r['faults'] or ['nothing measurable is wrong']:
                print(f"    {'x' if r['faults'] else 'ok'} {f}")
        print('\n  No score for fiction. Write the question each line opens and choose by hooks.md, "Choose a story hook".\n')
        return 0
    out = []
    for t in lines:
        use = measured if measured and measured['text'].strip() == t.strip() else None
        r = score(t, audience, seconds=(use['end'] - use['start']) if use else None, starts=use['start'] if use else None)
        r['starts'] = use['start'] if use else None
        notes = []
        if use and use['start'] > FIRST_WORDS:
            notes.append(f"first words land at {use['start']:.2f} s; hooks.md wants them by ~{FIRST_WORDS:.0f} s")
        if questions(t) > 1:
            notes.append('asks two questions; keep one gap')
        if INTRO.search(t):
            notes.append('opens with who or what the clip is; start on the problem instead')
        if re.search(r'[0-9๐-๙]', t) and not use:
            notes.append('check every number is real (from the user or a source) before building on it')
        r['notes'] = notes
        if overlay:
            r['overlay_issues'] = overlay_issues(t, overlay)
        out.append(r)
    out.sort(key=lambda r: -r['verdict'])
    if as_json:
        print(json.dumps(out, ensure_ascii=False, indent=1)); return 0
    for r in out:
        report(r)
    if len(out) > 1:
        print(f"\n  winner: {out[0]['hook']}  ({out[0]['verdict']}, {out[0]['band']})")
        if len(out) > 2 and out[0]['verdict'] - out[1]['verdict'] < 5:
            print('  the top two are within 5 points: the score cannot choose between them; pick by the first frame you can build')
        print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
