"""Local dependencies shared by the preview and cue-extraction paths."""
from pathlib import Path
import shutil
import subprocess
import sys

if sys.platform == 'win32':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')

ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / 'assets/remotion-addon'
LOCAL = ADDON / 'node_modules/three/build'


def ensure_three():
    if not (LOCAL / 'three.module.js').is_file():
        npm = shutil.which('npm')
        if not npm:
            raise SystemExit('Install Node.js and run npm ci in ' + str(ADDON))
        subprocess.run([npm, 'install', '--no-audit', '--no-fund'], cwd=ADDON, check=True)
