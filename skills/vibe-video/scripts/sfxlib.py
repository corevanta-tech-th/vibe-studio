"""Real recorded sound effects from a folder on your machine (Sonniss GDC bundle, Freesound CC0, your own recordings).

Usage:
  python3 sfxlib.py scan <folder> [--source "Sonniss GDC 2026 Game Audio Bundle"] [--licence "Sonniss GDC licence: royalty-free, no attribution"]
      Reads only file and folder names (fast on a 7 GB library), matches them to the kit's sound roles and writes
      <folder>/sfx-library.json. Open that file to swap, add or remove files per role. Nothing in the folder is changed,
      copied or uploaded, and no sound file is ever committed to this repository.
  python3 sfxlib.py show <folder>
      Each role, how many files it has, and the roles with no file (those keep the synthesized sound).
  soundtrack.py ... --sfx-lib <folder>   ·   render.py page.html out.mp4 --sfx --sfx-lib <folder>   (or set VIBE_SFX_LIB)
      Recorded files win; any role with no file falls back to earshot / sfxwright / the built-in synthesis.
      Several libraries: scan each folder once with its own --source and --licence, then join the folders with the
      path separator (";" on Windows, ":" on macOS/Linux), e.g. --sfx-lib "D:/sfx/sonniss;D:/sfx/pixabay".
      Every file a clip uses is credited with its own library's source and licence.

sfx-library.json:
  {"version": 1,
   "source": "where the library came from", "licence": "the licence you are using it under",
   "roles": {"impact": ["Impacts/IMPTWood_Heavy 01.wav", ...], "step.stone": [...], "amb.soi": [...], ...},
   "files": {"freesound/1234_rain.wav": {"source": "https://freesound.org/s/1234/", "licence": "CC0"}}}   (optional, per file)
Paths are relative to the folder. A file with no licence (library-wide or per file) is still used, but the credits say
"LICENCE NOT SET" so it is caught before a commercial release.

Variety that still fits the moment: each hit picks a file at random (seeded, so a render is repeatable) and never the
same file twice in a row. The pick first keeps to files whose names fit the hit: light or heavy for an impact's
strength, walk or run and wet ground for footsteps, a body fall for a character falling, night for a night
ambience. Only when no file fits does it widen to the whole role. soundtrack.py then varies each hit's pitch and
level a little (vary()), on recorded and synthesized sounds alike.

Role names: see ROLES below (one-shots), "step" + "step.<surface>" (stone wood grass gravel snow) and "amb.<scene>"
(soi city office forest canyon site rain).
"""
import argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys, wave
import numpy as np

