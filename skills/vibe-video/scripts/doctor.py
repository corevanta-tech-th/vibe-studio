"""Check this Python and local tools without installing or modifying anything."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from runtime import ROOT, ADDON, LOCAL


def digest(file):
    return hashlib.sha256(file.read_text(encoding='utf-8').encode()).hexdigest()[:16]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--thai', action='store_true', help='require an actual Thai synthesis')
    parser.add_argument('--compare-kit', type=Path, help='check a second kit.js for drift')
    args = parser.parse_args()
    failures = []

    def check(name, ok, hint, required=True):
        print(f'{"OK" if ok else "FAIL" if required else "optional"} {name}', '' if ok else hint)
        if not ok and required:
            failures.append(name)

    print('Plugin folder', ROOT.parents[1])
    print('Python', sys.executable)
    for tool in ('node', 'npm', 'npx', 'ffmpeg', 'ffprobe'):
        check(tool, shutil.which(tool), 'add to PATH')
    for package in ('numpy', 'scipy', 'PIL', 'playwright'):
        check(package, importlib.util.find_spec(package), 'python -m pip install -r requirements.txt')
    if importlib.util.find_spec('playwright'):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            check('Chromium', Path(pw.chromium.executable_path).exists(),
                  'python -m playwright install ' + ('--with-deps ' if sys.platform.startswith('linux') else '') + 'chromium')
    check('Three + Remotion', (LOCAL / 'three.module.js').exists() and
          (ADDON / 'node_modules/@remotion/cli/package.json').exists(), 'npm ci in ' + str(ADDON))
    for item in ('models/psx-male.glb', 'models/psx-female.glb', 'fonts/kanit-thai-800-normal.woff2',
                 'fonts/kanit-latin-800-normal.woff2'):
        check(item, (ROOT / 'assets' / item).is_file(), 'restore asset')
    kit = digest(ROOT / 'assets/kit.js')
    print('kit', kit)
    check('Building parts', (ROOT / 'assets/sets/00-parts.js').is_file(), 'restore assets/sets')
    if args.compare_kit:
        check('matching kit', args.compare_kit.is_file() and kit == digest(args.compare_kit),
              'build with the original kit or review differences before updating')
    thai = importlib.util.find_spec('espeakng_loader') is not None
    if args.thai and thai:
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / 'probe.wav'
            result = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'scripts/thai_tts.py'),
                                     'ทดสอบ', str(wav)], capture_output=True, timeout=20)
            thai = result.returncode == 0 and wav.is_file() and wav.stat().st_size > 1000
    check('Thai draft voice', thai, 'python -m pip install espeakng-loader', args.thai)
    return int(bool(failures))


if __name__ == '__main__':
    sys.exit(main())
