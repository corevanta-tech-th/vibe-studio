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


def kit_source():
    """assets/kit.js with the building parts and the demo street (assets/sets/*.js, in name order) pasted at its /*@SETS*/ marker."""
    kit = (ROOT / 'assets/kit.js').read_text(encoding='utf-8')
    if kit.count('/*@SETS*/') != 1:
        raise SystemExit('assets/kit.js needs exactly one /*@SETS*/ marker')
    return kit.replace('/*@SETS*/', '\n'.join(f.read_text(encoding='utf-8') for f in sorted((ROOT / 'assets/sets').glob('*.js'))))


def ensure_three():
    if not (LOCAL / 'three.module.js').is_file():
        npm = shutil.which('npm')
        if not npm:
            raise SystemExit('Install Node.js and run npm ci in ' + str(ADDON))
        subprocess.run([npm, 'install', '--no-audit', '--no-fund'], cwd=ADDON, check=True)