AUDIO = {'.wav', '.flac', '.ogg', '.mp3', '.aif', '.aiff', '.m4a'}
MANIFEST = 'sfx-library.json'
PER_ROLE = 40   # files kept per role: more files, less repetition
# role: (words that pick a file, words that rule it out, longest piece kept in seconds)
# Words match whole words in the path, or the start of a word, so UCS category codes (WHSH, IMPT, FEET, AMB…) work too.
ROLES = {
    'whoosh':    (['whoosh', 'woosh', 'whsh', 'whip', 'swipe fast', 'pass by'], ['door', 'car', 'vehicle'], 2.0),
    'swish':     (['swish', 'swoosh', 'swsh', 'cloth swing', 'air swish'], ['sword', 'car'], 1.2),
    'hit':       (['punch', 'hit', 'smack', 'slap', 'fght', 'kick'], ['ui', 'hat', 'music'], 1.5),
    'impact':    (['impact', 'impt', 'thud', 'slam', 'body fall', 'bodyfall', 'crash'], ['ui', 'music', 'car crash'], 3.0),
    'pop':       (['pop', 'bubble', 'blip', 'ui click', 'button', 'ui'], ['popcorn', 'music'], .8),
    'sting':     (['sting', 'stinger', 'logo', 'chime', 'jingle', 'success'], ['bee', 'insect'], 4.0),
    'explosion': (['explosion', 'explode', 'expl', 'blast', 'boom', 'detonat'], ['ui', 'music'], 5.0),
    'sparks':    (['spark', 'sparks', 'electric', 'zap', 'elec'], ['plug'], 2.0),
    'fire':      (['fire', 'flame', 'burn', 'torch', 'fire burn'], ['gun', 'weapon', 'extinguish'], 6.0),
    'steam':     (['steam', 'hiss', 'gas release', 'air release'], ['snake', 'cat'], 4.0),
    'spray':     (['spray', 'aerosol', 'hose'], [], 3.0),
    'dust':      (['debris', 'rubble', 'dust', 'gravel fall', 'rock fall', 'dbrs'], [], 3.0),
    'thunder':   (['thunder', 'lightning', 'thndr', 'wthr thunder'], [], 6.0),
    'charge':    (['charge', 'power up', 'powerup', 'riser', 'magic charge', 'build up'], ['phone', 'battery', 'car'], 4.0),
    'release':   (['spell', 'magic cast', 'cast', 'magic', 'mgic', 'energy blast'], ['podcast', 'broadcast'], 2.5),
    'rain':      (['rain', 'drizzle', 'downpour'], ['rainbow'], 30.0),
}
SURFACES = {'stone': ['concrete', 'conc', 'stone', 'pavement', 'asphalt', 'tile', 'street'], 'wood': ['wood', 'wooden', 'floorboard', 'parquet'],
            'grass': ['grass', 'gras', 'leaves', 'forest floor', 'dirt'], 'gravel': ['gravel', 'grvl', 'pebble', 'sand', 'rock'], 'snow': ['snow', 'ice']}
STEP = (['footstep', 'footsteps', 'feet', 'step', 'steps', 'walk', 'walking', 'run', 'running', 'foly feet'], ['stairs creak', 'horse', 'animal', 'dog'])
SCENES = {'soi': ['street', 'traffic', 'urban', 'urbn', 'city', 'market', 'asia', 'bangkok', 'thai'], 'city': ['city', 'traffic', 'urban', 'urbn', 'street', 'downtown'],
          'office': ['office', 'room tone', 'roomtone', 'air con', 'aircon', 'hvac', 'interior', 'offc'], 'forest': ['forest', 'frst', 'birds', 'jungle', 'woods', 'nature'],
          'canyon': ['wind', 'desert', 'canyon', 'mountain'], 'site': ['construction', 'site', 'wind', 'industrial'], 'rain': ['rain', 'storm', 'downpour']}
# Context tags read from a file's name (whole words only, so 'light' never matches 'lightning').
TAGS = {'light': ['light', 'lght', 'soft', 'small', 'sml', 'tap', 'gentle', 'quiet', 'tiny', 'weak'],
        'heavy': ['heavy', 'hvy', 'hard', 'big', 'large', 'huge', 'massive', 'strong', 'brutal'],
        'walk': ['walk', 'walking', 'stroll', 'slow'], 'run': ['run', 'running', 'jog', 'jogging', 'sprint', 'fast'],
        'wet': ['wet', 'puddle', 'puddles', 'splash', 'water', 'rain', 'rainy', 'mud', 'muddy'],
        'body': ['body', 'bodyfall', 'fall', 'falls', 'flesh'], 'night': ['night', 'nighttime', 'evening', 'crickets']}
AMB = ['amb', 'ambience', 'ambiance', 'atmos', 'atmosphere', 'background', 'room tone', 'roomtone', 'loop']


def words(rel):
    """'Impacts/IMPTWood_Heavy-01.wav' → 'impacts imptwood heavy 01' (camelCase split too, so 'IMPTWood' gives 'impt wood')."""
    s = re.sub(r'\.[a-z0-9]+$', '', rel, flags=re.I)
    s = re.sub(r'([A-Z]{2,})([A-Z][a-z])', r'\1 \2', s)
    s = re.sub(r'([a-z])([A-Z])', r'\1 \2', s)
    return ' ' + re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip() + ' '


