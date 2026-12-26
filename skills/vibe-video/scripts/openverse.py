"""Find and download openly licensed music and sound effects from Openverse, keeping the credit.

One copy for the whole plugin: this file only runs `skills/audio/scripts/openverse.py`. Same arguments:

    python3 openverse.py search "lofi chill" [--category music|sound_effect] | get <id> out_dir
"""
import pathlib
import runpy
import sys

REAL = pathlib.Path(__file__).resolve().parents[2] / 'audio/scripts/openverse.py'
if __name__ == '__main__':
    if not REAL.is_file():
        sys.exit(f'{pathlib.Path(__file__).name}: {REAL} is missing. The vibe-video and audio skills belong together; reinstall the plugin.')
    sys.path[0] = str(REAL.parent)
    runpy.run_path(str(REAL), run_name='__main__')
