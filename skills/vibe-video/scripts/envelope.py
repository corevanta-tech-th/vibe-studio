"""Loudness of a voice recording per frame, for a character's mouth.

One copy for the whole plugin: this file only runs `skills/audio/scripts/lipsync_envelope.py`. Same arguments:

    python3 envelope.py voice.mp3 out.json [--fps 30] [--gate 0.06]
"""
import pathlib
import runpy
import sys

REAL = pathlib.Path(__file__).resolve().parents[2] / 'audio/scripts/lipsync_envelope.py'
if __name__ == '__main__':
    if not REAL.is_file():
        sys.exit(f'{pathlib.Path(__file__).name}: {REAL} is missing. The vibe-video and audio skills belong together; reinstall the plugin.')
    sys.path[0] = str(REAL.parent)
    runpy.run_path(str(REAL), run_name='__main__')