def hit(text, kws):
    return any((' ' + k + ' ') in text or (' ' + k) in text and len(k) >= 4 for k in kws)


def tags_of(rel):
    text = words(rel)
    return {t for t, kws in TAGS.items() if any((' ' + k + ' ') in text for k in kws)}


def fits(tags, want):
    """'wet' = the file must say wet; '!wet' = it must not (dry footsteps never pick a puddle splash)."""
    return all((t[1:] not in tags) if t.startswith('!') else (t in tags) for t in want)


def relax(roles, want):
    """Search order for one hit: every role with all wanted tags, then drop the least important tag, ... then any file.
    roles: one role or a list (best first); want: tags, most important first."""
    roles = [roles] if isinstance(roles, str) else list(roles)
    want = tuple(t for t in want if t)
    return [(r, want[:k]) for k in range(len(want), -1, -1) for r in roles]


def vary(x, rng, semis=0.0, db=0.0):
    """A slightly different copy for each hit: pitch up or down by up to `semis` semitones, level by up to `db` dB."""
    if x is None or len(x) < 2:
        return x
    y = x
    if semis:
        r = 2 ** (rng.uniform(-semis, semis) / 12)                  # >1 plays faster and higher
        y = np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)
    return y * 10 ** (rng.uniform(-db, db) / 20) if db else y


def score(rel, kws, bad):
    name, folder = words(pathlib.PurePath(rel).name), words(str(pathlib.PurePath(rel).parent))
    if hit(name, bad) or hit(folder, bad):
        return 0
    return 2 * hit(name, kws) + hit(folder, kws)


def scan(folder):
    root = pathlib.Path(folder).expanduser().resolve()
    files = sorted(str(p.relative_to(root)).replace(os.sep, '/') for p in root.rglob('*') if p.suffix.lower() in AUDIO and p.is_file())
    roles = {}
    def pick(role, test):
        found = sorted(((s, f) for f in files if (s := test(f))), key=lambda x: (-x[0], len(x[1]), x[1]))
        if found: roles[role] = [f for _, f in found[:PER_ROLE]]
    for role, (kws, bad, _) in ROLES.items():
        pick(role, lambda f, k=kws, b=bad: 0 if hit(words(f), AMB) and role != 'rain' else score(f, k, b))
    is_step = lambda f: score(f, *STEP)
    pick('step', lambda f: is_step(f) and not hit(words(f), AMB) and 1)
    for surface, kws in SURFACES.items():
        pick('step.' + surface, lambda f, k=kws: is_step(f) and hit(words(f), k) and not hit(words(f), AMB) and 1 + score(f, k, []))
    for scene, kws in SCENES.items():
        pick('amb.' + scene, lambda f, k=kws: hit(words(f), AMB) and score(f, k, ['music']))
    return files, roles


def load_manifest(folder):
    p = pathlib.Path(folder).expanduser() / MANIFEST
    if not p.exists():
        sys.exit(f'{p} not found: run  python3 sfxlib.py scan "{folder}"  first')
    try:
        return json.loads(p.read_text(encoding='utf-8-sig'))
    except json.JSONDecodeError as e:
        sys.exit(f'{p} is not valid JSON: {e}')


def read_pcm_wav(path, sr):
    """PCM WAV without ffmpeg (16/24/32-bit). Linear resampling; ffmpeg is used instead whenever it is installed."""
    with wave.open(str(path), 'rb') as w:
        ch, width, rate, raw = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.readframes(w.getnframes())
    if width == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        x = (b[:, 0].astype(np.int32) | b[:, 1].astype(np.int32) << 8 | b[:, 2].astype(np.int32) << 16)
        x = np.where(x >= 1 << 23, x - (1 << 24), x).astype(np.float32) / (1 << 23)
    else:
        dt = {1: np.uint8, 2: np.int16, 4: np.int32}[width]
        x = np.frombuffer(raw, dt).astype(np.float32)
        x = (x - 128) / 128 if width == 1 else x / np.iinfo(dt).max
    x = x.reshape(-1, ch).mean(axis=1)
    if rate != sr and len(x) > 1:
        n = int(round(len(x) * sr / rate))
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x


