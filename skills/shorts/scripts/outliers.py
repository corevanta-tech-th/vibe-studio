#!/usr/bin/env python3
"""outliers.py - rank short clips in a niche by how far each beat its OWN channel, then name the hook formula.

    python outliers.py collected.json
    python outliers.py collected.json --min 2.0 --shorts --json
    python outliers.py collected.json --mine "ชื่อช่องของเรา"      # where your own clips sit

Input is a list you collected from public listings, one object per clip:

    [{"channel": "...", "title": "...", "views": 412000, "url": "...", "duration": 34}, ...]

Raw views rank channel size, not ideas. A 400k clip on a channel that gets 2M a clip is a normal day;
the same 400k on a channel whose median is 30k is the idea worth studying. So every clip is scored as
a MULTIPLE OF ITS OWN CHANNEL'S MEDIAN, which needs at least four clips per channel; the tool skips
thinner channels and says so. --shorts keeps clips of 3 minutes or less.

Each title is matched to the 21 Thai and English hook formulas in
../../director/references/hook-formulas.json, with its levers. That is a judgement about the words on
screen, never a claim about why the clip got its views.

Collect by reading, not by signing in: `yt-dlp --flat-playlist -J <channel URL>/shorts` gives titles,
views and durations from the public listing; a hand-typed list works too. Never use the user's own
login or cookies to collect.

Adapted from swipe.py in youtube-agent-skill by Jake Schincariol (MIT, ../LICENSE-youtube-agent-skill).
The Thai formula bank, levers, the --shorts filter and --mine are new.
"""
import json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FORMULAS = json.load(open(os.path.join(HERE, '..', '..', 'director', 'references', 'hook-formulas.json'), encoding='utf-8'))['hooks']
LEVERS = {1: 'curiosity gap', 2: 'emotional mirror', 3: 'conflict', 4: 'relatability', 5: 'pattern + surprise', 6: 'three-act'}


def classify(title):
    best, n_best = None, 0
    for f in FORMULAS:
        n = sum(1 for p in f['match'] if re.search(p, title, re.I))
        if n > n_best:
            best, n_best = f, n
    return best


def rank(rows, lo=1.5, shorts=False, mine=None):
    if isinstance(rows, dict):
        rows = rows.get('videos', rows.get('entries', []))
    if shorts:
        rows = [r for r in rows if r.get('duration') is None or float(r.get('duration') or 0) <= 180]
    by = {}
    for r in rows:
        by.setdefault(r.get('channel') or r.get('uploader') or '?', []).append(r)
    out, thin, own = [], [], []
    for ch, vids in by.items():
        views = [float(v.get('views', v.get('view_count', 0)) or 0) for v in vids]
        if len(vids) < 4:
            thin.append((ch, len(vids))); continue
        med = statistics.median(views)
        for v, n in zip(vids, views):
            f = classify(v.get('title', ''))
            row = dict(channel=ch, title=v.get('title', ''), views=int(n), median=int(med),
                       multiple=round(n / med, 2) if med else 0.0, formula=f['name'] if f else 'Unclassified',
                       formula_th=f['th'] if f else '', levers=[LEVERS[x] for x in f['levers']] if f else [],
                       url=v.get('url', ''), duration=v.get('duration'))
            (own if mine and ch == mine else out).append(row)
    out = sorted([r for r in out if r['multiple'] >= lo], key=lambda r: -r['multiple'])
    counts, levers = {}, {}
    for r in out:
        counts[r['formula']] = counts.get(r['formula'], 0) + 1
        for l in r['levers']:
            levers[l] = levers.get(l, 0) + 1
    return dict(outliers=out, skipped_thin_channels=thin, formulas=counts, levers=levers,
                mine=sorted(own, key=lambda r: -r['multiple']))


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    def opt(name):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
        return None
    as_json = '--json' in a; shorts = '--shorts' in a
    a = [x for x in a if x not in ('--json', '--shorts')]
    lo = float(opt('--min') or 1.5); mine = opt('--mine')
    if not a or not os.path.exists(a[0]):
        print(__doc__); return 2
    r = rank(json.load(open(a[0], encoding='utf-8')), lo, shorts, mine)
    if as_json:
        print(json.dumps(r, ensure_ascii=False, indent=1)); return 0
    print(f"\n  outliers at {lo}x their own channel's median or better\n")
    for x in r['outliers'][:25]:
        print(f"    {x['multiple']:5.2f}x  {x['views']:>9,} vs {x['median']:>9,}   {x['channel'][:20]:<20} {x['title'][:50]}")
        print(f"            {x['formula']} / {x['formula_th']}" + (f"  ({', '.join(x['levers'])})" if x['levers'] else ''))
    if not r['outliers']:
        print('    nothing cleared the threshold: collect more clips per channel or lower --min')
    if r['skipped_thin_channels']:
        print(f"\n  skipped {len(r['skipped_thin_channels'])} channel(s) with under 4 clips: "
              + ', '.join(f'{c} ({n})' for c, n in r['skipped_thin_channels'][:6]))
    if r['formulas']:
        print('\n  formulas among the outliers (about the titles, not why they worked)')
        for f, n in sorted(r['formulas'].items(), key=lambda x: -x[1]):
            print(f'    {n:2d}x  {f}')
    if r['mine']:
        print(f"\n  your clips against your own median")
        for x in r['mine'][:10]:
            print(f"    {x['multiple']:5.2f}x  {x['title'][:60]}   {x['formula']}")
    print()
    return 0


if __name__ == '__main__':
    sys.exit(main())
