"""Select a continuous music bed from mood folders, independently of SFX RNG."""
from pathlib import Path
import random
import numpy as np

FOLDERS = dict(calm='Calm', light='Fun', fun='Fun', tense='Tension',
               tension='Tension', action='Action', sad='Sad')


def plan(root, cues, default, duration, seed):
    rng = random.Random(seed)
    bags, last = {}, {}
    changes = {0: default}
    for cue in cues:
        if cue['type'] in ('start', 'cut') and 0 <= cue['t'] < duration:
            changes[cue['t']] = cue.get('mood') or default
    rows = []
    for at, mood in sorted(changes.items()):
        folder = FOLDERS.get(mood.lower(), FOLDERS.get(default.lower(), 'Fun'))
        if rows and rows[-1]['folder'] == folder:
            continue
        if not bags.get(folder):
            pool = sorted(p for p in (Path(root) / folder).glob('*')
                          if p.is_file() and p.suffix.lower() in ('.mp3', '.wav', '.ogg', '.flac', '.m4a'))
            if not pool:
                print(f'Missing music folder or tracks: {folder}; using procedural music')
                return []
            rng.shuffle(pool)
            if len(pool) > 1 and pool[-1] == last.get(folder):
                pool[0], pool[-1] = pool[-1], pool[0]
            bags[folder] = pool
        path = last[folder] = bags[folder].pop()
        doc = path.parent / 'LICENCES.md'
        lines = doc.read_text(encoding='utf-8-sig').splitlines() if doc.exists() else []
        credit = next((line for line in lines if path.name in line), 'Licence not listed')
        rows.append(dict(start=at, mood=mood, folder=folder, file=str(path), credit=credit))
    for i, row in enumerate(rows):
        row['end'] = rows[i+1]['start'] if i+1 < len(rows) else duration
    return rows


def mix(rows, load, samples, rate):
    bed = np.zeros(samples)
    for i, row in enumerate(rows):
        start = int(rate * row['start'])
        end = int(rate * row['end']) if i+1 < len(rows) else samples
        if end <= start:
            continue
        audio = load(row['file'])
        if not len(audio):
            raise ValueError('Empty track: ' + row['file'])
        fade = min(int(.35 * rate), (end-start)//2) if i else 0
        tail = min(int(.35 * rate), samples-end)
        part = np.resize(audio, end-start+tail)
        part = part / (np.max(np.abs(part)) or 1) * .27
        if fade:
            ramp = np.linspace(0, 1, fade)
            bed[start:start+fade] *= 1-ramp
            part[:fade] *= ramp
        bed[start+fade:end+tail] = 0
        bed[start:end+tail] += part
    return bed