def read_audio(path, sr):
    if shutil.which('ffmpeg'):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.float32).copy()
    if pathlib.Path(path).suffix.lower() == '.wav':
        return read_pcm_wav(path, sr)
    raise RuntimeError('ffmpeg is needed to read ' + pathlib.Path(path).suffix)


class Library:
    """Hands out recorded takes per role from one or more library folders, game style: for each hit it keeps to the
    files that fit the moment, deals them from a shuffled bag so every file plays once before any repeats, and never
    plays the same file twice in a row. Same cues and seed → same files → same soundtrack."""

    def __init__(self, folders, sr, seed=7):
        if isinstance(folders, (str, os.PathLike)):
            folders = [f for f in str(folders).split(os.pathsep) if f.strip()]
        self.libs = []                                               # (root, manifest), in the order given: earlier folders list first
        for f in folders:
            root = pathlib.Path(f).expanduser().resolve()
            self.libs.append((root, load_manifest(root)))
        self.sr, self.roles, self.missing = sr, {}, []
        for i, (root, m) in enumerate(self.libs):
            for role, files in (m.get('roles') or {}).items():
                for rel in files:
                    if (root / rel).is_file(): self.roles.setdefault(role, []).append((i, rel))
                    else: self.missing.append(rel if len(self.libs) == 1 else str(root / rel))
        self.missing = sorted(set(self.missing))
        self.seed, self.cache, self.used, self.last, self.bad, self.rngs, self.bags = seed, {}, {}, {}, set(), {}, {}

    def has(self, role):
        return bool(self.roles.get(role))

    def _load(self, key, limit):
        if (key, limit) not in self.cache:
            i, rel = key
            x = read_audio(self.libs[i][0] / rel, self.sr)
            if limit and len(x) > limit * self.sr:
                x = x[:int(limit * self.sr)].copy()
                f = min(len(x), int(.06 * self.sr)); x[-f:] *= np.linspace(1, 0, f)   # no click where it was cut
            pk = float(np.max(np.abs(x))) if len(x) else 0
            self.cache[(key, limit)] = x / pk * .9 if pk > 1e-6 else None
        return self.cache[(key, limit)]

    def _limit(self, role):
        return ROLES[role][2] if role in ROLES else (1.0 if role.startswith('step') else None)

    def _rng(self, role):
        if role not in self.rngs:                                    # one stream per role: adding a cue elsewhere never reshuffles this role
            self.rngs[role] = np.random.default_rng(int(hashlib.sha1(f'{self.seed}:{role}'.encode()).hexdigest()[:12], 16))
        return self.rngs[role]

    def _deal(self, role, want, files):
        """Next file from this role's shuffled bag for these tags; a new bag never starts with the file just played."""
        bag = self.bags.get((role, want))
        if not bag or not set(bag) <= set(files):
            bag = [files[j] for j in self._rng(role).permutation(len(files))]
            if len(bag) > 1 and bag[-1] == self.last.get(role):     # bag is dealt from the end
                bag[0], bag[-1] = bag[-1], bag[0]
            self.bags[(role, want)] = bag
        return bag.pop()

    def pick(self, options, credit=None):
        """First (role, tags) in options with a readable file that has all those tags → the next file from its bag.
        Returns the audio, or None so the caller falls back to synthesis."""
        for role, want in options:
            files = [k for k in self.roles.get(role) or [] if k not in self.bad and fits(tags_of(k[1]), want)]
            while files:
                key = self._deal(role, tuple(want), files)
                try:
                    x = self._load(key, self._limit(role))
                except Exception as e:
                    print('sfx-lib: could not read', key[1], '-', e); x = None
                if x is None:
                    self.bad.add(key); files.remove(key); continue
                self.last[role] = key
                self.used.setdefault(key, set()).add(credit or role)
                return x
        return None

    def take(self, role, want=(), role_for_credit=None):
        """A file for one hit of a role, fitting the wanted tags where any file does, or None when the role has none."""
        return self.pick(relax(role, want), role_for_credit)

    def takes(self, role, n=8):
        files = self.roles.get(role) or []
        out = [x for x in (self.take(role) for _ in range(min(n, len(files)))) if x is not None]
        return out or None

    def licence_of(self, key):
        i, rel = key
        m = self.libs[i][1]
        per = (m.get('files') or {}).get(rel) or {}
        return per.get('source') or m.get('source') or '', per.get('licence') or m.get('licence') or ''

    def credits(self):
        """Credit lines for the files actually used, and a manifest (file, roles, source, licence) for the release folder."""
        rows = []
        for key in sorted(self.used):
            src, lic = self.licence_of(key)
            row = {'file': key[1], 'roles': sorted(self.used[key]), 'source': src, 'licence': lic or 'LICENCE NOT SET'}
            if len(self.libs) > 1: row['library'] = str(self.libs[key[0]][0])
            rows.append(row)
        lines = []
        if rows:
            groups = {}
            for r in rows: groups.setdefault((r['source'], r['licence']), []).append(r['file'])
            for (src, lic), fs in groups.items():
                lines.append(f'Recorded sound effects: {src or "local library"} ({lic}), {len(fs)} file(s): ' + ', '.join(fs))
                if lic == 'LICENCE NOT SET':
                    lines.append('  check the licence of these files before a commercial release; set "licence" in ' + MANIFEST)
        return lines, rows


