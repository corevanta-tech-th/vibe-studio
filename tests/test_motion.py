"""Exercise the built motion template and the production duration reader."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from playwright.sync_api import sync_playwright

KIT = Path(__file__).resolve().parents[1] / 'skills/vibe-video'
ADDON = KIT / 'assets/remotion-addon'


class Motion(unittest.TestCase):
    def test_motion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / 'demo.html'
            subprocess.run([sys.executable, KIT/'scripts/build.py', KIT/'assets/example-motion.src.html', page], check=True)
            subprocess.run([sys.executable, ADDON/'prepare.py', page, '--public-dir', root], check=True)
            self.assertEqual(json.loads((root/'vibe.json').read_text())['duration'], 6.5)
            with sync_playwright() as pw:
                browser = pw.chromium.launch(args=['--allow-file-access-from-files','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
                tab = browser.new_page(viewport={'width':360,'height':640})
                errors = []
                tab.on('pageerror', lambda err: errors.append(str(err)))
                tab.goto((root/'page.html').as_uri()+'?render=1')
                tab.wait_for_function('window.vibe?.ready',timeout=15000)
                def sample(t):
                    return tab.evaluate("""t => {
                        vibe.setTime(t);
                        return [document.getElementById('overlay').toDataURL(),document.getElementById('sub').innerHTML]
                    }""", t)
                start = sample(.17)
                self.assertIn('translateY',start[1])
                self.assertIn('เน้นคำ',sample(5)[1])
                self.assertNotEqual(start[0],sample(2.6)[0])
                self.assertEqual(start,sample(.17))
                self.assertFalse(errors)
                browser.close()
