#!/usr/bin/env python3
"""retention.py - read an audience-retention export for a short clip and name the shot people left at.

    python retention.py retention.csv --duration 20
    python retention.py retention.csv --duration 20 --clip clip.src.html --timeline out/voices/timeline.json
    python retention.py retention.csv --duration 20 --viewed 58          # Shorts: "viewed" vs swiped away, in %
    python retention.py retention.csv --json

The CSV is YouTube Studio's audience-retention download (a video -> Analytics -> Engagement -> the
retention chart -> download) or any two-column export: a position (percent of the clip, or seconds)
and the percentage still watching. TikTok and Instagram show the same curve in their apps; type the
points into a two-column CSV if they will not export it.

Four different problems, with four different fixes:

  SWIPE      Shorts only: the share who swiped away before the clip counted as viewed (--viewed).
             A low "viewed" is decided by the first frame and the package, before the curve starts.
  HOOK LEAK  what was lost in the first 3 s (first 30 s for clips over 3 minutes). Fix the hook.
  CLIFFS     single steep drops: a moment. With --clip the tool names the SHOT and the LINE on screen
             at that second, which is what makes the report something to act on.
  SLIDE      the steady bleed across the middle: pacing. Cut shots, do not rewrite the story.

Retention above 100 % on a short clip means people watched part of it again or let it loop. The
tool reports where it rises, because a rewatch point is the strongest thing in the clip.

Adapted from retention.py in youtube-agent-skill by Jake Schincariol (MIT, ../LICENSE-youtube-agent-skill).
The 3-second hook window, the swipe-away input, the loop / rewatch reading and naming the shot and
line from the vibe-video page are new.
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clipread as cr  # noqa: E402


def load_csv(path):
    """Rows of (position, retention) and whether the header says the position is a percentage."""
    rows, header = [], ''
    with open(path, newline='', encoding='utf-8-sig', errors='replace') as fh:
        for r in csv.reader(fh):
            if r and not rows and not header and not any(ch.isdigit() for ch in (r[0] if r else '')):
                header = ','.join(r).lower()
                continue
            nums = []
            for c in r:
                c = c.strip().replace('%', '').replace(',', '')
                try:
                    nums.append(float(c))
                except ValueError:
                    pass
            if len(nums) >= 2:
                rows.append((nums[0], nums[1]))
    rows.sort()
    first = header.split(',')[0] if header else ''
    return rows, ('%' in first or 'percent' in first or 'ratio' in first) if first else None


def read(rows, duration=None, shots=None, caps=None, viewed=None, percent=None):
    if len(rows) < 6:
        raise ValueError('need at least 6 data points from the csv')
    xs = [r[0] for r in rows]; ys = [r[1] for r in rows]
    if max(xs) > 100.5:
        pct_axis = False
    elif percent is not None:
        pct_axis = percent
    elif duration and abs(max(xs) - duration) < 1.5 and duration < 99:
        pct_axis = False            # the positions end where the clip does: they are seconds
    else:
        pct_axis = True
    if max(xs) <= 1.0 and pct_axis:  # a 0-1 ratio axis
        xs = [x * 100 for x in xs]; rows = [(x * 100, y) for x, y in rows]
    def sec(x):
        return x / 100.0 * duration if (pct_axis and duration) else (x if not pct_axis else None)
    window = 3.0 if (duration or 0) <= 180 else 30.0
    start = ys[0] or 100.0
    in_hook = [y for x, y in rows if (sec(x) if sec(x) is not None else x / 100 * 10) <= window + 1e-6]
    hook_end = in_hook[-1] if in_hook else start
    hook_leak = max(0.0, start - hook_end)
    drops = []
    for i in range(1, len(rows)):
        d = ys[i - 1] - ys[i]
        span = (xs[i] - xs[i - 1]) or 1
        drops.append((d / span, xs[i - 1], xs[i], d))
    rises = [(xs[i - 1], xs[i], ys[i] - ys[i - 1]) for i in range(1, len(rows)) if ys[i] - ys[i - 1] > .8]
    cliffs = []
    for rate, a, b, d in sorted(drops, reverse=True)[:5]:
        if d <= .8:
            continue
        at = sec(a)
        c = dict(start=round(a, 2), end=round(b, 2), lost=round(d, 2), at_seconds=None if at is None else round(at, 2))
        if at is not None and shots:
            i = next((k for k, s in enumerate(shots) if s['start'] <= at + .05 < s['end']), None)
            if i is not None:
                c['shot'] = i + 1
            on = [x['text'] for x in (caps or []) if x['start'] - .3 <= at <= x['end'] + .3]
            if on:
                c['said'] = ' / '.join(on)[:120]
        cliffs.append(c)
    mid = [max(0.0, r[3]) / ((r[2] - r[1]) or 1) for r in drops if (sec(r[1]) or 0) > window]  # a rewatch rise is not negative slide
    slide = sum(mid) / len(mid) if mid else 0
    loops = [dict(at_seconds=None if sec(a) is None else round(sec(a), 2), gained=round(g, 2)) for a, b, g in rises]
    verdict = 'healthy' if hook_leak < 20 else 'leaking' if hook_leak < 35 else 'severe'
    biggest = 'hook'
    if viewed is not None and viewed < 60:
        biggest = 'swipe'
    elif hook_leak < 20:
        biggest = 'cliff' if cliffs and cliffs[0]['lost'] >= 6 else 'slide' if slide > .8 else 'none'
    return dict(points=len(rows), start=start, end=ys[-1], over_100=max(ys) > 100.5, window_seconds=window,
                hook_leak=round(hook_leak, 2), hook_verdict=verdict, cliffs=cliffs, slide_per_unit=round(slide, 3),
                rewatch=loops, viewed=viewed, biggest=biggest)


ADVICE = {
    'swipe': 'Most of the feed swiped before the clip counted. The first frame and the package decide that: '
             'run package.py and pace.py, and look at frame 0 with sound off.',
    'hook': 'The first 3 s leak. Re-score the hook line with hookscore.py and fix its weakest property; '
            'check pace.py for a fade-in or a wide first shot.',
    'cliff': 'One moment loses people: open that shot in the page and give it a turn, cut it, or move the line.',
    'slide': 'A steady bleed is pacing: shorten the longest shots (pace.py SHOTS), do not rewrite the story.',
    'none': 'The curve is healthy. If views are low, the problem is the package (title, cover), not the clip.',
}


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    def opt(name, cast=str):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return cast(v)
        return None
    as_json = '--json' in a; a = [x for x in a if x != '--json']
    duration, clip, tl_path, viewed = opt('--duration', float), opt('--clip'), opt('--timeline'), opt('--viewed', float)
    if not a or not os.path.exists(a[0]):
        print(__doc__); return 2
    shots = caps = None
    if clip:
        src = cr.load_page(clip); cr.say_unread(src)
        shots = cr.shots(src)
        tl = cr.timeline(tl_path) if tl_path else None
        caps = tl['captions'] if tl and tl['captions'] else cr.plain_caption_times(shots)
        if duration is None and shots:
            duration = shots[-1]['end']
    try:
        rows, percent = load_csv(a[0])
        r = read(rows, duration, shots, caps, viewed, percent)
    except ValueError as e:
        print(e); return 1
    if as_json:
        print(json.dumps(r, ensure_ascii=False, indent=1)); return 0
    print(f"\n  {a[0]}   {r['points']} points   {r['start']:.1f}% -> {r['end']:.1f}%\n")
    if viewed is not None:
        print(f"  SWIPE       {viewed:.0f}% viewed, {100 - viewed:.0f}% swiped away   [{'low' if viewed < 60 else 'ok'}]")
    print(f"  HOOK LEAK   {r['hook_leak']:.1f}% lost in the first {r['window_seconds']:.0f} s   [{r['hook_verdict']}]")
    print('  CLIFFS')
    for c in r['cliffs']:
        where = f"{c['at_seconds']:.1f}s" if c['at_seconds'] is not None else f"{c['start']}%"
        extra = (f"   shot {c['shot']}" if 'shot' in c else '') + (f'   "{c["said"]}"' if 'said' in c else '')
        print(f"    -{c['lost']:5.1f}%  at {where:>7}{extra}")
    if not r['cliffs']:
        print('    none steeper than 0.8 points: the loss is slide, not moments')
    print(f"  SLIDE       {r['slide_per_unit']:.3f} points per unit across the middle")
    if r['rewatch']:
        pts = ', '.join(f"{x['at_seconds']}s" if x['at_seconds'] is not None else '?' for x in r['rewatch'][:4])
        print(f"  REWATCH     the curve rises at {pts}: people went back or looped. Keep whatever is there.")
    if r['over_100']:
        print('              retention passes 100 %: the clip is being replayed, the best sign a short clip gets')
    print(f"\n  biggest leak: {r['biggest']}. {ADVICE[r['biggest']]}\n")
    return 0


if __name__ == '__main__':
    sys.exit(main())
