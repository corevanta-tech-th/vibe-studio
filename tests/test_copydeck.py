"""copy.json: the clip's words are replaceable, and a replacement that does not fit is refused."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/vibe-video/scripts'
PAGE = Path(__file__).resolve().parents[1] / 'skills/vibe-video/assets/example-office.src.html'
sys.path.insert(0, str(SCRIPTS))
import copydeck


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, env=dict(os.environ, PYTHONUTF8='1'))


class CopyDeck(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup); self.tmp = Path(folder.name)
        self.src = PAGE.read_text(encoding='utf-8-sig')
        self.default = copydeck.defaults(self.src)

    def write(self, data):
        path = self.tmp / 'copy.json'; path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8'); return path

    def test_default_fits_and_dump_roundtrips(self):
        self.assertEqual(copydeck.compare(self.default, self.default), ([], []))
        dumped = run(SCRIPTS / 'copydeck.py', PAGE, '--dump')
        self.assertEqual(json.loads(dumped.stdout.decode('utf-8')), self.default)

    def test_refuses_what_would_shift_captions(self):
        bad = json.loads(json.dumps(self.default)); bad['mate'].pop(); bad['extra'] = ['x']; bad['end'][0] = '  '
        errors, _ = copydeck.compare(self.default, bad)
        text = ' | '.join(errors)
        for part in ('copy.mate needs 3 item(s), has 2', 'copy.extra is not in the page', 'copy.end[0] is empty'):
            self.assertIn(part, text)
        self.assertNotEqual(run(SCRIPTS / 'build.py', PAGE, self.tmp / 'x.html', '--copy', self.write(bad)).returncode, 0)
        self.assertFalse((self.tmp / 'x.html').exists())

    def test_long_line_warns(self):
        long = json.loads(json.dumps(self.default)); long['dark'][0] = 'ไฟดับกลางคืนตอนที่ยังไม่ได้กดเซฟอะไรสักอย่าง'
        self.assertTrue(copydeck.compare(self.default, long)[1])

    def test_build_uses_new_words(self):
        new = json.loads(json.dumps(self.default)); new['open'] = ['ทำงานมา 9 ชั่วโมง', 'ลืมกดเซฟอีกแล้ว']
        out = self.tmp / 'new.html'
        done = run(SCRIPTS / 'build.py', PAGE, out, '--copy', self.write(new))
        self.assertEqual(done.returncode, 0, done.stderr.decode('utf-8', 'replace'))
        text = out.read_text(encoding='utf-8')
        self.assertIn('ลืมกดเซฟอีกแล้ว', text); self.assertNotIn('ทำงานมา 8 ชั่วโมง', text)
        plain = self.tmp / 'plain.html'; run(SCRIPTS / 'build.py', PAGE, plain)
        self.assertIn('ทำงานมา 8 ชั่วโมง', plain.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
