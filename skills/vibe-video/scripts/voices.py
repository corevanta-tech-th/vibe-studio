"""Dialogue JSON to cacheable mono lines, mix, lips, and optional highlighted subtitles."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import paxa
from runtime import ROOT

HERE = ROOT / 'scripts'
AUDIO = HERE.parents[1] / 'audio/scripts'                     # the audio skill, next door in the same plugin, holds the shared voice and music scripts
MOODS = {'neutral': (0, 1), 'panic': (14, 1.17), 'deadpan': (-10, .93), 'bright': (9, 1.07)}


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False).replace('<', r'\u003c')


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def run(*args):
    subprocess.run(args, check=True)


def align_words(text, markers, duration):
    # OneCore reports word starts, with zero duration on some languages.
    # Preserve the original punctuation and whitespace between spoken words.
    starts, offsets = [], []
    cursor = 0
    for marker in markers:
        token = marker.get('text') or ''
        pos = text.find(token, cursor)
        t = marker['start']
        if not token or pos < 0 or not 0 <= t < duration or (starts and t <= starts[-1]):
            return []
        starts.append(t)
        offsets.append(pos if offsets else 0)
        cursor = pos + len(token)
    offsets.append(len(text))
    starts.append(duration)
    return [dict(text=text[a:b], start=starts[i], end=starts[i + 1])
            for i, (a, b) in enumerate(zip(offsets, offsets[1:]))]


def timing(line, env, start):
    """Word spans are local to the audio file. Never pass estimates off as aligned speech."""
    duration, fps = env['duration'], env['fps']
    active = [i for i, v in enumerate(env['env']) if v > .08]
    begin = active[0] / fps if active else 0
    end = min(duration, (active[-1] + 1) / fps) if active else duration
    words = line.get('words', [])
    source = 'provided' if words else 'estimated'
    if not words and line.get('markers'):
        words = align_words(line['text'], line['markers'], end)
        if words:
            source = 'windows'
    if words:
        prev = 0
        for word in words:
            if not word['text'] or not prev <= word['start'] < word['end'] <= duration + .001:
                raise ValueError('word times must be ordered and within the recording')
            prev = word['end']
        if ''.join(w['text'] for w in words) != line['text']:
            raise ValueError('word texts must concatenate to line text, including spaces')
        begin, end = words[0]['start'], words[-1]['end']
    return dict(who=line['who'], text=line['text'], t=start, start=start + begin, end=start + end,
                words=words, timing=source,
                kinetic=bool(line.get('kinetic', False)), emphasis=line.get('emphasis', []), color=line.get('color', '#FFE356'))


def split_caption(cue, parts, env):
    """Prefer actual word boundaries, then pauses near each requested phrase break."""
    if not parts:
        return [cue]
    def compact(text):
        return ''.join(text.split())
    if (not isinstance(parts, list) or any(not isinstance(p, str) or not p.strip() for p in parts)
            or compact(''.join(parts)) != compact(cue['text'])):
        raise ValueError('captionParts must reproduce the dialogue in order')
    start, end = cue['start'], cue['end']
    margin = min(.24, (end - start) / (2 * len(parts)))
    pauses, left = [], None
    for i, level in enumerate(env['env']):
        if level <= .08:
            if left is None:
                left = i
        elif left is not None:
            if i - left >= 2:
                pauses.append((cue['t'] + (left + i) / (2 * env['fps']), (i - left) / env['fps']))
            left = None
    chunks, chars, pos = [], 0, 0
    for n, part in enumerate(parts):
        words = []
        chars += len(compact(part))
        last = n == len(parts) - 1
        if cue['words']:
            while pos < len(cue['words']) and len(compact(''.join(w['text'] for w in words))) < len(compact(part)):
                words.append(cue['words'][pos].copy())
                pos += 1
            if compact(''.join(w['text'] for w in words)) != compact(part):
                raise ValueError('captionParts must split at word boundaries')
            words[0]['text'] = words[0]['text'].lstrip()
            words[-1]['text'] = words[-1]['text'].rstrip()
            stop = cue['t'] + words[-1]['end']
            start = cue['t'] + words[0]['start']
        elif last:
            stop = end
        else:
            lo, hi = start + margin, end - margin * (len(parts) - n - 1)
            target = min(hi, max(lo, cue['start'] + (end - cue['start']) * chars / len(compact(cue['text']))))
            # Prefer the sentence pause to shorter gaps inside an enumeration.
            nearby = [(p, width) for p, width in pauses if lo <= p <= hi and abs(p - target) <= .5]
            stop = max(nearby, key=lambda x: x[1] - .25 * abs(x[0] - target), default=(target, 0))[0]
        chunks.append(dict(cue, text=part.strip(), start=start, end=stop, words=words))
        start = stop
    return chunks


def synthesize(line, output, args, engine, adapter=None):
    mood = line.get('emotion', 'neutral')
    if mood not in MOODS:
        raise ValueError(f'emotion is one of {", ".join(MOODS)}, not "{mood}". Any other feeling goes in "feeling", which only --tts paxa plays')
    dp, speed = MOODS[mood]
    settings = dict(text=line['text'], voice=line.get('voice', 'th'), emotion=mood,
                    rate=round(float(line.get('rate', 150)) * speed),
                    pitch=min(100, max(0, int(line.get('pitch', 50)) + dp)))
    if settings['rate'] <= 0:
        raise ValueError('rate must be positive')
    provider = args.provider if engine == 'provider' else [sys.executable, '-X', 'utf8', str(AUDIO / 'tts_espeak.py'),
                                 '{text}', '{out}', '--voice', '{voice}', '--rate', '{rate}', '--pitch', '{pitch}']
    windows = engine == 'windows'
    if adapter:
        identity, generate = adapter(line)
        source = Path(sys.modules[adapter.__module__].__file__)
    else:
        identity = [provider, settings]
        source = HERE / 'windows_voice.ps1' if windows else AUDIO / 'tts_espeak.py'
    revision = hashlib.sha256(source.read_bytes()).hexdigest()
    key = hashlib.sha256(encode([engine, revision, identity]).encode()).hexdigest()
    cache = output.parent / '.voice-cache'
    cache.mkdir(exist_ok=True)
    cached = cache / (key + '.wav')
    markers = cached.with_suffix('.json')
    if not cached.exists() or (windows and not markers.exists()) or args.refresh:
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            wav = Path(tmp).resolve() / 'speech.wav'
            if adapter:
                generate(wav)
            elif windows:
                request = wav.with_suffix('.request.json')
                request.write_text(encode(dict(settings, out=str(wav))), encoding='utf-8')
                run('powershell.exe', '-NoProfile', '-NonInteractive', '-File', source, '-Request', request)
            else:
                run(*(token.format(**settings, out=str(wav)) for token in provider))
            if not wav.is_file() or wav.stat().st_size <= 44:
                raise ValueError('voice provider returned no speech')
            run('ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '44100', Path(tmp) / 'line.wav')
            if windows:
                wav.with_suffix('.wav.json').replace(markers)
            (Path(tmp) / 'line.wav').replace(cached)
    else:
        print('cached', output.name)
    shutil.copyfile(cached, output)
    if windows and markers.exists():
        line['markers'] = read(markers)


def build(args, adapters=None):
    # Only trusted callers can register local synthesis functions. Dialogue JSON
    # can select an engine by name but cannot import or launch a program.
    adapters = {'paxa': paxa.adapter, **(adapters or {})}
    if args.duration is not None and (not math.isfinite(args.duration) or args.duration <= 0):
        raise ValueError('duration must be finite and positive')
    doc = read(args.lines)
    profiles = doc.get('speakers', {}) if isinstance(doc, dict) else {}
    lines = doc['lines'] if isinstance(doc, dict) else doc
    if not lines:
        raise ValueError('empty dialogue')
    if args.provider:
        args.provider = read(args.provider)
        if not isinstance(args.provider, list) or not all(isinstance(i, str) for i in args.provider) or '{out}' not in args.provider:
            raise ValueError('provider must be an argument list with {out}')
    out = args.outdir
    out.mkdir(parents=True, exist_ok=True)
    js, inputs, captions, delays, tracks = [], [], [], [], []
    cursor = 0
    for i, raw in enumerate(lines, 1):
        name = raw['who']
        if not re.fullmatch(r'[\wก-๙-]+', name):
            raise ValueError('invalid speaker name')
        line = {**profiles.get(name, {}), **raw}
        start = round(float(line.get('t', cursor + float(line.get('pause', .12)))), 3)
        if not math.isfinite(start) or start < 0:
            raise ValueError('invalid line start')
        wav = out / f'{i:02d}_{name}.wav'
        engine = line.get('tts', 'provider' if args.provider else args.tts)
        if line.get('audio'):
            engine = 'recording'
            src = Path(line['audio'])
            if not src.is_absolute() and (args.lines.parent / src).is_file():
                src = args.lines.parent / src
            if src.resolve() == wav.resolve():
                raise ValueError('recording and output must differ')
            run('ffmpeg', '-y', '-v', 'error', '-i', src, '-ac', '1', '-ar', '44100', wav)
        elif args.tts == 'none' or engine == 'none':
            raise ValueError(f'line {i} needs a recording')
        elif engine not in ('thai', 'windows') and engine not in adapters and not (engine == 'provider' and args.provider):
            raise ValueError(f'unsupported voice engine at line {i}: {engine}')
        else:
            synthesize(line, wav, args, engine, adapters.get(engine))
        path = wav.with_suffix('.json')
        run(sys.executable, '-X', 'utf8', AUDIO / 'lipsync_envelope.py', wav, path)
        env = read(path)
        if engine in adapters and not any(env['env']):
            raise ValueError(f'Voice adapter returned silence at line {i}. Retry with --refresh.')
        tracks.append(dict(who=name, engine=engine, t=start, duration=env['duration']))
        cursor = max(cursor, start + env['duration'])
        if args.duration is not None and cursor > args.duration + .001:
            raise ValueError(f'line {i} ends at {cursor:.3f}s, beyond clip duration {args.duration}s')
        if args.captions:
            cue = timing(line, env, start)
            if captions and cue['start'] < captions[-1]['end'] - .001:
                raise ValueError(f'overlapping captions at line {i}, adjust t or omit it for auto timing')
            captions.extend(split_caption(cue, line.get('captionParts'), env))
        js.append(f'kit.voice({encode(name)}, {encode(env)}, {start}, {encode(engine)});')
        inputs += ['-i', wav]
        delays.append(round(start * 1000))
    if captions:
        js.append(f'kit.captionTrack({encode(captions)});')
    filters = ''.join(f'[{i}]adelay={delay}[v{i}];' for i, delay in enumerate(delays))
    filters += ''.join(f'[v{i}]' for i in range(len(delays))) + f'amix=inputs={len(delays)}:normalize=0[m]'
    run('ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', filters, '-map', '[m]', '-ac', '1', out / 'mix.wav')
    (out / 'voices.js').write_text('\n'.join(js) + '\n', encoding='utf-8')
    (out / 'timeline.json').write_text(encode(dict(duration=cursor, captions=captions, tracks=tracks)), encoding='utf-8')
    print(f'{len(lines)} lines, {cursor:.3f}s, {out}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lines', type=Path)
    parser.add_argument('outdir', type=Path)
    parser.add_argument('--tts', default='thai', choices=['thai', 'windows', 'paxa', 'none'])
    parser.add_argument('--provider', type=Path, help='trusted local TTS argv JSON')
    parser.add_argument('--duration', type=float, help='fail on dialogue overrun')
    parser.add_argument('--refresh', action='store_true', help='regenerate cached speech')
    parser.add_argument('--captions', action='store_true')
    try:
        build(parser.parse_args())
    except (ValueError, KeyError, OSError) as error:
        parser.error(str(error))
