"""pack_preview.py: one offline file, no CDN, timeline drives the page."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from playwright.sync_api import sync_playwright

KIT = Path(__file__).resolve().parents[1] / 'skills/vibe-video'


class Pack(unittest.TestCase):
    def test_offline_preview_scrubs(self):
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder); page, packed = tmp / 'clip.html', tmp / 'preview.html'
            subprocess.run([sys.executable, KIT / 'scripts/build.py', KIT / 'assets/example-office.src.html', page], check=True, capture_output=True)
            args = [sys.executable, KIT / 'scripts/pack_preview.py', page, packed]
            if shutil.which('ffmpeg'):
                wav = tmp / 'tone.wav'
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'sine=d=2', str(wav)], check=True)
                args += ['--audio', wav]
            subprocess.run(args, check=True, capture_output=True)
            text = packed.read_text(encoding='utf-8')
            self.assertNotIn('cdn.jsdelivr', text)
            with sync_playwright() as pw:
                browser = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
                tab = browser.new_page(viewport={'width': 270, 'height': 480})
                errors, remote = [], []
                tab.on('pageerror', lambda e: errors.append(str(e)))
                def route(r):
                    if r.request.url.startswith(('file:', 'data:', 'blob:')): r.continue_()
                    else: remote.append(r.request.url); r.abort()
                tab.route('**/*', route)
                tab.goto(packed.as_uri())
                tab.wait_for_function('window.vibe?.ready', timeout=30000)
                tab.wait_for_function('document.getElementById("pv-o").textContent.includes("/")', timeout=5000)
                def shot(t):
                    tab.evaluate('t => { const b = document.getElementById("pv-t"); b.value = t; b.oninput(); }', t)
                    return tab.screenshot(clip={'x': 0, 'y': 0, 'width': 270, 'height': 380})
                first = shot(5.0); other = shot(12.0)
                self.assertNotEqual(first, other)
                self.assertEqual(first, shot(5.0), 'scrubbing back must give the same frame')
                browser.close()
            self.assertEqual(errors, []); self.assertEqual(remote, [], 'the file must work with no network')


if __name__ == '__main__':
    unittest.main()
