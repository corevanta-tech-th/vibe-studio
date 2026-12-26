"""Offline draft voice (Thai and about 100 other languages, eSpeak NG): robotic, for timing only.

One copy for the whole plugin: this file only runs `skills/audio/scripts/tts_espeak.py`. Same arguments:

    python3 thai_tts.py "เข้ามาก่อนจ้า!" out.wav [--voice th] [--rate 150] [--pitch 50]
"""
import pathlib
import runpy
import sys

REAL = pathlib.Path(__file__).resolve().parents[2] / 'audio/scripts/tts_espeak.py'
if __name__ == '__main__':
    if not REAL.is_file():
        sys.exit(f'{pathlib.Path(__file__).name}: {REAL} is missing. The vibe-video and audio skills belong together; reinstall the plugin.')
    sys.path[0] = str(REAL.parent)
    runpy.run_path(str(REAL), run_name='__main__')