def main():
    ap = argparse.ArgumentParser(description='Use a local library of recorded sound effects in vibe-video soundtracks.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('scan', help='match file names to sound roles and write sfx-library.json in the folder')
    s.add_argument('folder'); s.add_argument('--source', default=''); s.add_argument('--licence', default='')
    s.add_argument('--force', action='store_true', help='overwrite an existing sfx-library.json (your edits are lost)')
    sh = sub.add_parser('show', help='roles and file counts from sfx-library.json')
    sh.add_argument('folder')
    a = ap.parse_args()
    if a.cmd == 'scan':
        root = pathlib.Path(a.folder).expanduser()
        if not root.is_dir():
            sys.exit(f'not a folder: {root}')
        out = root / MANIFEST
        if out.exists() and not a.force:
            sys.exit(f'{out} exists (it may hold your edits). Use --force to replace it.')
        files, roles = scan(root)
        out.write_text(json.dumps({'version': 1, 'source': a.source, 'licence': a.licence, 'roles': roles, 'files': {}},
                                  indent=1, ensure_ascii=False), encoding='utf-8')
        print(f'{len(files)} audio files, {len(roles)} roles matched → {out}')
        if not a.licence:
            print('no --licence given: credits will say "LICENCE NOT SET" until you fill in "licence" in', MANIFEST)
        a.folder = str(root)
    m = load_manifest(a.folder)
    roles = m.get('roles') or {}
    every = list(ROLES) + ['step'] + ['step.' + s for s in SURFACES] + ['amb.' + s for s in SCENES]
    for r in every:
        fs = roles.get(r) or []
        tg = {}
        for f in fs:
            for t in tags_of(f): tg[t] = tg.get(t, 0) + 1
        print(f'{r:<14} {len(fs):>3}  ' + (fs[0] if fs else '(synthesized)') + ('   [' + ' '.join(f'{t} {n}' for t, n in sorted(tg.items())) + ']' if tg else ''))
    print('source:', m.get('source') or '-', '| licence:', m.get('licence') or 'NOT SET')


if __name__ == '__main__':
    main()
