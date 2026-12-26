"""inspectFrame's foreground-prop check under node (no browser): an umbrella canopy over the lens is reported, a plain street is not."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ASSETS = Path(__file__).resolve().parents[1] / 'skills/vibe-video/assets'
sys.path.insert(0, str(ASSETS.parent / 'scripts'))
from runtime import kit_source
THREE = ASSETS / 'remotion-addon/node_modules/three/build/three.module.js'

HARNESS = r'''
import * as THREE from '@THREE@';
import fs from 'fs';
const any = () => new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => 0 : k === 'then' ? undefined
  : k === 'data' ? new Uint8ClampedArray(64 * 64 * 4) : (k === 'width' || k === 'height' ? 64 : any()), apply: () => any(), set: () => true, construct: () => any() });
globalThis.document = { createElement: () => ({ getContext: () => any(), style: {}, width: 64, height: 64, appendChild() {}, addEventListener() {} }),
  getElementById: () => null, body: any(), documentElement: any(), addEventListener() {} };
globalThis.window = globalThis; globalThis.innerWidth = 1080; globalThis.innerHeight = 1920; globalThis.location = { search: '?render=1' };
globalThis.addEventListener = () => {};
const createKit = new Function('THREE', fs.readFileSync('@KIT@', 'utf8') + '\nreturn createKit;')(THREE);
const notes = (set, umbrella, size, side) => {
  const kit = createKit(THREE, any()); kit.buildScene(set);
  kit.makeCharacter({ name: 'A' }).root.position.set(0, 0, 0);
  if (umbrella) { const g = new THREE.Group(); g.name = 'umbrella'; const c = new THREE.Mesh(new THREE.ConeGeometry(.75, .34, 12), kit.mat('#335'));
    c.position.set(0, 1.67, .41); g.add(c); kit.world.add(g); }
  const shots = [{ t: [0, 3], shot: { on: 'A', size, side } }];
  kit.run({ duration: 3, shots, frame(T) { kit.runShots(shots, T); } }); window.vibe.setTime(1);
  return window.vibe.inspectFrame().filter(s => s.startsWith('foreground'));
};
const clean = [];
for (const set of ['soi']) for (const size of ['fs', 'ms', 'mcu', 'cu']) for (const side of [0, 150]) clean.push(...notes(set, false, size, side));
console.log(JSON.stringify({ umbrella: notes('soi', true, 'mcu', 0), clean }));
'''


class FrameChecks(unittest.TestCase):
    def test_foreground_prop(self):
        if shutil.which('node') is None or not THREE.exists():
            self.skipTest('node or three (npm ci in remotion-addon) missing')
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'run.mjs'
            (Path(d) / 'kit.js').write_text(kit_source(), encoding='utf-8')
            f.write_text(HARNESS.replace('@THREE@', THREE.as_uri()).replace('@KIT@', (Path(d) / 'kit.js').as_posix()))
            out = subprocess.run(['node', str(f)], capture_output=True, text=True, timeout=300)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        r = json.loads(out.stdout.strip().splitlines()[-1])
        self.assertEqual(len(r['umbrella']), 1, r)
        self.assertIn('umbrella', r['umbrella'][0])
        self.assertEqual(r['clean'], [])


if __name__ == '__main__':
    unittest.main()
