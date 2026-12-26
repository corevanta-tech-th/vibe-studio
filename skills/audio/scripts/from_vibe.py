"""Adapter: vibe-video cues (render.py --sfx writes <clip>.cues.json) → an audio-skill brief.

The audio skill never needs Three.js or kit.js: vibe-video hands over plain timing data — scene, mood, shot cuts,
whips, captions, VFX cues, logged footsteps and impacts — and gets a mixed WAV back.

    python3 build_timeline.py --from-vibe clip.cues.json work/ [--lines lines.json]
    python3 mix_audio.py work/timeline.json clip.mix.wav
(vibe-video's render.py does all of this when given --audio-skill <path to this skill>.)
"""
import moodloops

SURF = {'soi': 'stone', 'city': 'stone', 'office': 'wood', 'forest': 'grass', 'canyon': 'gravel', 'site': 'gravel'}
AMB = {'soi': 'city', 'city': 'city', 'office': 'office', 'forest': 'forest', 'canyon': 'wind', 'site': 'wind'}
VFX = {   # vibe cue name → list of (kind, align, gain_db, extra)
    'explosion': [('impact', 'peak', 0, {}), ('rumble', 'start', -2, {})], 'impact': [('impact', 'peak', 0, {}), ('hit', 'peak', -4, {}), ('sparks', 'start', -8, {})],
    'sparks': [('sparks', 'start', -6, {})], 'fire': [('fire', 'start', -8, {'dur': True})], 'smoke': [('smoke', 'start', -14, {'dur': True})],
    'steam': [('smoke', 'start', -12, {'dur': True})], 'spray': [('spray', 'start', -8, {'dur': True})], 'dust': [('hit', 'peak', -6, {})],
    'confetti': [('pop', 'start', -6, {}), ('sting', 'start', -8, {})], 'mark': [('pop', 'start', -6, {})], 'dizzy': [('pop', 'start', -6, {})],
    'textpop': [('pop', 'start', -4, {})], 'flash': [('hit', 'peak', -6, {})], 'punch': [('hit', 'peak', -6, {})], 'speed': [('whoosh', 'peak', -6, {})],
    'lightning': [('thunder', 'start', 0, {})], 'charge': [('charge', 'start', -6, {'dur': True})], 'release': [('whoosh', 'peak', -2, {})],
    'thud': [('impact', 'peak', -2, {}), ('rumble', 'start', -8, {})], 'rattle': [('rattle', 'start', -8, {'dur': True})],
}

def to_brief(C):
    dur = float(C['duration']); sc = C.get('scene') or {}; name = sc.get('name', 'city'); var = sc.get('variant', 'day')
    B = {'duration': dur, 'target': 'shorts', 'music': {'mood': C.get('mood', 'light'), 'fade_out': .8},
         'ambience': {'type': AMB.get(name, 'wind'), 'variant': var},
         'sfx': [], 'footsteps': [], 'fades': []}
    cues = C.get('cues', [])
    moods = moodloops.runs(cues, B['music']['mood'], dur)
    if len(moods) > 1: B['music']['moods'] = [{'start': a, 'mood': m} for a, _, m in moods]      # a shot's own mood starts on its cut
    caps = [c for c in cues if c['type'] == 'caption']
    for c in cues:
        t = c['t']
        if c['type'] == 'cut' and not (c.get('black') and not c.get('whip')): B['sfx'].append({'kind': 'whoosh' if c.get('whip') else 'swish', 'start': t, 'align': 'peak', 'gain_db': -4 if c.get('whip') else -8})
        if c['type'] in ('cut', 'start') and c.get('shake'): B['sfx'].append({'kind': 'hit', 'start': t + .02, 'align': 'peak', 'gain_db': -4})
        if c['type'] == 'caption' and not c.get('who'): B['sfx'].append({'kind': 'pop', 'start': t, 'gain_db': -12, 'category': 'ui'})
        if c['type'] == 'fadein': B['fades'].append({'type': 'in', 'start': t, 'dur': c['dur']})
        if c['type'] == 'fadeout': B['fades'].append({'type': 'out', 'start': t, 'dur': c['dur']})
        if c['type'] == 'vfx' and c['name'] == 'hush': B['fades'].append({'type': 'hush', 'start': t, 'dur': float(c.get('dur') or .4)})
        if c['type'] == 'vfx':
            for kind, al, g, ex in VFX.get(c['name'], []):
                s = {'kind': kind, 'start': t + (.02 if al == 'peak' else 0), 'align': al, 'gain_db': g}
                if ex.get('dur'): s['duration'] = max(.3, float(c.get('dur') or 1))
                B['sfx'].append(s)
    if caps: B['sfx'].append({'kind': 'sting', 'start': caps[-1]['t'] + .15, 'gain_db': -8})
    surf = 'snow' if var == 'snow' else SURF.get(name, 'stone')
    for e in C.get('events', []):
        if e['type'] == 'step': B['footsteps'].append({'start': e['t'], 'gait': e.get('gait', 'walk'), 'surface': surf})
        if e['type'] == 'impact': B['sfx'].append({'kind': 'impact', 'start': e['t'], 'align': 'peak', 'gain_db': -2})
    return B
