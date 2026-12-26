#!/usr/bin/env python3
"""pace.py - check a clip's hook, pacing and captions from the page BEFORE the slow final render.

    python pace.py clip.src.html
    python pace.py clip.src.html --timeline out/voices/timeline.json      # real voice timing
    python pace.py clip.src.html --timeline ... --json
    python pace.py clip.src.html --strict                                 # exit 1 on any FAIL

It reads the page's SHOTS, captions and overlay cues, and voices.py's timeline.json when given, and
prints what a viewer of a vertical feed would hit, in clip order:

  HOOK      fade from black at 0 s, a wide first frame, first words after ~1 s, the hook line still
            running at 3 s, nothing changing by 3 s (hooks.md)
  QUIET     stretches with no line, no overlay and no cue: fine if the picture carries them, a
            swipe-away if it does not (the vertical-clip version of yt-edit's dead air)
  SHOTS     shots much longer than the 1.5-3 s a social vertical runs on, and the average shot length
  READ      captions shown too briefly to read (Thai: about 15 cells a second is the most most viewers
            read comfortably on a phone; a heuristic, set it with --cps)
  CUT       a caption that runs across a cut by more than a few frames
  PAYOFF    the climax impact before 60 % of the runtime spends the payoff too early
  PAGE      shots, impacts and overlays whose time can't be read from the source (numbers, constants such
            as HIT and sums of them can), so nothing is left out without a word
  VOICE     words in SHOTS that no voice line says: once a page has a voice they do not appear
  LOOP      the last line does not answer the first (no bookend), or a fade-out ends a clip that
            Shorts and TikTok will loop straight back into frame one

Nothing here renders. It costs a second, so run it before every final render: a hook problem found
here saves a full render. Adapted in spirit from deadair.py and the loop-point rule of yt-shorts in
youtube-agent-skill by Jake Schincariol (MIT, ../LICENSE-youtube-agent-skill).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clipread as cr  # noqa: E402

WIDE = {'ews', 'ws'}


def check(page_src, tl=None, cps=15.0, quiet_floor=1.6, long_shot=3.6):
    page = cr.read(page_src)
    S, C = page['shots'], page['cues']
    caps = tl['captions'] if tl and tl['captions'] else cr.plain_caption_times(S)
    timing = 'voice timeline' if tl and tl['captions'] else 'shot spans (no timeline: run voices.py and pass --timeline for real timing)'
    silent = []
    if tl and tl['captions']:  # words in SHOTS that no voice line says (a line may be split over several captions, so compare with all of them joined)
        voiced = ''.join(cr.compact(c['text']) for c in tl['captions'])
        silent = [c for c in cr.plain_caption_times(S) if cr.compact(c['text']) not in voiced]
        if 'captionElement' not in page_src:  # such a page still shows them, at shot timing
            caps, silent = sorted(caps + silent, key=lambda c: c['start']), []
    duration = max([s['end'] for s in S] + [tl['duration'] if tl else 0] + [0])
    found = []

    def add(level, kind, at, msg):
        found.append(dict(level=level, kind=kind, at=None if at is None else round(at, 2), msg=msg))

    lost = [u for u in page['unread'] if u['kind'] == 'shot']
    if lost:
        add('FAIL', 'PAGE', None, f"{len(lost)} of {len(S) + len(lost)} shots left out, their times can't be read: "
                                  + '; '.join(f"shot {u['n']} ({u['src']})" for u in lost)
                                  + '. The results below miss them. Write the times as numbers, constants or sums of them (HIT, HIT + .4, CUT[1], T.hit)')
    for u in page['unread']:
        if u['kind'] != 'shot':
            add('WARN' if u['beat'] == 'climax' else 'NOTE', 'PAGE', None,
                f"a kit.{'motion.caption' if u['kind'] == 'caption' else u['kind']} at a time this can't read ({u['src']}); "
                + ('so the climax was not checked for coming too early' if u['beat'] == 'climax' else 'it is not counted below'))
    if not S:
        if not lost:
            add('FAIL', 'PAGE', None, 'no SHOTS array with times found; is this a vibe-video page?')
        return dict(duration=0, shots=0, findings=found, timing=timing)

    for c in silent:
        add('WARN', 'VOICE', c['start'], f'"{c["text"]}" is in SHOTS but not in the voice lines, so it is neither heard nor shown; '
                                         'add it to lines.json and run voices.py again, or take it out')
    first = S[0]
    if first['start'] > 0.01:
        add('FAIL', 'HOOK', 0, f"the first shot starts at {first['start']} s; the clip opens on nothing")
    if first['fade_in'] > 0:
        add('FAIL', 'HOOK', 0, f"fadeIn {first['fade_in']} on the first shot: the first frame is black on a muted feed. "
                               'Start lit and moving (hooks.md)')
    if first['size'] in WIDE:
        add('WARN', 'HOOK', 0, f"the first shot is a '{first['size']}'; a wide reads as an empty set on a phone. MCU or closer, or a strong angle")
    words = [c for c in caps if c['text'].strip()] + [c for c in C if c['kind'] in ('textPop', 'caption') and c['t'] is not None]
    first_words = min([c['start'] if 'start' in c else c['t'] for c in words], default=None)
    if first_words is None:
        add('WARN', 'HOOK', None, 'no caption, line or overlay at all; the hook has no words')
    elif first_words > 1.05:
        add('WARN', 'HOOK', first_words, f'first words at {first_words:.2f} s; hooks.md wants them by ~1 s')
    hook_lines = [c for c in caps if c['start'] < 3.0]
    if hook_lines:
        last = max(hook_lines, key=lambda c: c['end'])
        if last['end'] > 3.25 and last['start'] < 1.5:
            add('WARN', 'HOOK', last['end'], f'the hook line "{last["text"]}" is still running at {last["end"]:.2f} s; finish it by ~3 s')
    change = [s['start'] for s in S[1:] if s['start'] <= 3.0] + [c['t'] for c in C if c['t'] is not None and c['t'] <= 3.0]
    if not change:
        add('WARN', 'HOOK', 3.0, 'no cut, impact, mark or pop by 3 s. A pose change keyed in frameAt counts but this check cannot see it; '
                                 'if there is none, add a cut or a cue so the hook has a turn and --sfx a sound')

    # QUIET: no words and no cue for longer than the floor
    marks = sorted([(c['start'], c['end']) for c in caps] +
                   [(c['t'], c['t'] + .4) for c in C if c['t'] is not None] +
                   [(s['start'], s['start'] + .3) for s in S if s['whip'] or s['jump']])
    cursor = 0.0
    for a, b in marks + [(duration, duration)]:
        if a - cursor > quiet_floor:
            in_shot = next((i + 1 for i, s in enumerate(S) if s['start'] <= cursor + .01 < s['end']), None)
            add('NOTE', 'QUIET', cursor, f'{a - cursor:.1f} s with no line, overlay or cue (shot {in_shot}); '
                                         'keep it only if the action carries it')
        cursor = max(cursor, b)

    lengths = [s['end'] - s['start'] for s in S]
    asl = sum(lengths) / len(lengths)
    for i, s in enumerate(S, 1):
        if s['end'] - s['start'] > long_shot and not (i == len(S) and s['end'] - s['start'] <= long_shot + 1):
            add('NOTE', 'SHOTS', s['start'], f"shot {i} runs {s['end'] - s['start']:.1f} s; social vertical runs on 1.5-3 s shots. "
                                             'Split it or give it a move or a turn halfway')

    for c in caps:
        span = c['end'] - c['start']
        width = cr.cells(c['text'])
        if span > 0 and width / span > cps:
            add('WARN', 'READ', c['start'], f'"{c["text"]}" is {width} cells in {span:.2f} s ({width / span:.0f}/s); '
                                            f'hold it longer or split it (captionParts)')
        for s in S[1:]:
            if c['start'] < s['start'] - .1 and c['end'] > s['start'] + .15 and c.get('timing') != 'shot':
                add('NOTE', 'CUT', s['start'], f'"{c["text"]}" runs across the cut at {s["start"]} s; '
                                               'move the cut to the pause or let the line sit on one shot')

    climax = [c for c in C if c['beat'] == 'climax' and c['t'] is not None]
    for c in climax:
        if c['t'] < .6 * duration:
            add('WARN', 'PAYOFF', c['t'], f"the climax at {c['t']} s is before 60 % of {duration:.1f} s; the hook opens the question, the payoff comes late")

    if caps:
        head, tail = caps[0]['text'], caps[-1]['text']
        shared = cr.numbers(head) & cr.numbers(tail)
        rep = cr.repeats(head, tail, min_run=3)
        if not shared and not rep and len(caps) > 1:
            add('NOTE', 'LOOP', caps[-1]['start'], f'the last line ("{tail}") does not echo the first ("{head}"); '
                                                   'a bookend word or number closes the gap the hook opened')
    if S[-1]['fade_out'] > 0:
        add('NOTE', 'LOOP', S[-1]['end'] - S[-1]['fade_out'], 'the clip fades out; Shorts and TikTok loop straight into frame one, '
                                                              'so a held last frame that leads into the first loops cleaner')
    return dict(duration=round(duration, 2), shots=len(S), asl=round(asl, 2), timing=timing, findings=found)


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    def opt(name, cast=str, default=None):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return cast(v)
        return default
    as_json = '--json' in a; strict = '--strict' in a
    a = [x for x in a if x not in ('--json', '--strict')]
    tl_path = opt('--timeline'); cps = opt('--cps', float, 15.0); floor = opt('--quiet', float, 1.6)
    if not a or not os.path.exists(a[0]):
        print(__doc__); return 2
    tl = cr.timeline(tl_path) if tl_path else None
    r = check(cr.load_page(a[0]), tl, cps=cps, quiet_floor=floor)
    if as_json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        print(f"\n  {a[0]}   {r['duration']} s   {r['shots']} shots   average shot {r.get('asl', 0)} s")
        print(f"  caption timing from {r['timing']}\n")
        order = {'FAIL': 0, 'WARN': 1, 'NOTE': 2}
        for f in sorted(r['findings'], key=lambda f: (order[f['level']], f['at'] if f['at'] is not None else 0)):
            at = f"{f['at']:5.2f}s" if f['at'] is not None else '     -'
            print(f"  {f['level']:<4} {f['kind']:<6} {at}  {f['msg']}")
        if not r['findings']:
            print('  nothing found: the hook, pacing and captions pass these checks')
        print()
    fails = [f for f in r['findings'] if f['level'] == 'FAIL']
    return 1 if strict and fails else 0


if __name__ == '__main__':
    sys.exit(main())
