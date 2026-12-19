"""check.py: structure passes, determinism check and the measurements file."""
import json
from pathlib import Path
import tempfile
import unittest

from test_foundation import ASSETS, SCRIPTS, run


class Passes(unittest.TestCase):
    def test_passes_repeat_and_measurements(self):
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder); page = tmp / 'clip.html'
            run(SCRIPTS / 'build.py', ASSETS / 'example-office.src.html', page)
            log = run(SCRIPTS / 'check.py', page, tmp / 'out', '--views', 't=2', '--passes', 'wire,normals', '--repeat')
            self.assertIn('errors: none', log)
            data = json.loads((tmp / 'out/measurements.json').read_text(encoding='utf-8'))
            self.assertEqual([p['view'] for p in data['pictures']], ['t=2', 't=2&view=wire', 't=2&view=normals'])
            hashes = {p['sha256'] for p in data['pictures']}
            self.assertEqual(len(hashes), 3, 'wire and normals must differ from the final picture and each other')
            for p in data['pictures']:
                self.assertEqual(len(p['sha256']), 64)
                self.assertTrue((tmp / 'out' / p['file']).exists())
            self.assertGreater(data['pictures'][1]['whitePct'], data['pictures'][0]['whitePct'], 'wireframe lines are white')


if __name__ == '__main__':
    unittest.main()
