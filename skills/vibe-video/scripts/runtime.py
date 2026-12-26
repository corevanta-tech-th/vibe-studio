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
    """assets/kit.js with the smooth people (assets/people.js) at /*@PEOPLE*/, the living effects (assets/fx.js) at /*@FX*/ and the building parts and demo street (assets/sets/*.js, in name order) at /*@SETS*/."""
    kit = (ROOT / 'assets/kit.js').read_text(encoding='utf-8')
    parts = {'/*@PEOPLE*/': [ROOT / 'assets/people.js'], '/*@FX*/': [ROOT / 'assets/fx.js'], '/*@SETS*/': sorted((ROOT / 'assets/sets').glob('*.js'))}
    for marker, files in parts.items():
        if kit.count(marker) != 1:
            raise SystemExit(f'assets/kit.js needs exactly one {marker} marker')
        kit = kit.replace(marker, '\n'.join(f.read_text(encoding='utf-8') for f in files))
    return kit


def ensure_three():
    if not (LOCAL / 'three.module.js').is_file():
        npm = shutil.which('npm')
        if not npm:
            raise SystemExit('Install Node.js and run npm ci in ' + str(ADDON))
        subprocess.run([npm, 'install', '--no-audit', '--no-fund'], cwd=ADDON, check=True)
