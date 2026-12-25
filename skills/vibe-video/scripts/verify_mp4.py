"""Check a rendered MP4 against what was asked for: frame count, fps, size, codec, colour tags, audio.

Usage: python3 verify_mp4.py clip.mp4 --fps 30 --aspect 9:16 [--frames 381 | --duration 12.7] [--audio | --no-audio]
Exits 1 and prints one line per problem. render.py runs this after every render. Needs ffprobe on PATH or the copy that ships with Remotion.
"""
import argparse, glob, json, pathlib, shutil, subprocess, sys
from runtime import ADDON

SIZES = {'9:16': (1080, 1920), '4:5': (1080, 1350), '1:1': (1080, 1080), '16:9': (1920, 1080)}

def find_ffprobe():
    found = shutil.which('ffprobe')
    if found: return found
    for pattern in ('ffprobe', 'ffprobe.exe'):
        for hit in glob.glob(str(ADDON / 'node_modules/@remotion/compositor-*' / pattern)): return hit
    return None

def probe(path):
    exe = find_ffprobe()
    if not exe: return None
    out = subprocess.run([exe, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)], capture_output=True, check=True)
    return json.loads(out.stdout)

def verify(path, fps, aspect, frames=None, duration=None, audio=None):
    """Return (problems, summary); problems is empty when the file matches. audio: True = required, False = must be absent, None = don't care."""
    path = pathlib.Path(path)
    if not path.is_file() or path.stat().st_size == 0: return [f'{path} was not written'], ''
    info = probe(path)
    if info is None: return [], 'ffprobe not found, skipped the MP4 check'
    problems = []
    video = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    sound = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    if not video: return ['no video stream'], ''
    w, h = SIZES[aspect]
    if (video['width'], video['height']) != (w, h): problems.append(f"size {video['width']}x{video['height']}, expected {w}x{h} for {aspect}")
    num, den = (int(x) for x in video['avg_frame_rate'].split('/')); rate = num / den if den else 0
    if abs(rate - fps) > .01: problems.append(f'{rate:.3f} fps, expected {fps}')
    if video['codec_name'] != 'h264': problems.append(f"codec {video['codec_name']}, expected h264")
    if video.get('pix_fmt') != 'yuv420p': problems.append(f"pixel format {video.get('pix_fmt')}, expected yuv420p (some phones will not play it)")
    if video.get('color_space') not in (None, 'bt709'): problems.append(f"colour space {video['color_space']}, expected bt709")
    count = int(video['nb_frames']) if video.get('nb_frames', '').isdigit() else None
    if frames is None and duration is not None: frames = round(duration * fps)
    if frames is not None and count is not None and count != frames: problems.append(f'{count} frames, expected {frames}')
    length = float(video.get('duration') or info['format']['duration'])
    if audio is True and not sound: problems.append('no audio stream, but sound was asked for')
    if audio is False and sound: problems.append('has an audio stream, but none was asked for')
    if sound:
        if int(sound.get('channels', 0)) < 2: problems.append(f"audio has {sound.get('channels')} channel(s), expected stereo")
        alen = float(sound.get('duration') or info['format']['duration'])
        if abs(alen - length) > .25: problems.append(f'audio runs {alen:.2f} s, video {length:.2f} s')
    summary = f"{video['width']}x{video['height']} {rate:g} fps, {count if count is not None else '?'} frames, {length:.2f} s, " + ('stereo audio' if sound and int(sound.get('channels', 0)) >= 2 else 'audio' if sound else 'no audio')
    return problems, summary

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mp4'); ap.add_argument('--fps', type=float, default=30); ap.add_argument('--aspect', choices=list(SIZES), default='9:16')
    ap.add_argument('--frames', type=int); ap.add_argument('--duration', type=float)
    g = ap.add_mutually_exclusive_group(); g.add_argument('--audio', dest='audio', action='store_const', const=True); g.add_argument('--no-audio', dest='audio', action='store_const', const=False)
    a = ap.parse_args()
    problems, summary = verify(a.mp4, a.fps, a.aspect, a.frames, a.duration, a.audio)
    for p in problems: print('PROBLEM:', p)
    print(summary or 'checked')
    sys.exit(1 if problems else 0)
