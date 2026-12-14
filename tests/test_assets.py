"""CC0 asset pipeline (scripts/cc0.py + build.py /*@ASSETS*/). No network and no browser: synthetic local files only."""
import base64
import io
import json
import math
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / 'skills/vibe-video'
SCRIPTS = ROOT / 'scripts'
ASSETS = ROOT / 'assets'
sys.path.insert(0, str(SCRIPTS))
import cc0  # noqa: E402


def rle_hdr(img):
    """New-style RLE .hdr writer (literal runs only), to test the reader's RLE path."""
    h, w, _ = img.shape
    m = img.max(axis=2)
    e = np.where(m > 1e-32, np.floor(np.log2(np.maximum(m, 1e-32))) + 1, 0)
    sc = np.where(m > 1e-32, 256 / np.exp2(e), 0)
    rgbe = np.concatenate([np.clip(img * sc[..., None], 0, 255), np.where(m > 1e-32, e + 128, 0)[..., None]], 2).astype(np.uint8)
    out = bytearray(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n' + f'-Y {h} +X {w}\n'.encode())
    for row in rgbe:
        out += bytes([2, 2, w >> 8, w & 255])
        for c in range(4):
            ch = row[:, c]
            for i in range(0, w, 128):
                part = ch[i:i + 128]
                out += bytes([len(part)]) + part.tobytes()
    return bytes(out)


def sky_hdri(h=64, w=128, sun=(0.3, 0.6, 0.74)):
    d, _ = cc0.directions(h, w)
    img = np.ones((h, w, 3), np.float32) * np.where(d[..., 1:2] > 0, [0.4, 0.55, 0.9], [0.2, 0.18, 0.15]).astype(np.float32)
    s = np.array(sun) / np.linalg.norm(sun)
    img[(d @ s) > math.cos(math.radians(3))] = 2000.0
    return img, s


def build(src, out, *extra, success=True):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    proc = subprocess.run([sys.executable, SCRIPTS / 'build.py', src, out, *extra], env=env, capture_output=True, timeout=120)
    text = (proc.stdout + proc.stderr).decode('utf-8', errors='replace')
    if (proc.returncode == 0) != success:
        raise AssertionError(text)
    return text


class Assets(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        os.environ['VIBE_ASSET_CACHE'] = str(self.tmp / 'cache')
        self.addCleanup(os.environ.pop, 'VIBE_ASSET_CACHE', None)

    def test_hdr_roundtrip_flat_and_rle(self):
        img, _ = sky_hdri(16, 32)
        img[0, 0] = [3.5, 0.25, 0.0]
        for data in (cc0.write_hdr(img), rle_hdr(img)):
            back = cc0.read_hdr(data)
            self.assertEqual(back.shape, img.shape)
            np.testing.assert_allclose(back, img, rtol=0.02, atol=1e-3)

    def test_constant_environment_gives_flat_sh(self):
        img = np.full((64, 128, 3), 0.5, np.float32)
        a = cc0.analyse_hdri(img)
        sh = np.array(a['sh']).reshape(9, 3)
        up, down = cc0.sh_eval(sh, np.array([0, 1, 0.])), cc0.sh_eval(sh, np.array([0, -1, 0.]))
        np.testing.assert_allclose(up, down, rtol=0.03)
        self.assertLess(np.abs(sh[1:]).max(), 0.02 * sh[0].max())
        self.assertFalse(a['sunny'])

    def test_sun_is_found_and_painted_out(self):
        img, s = sky_hdri()
        a = cc0.analyse_hdri(img)
        self.assertTrue(a['sunny'])
        self.assertGreater(np.dot(a['sun']['dir'], s), math.cos(math.radians(4)))
        self.assertGreater(a['sun']['strength'], 0.3)
        sh = np.array(a['sh']).reshape(9, 3)
        self.assertGreater(cc0.sh_eval(sh, np.array([0, 1, 0.]))[2], cc0.sh_eval(sh, np.array([0, -1, 0.]))[2])   # blue sky above
        total = a['sun']['strength'] + float(np.mean(cc0.sh_eval(sh, np.array([0, 1, 0.]))))
        self.assertAlmostEqual(total, 1.1, delta=0.25)

    def test_glb_packer(self):
        bin_ = struct.pack('<9f', 0, 0, 0, 1, 0, 0, 0, 1, 0)
        gltf = {'asset': {'version': '2.0'}, 'buffers': [{'uri': 'tri.bin', 'byteLength': len(bin_)}],
                'bufferViews': [{'buffer': 0, 'byteLength': len(bin_)}],
                'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': 3, 'type': 'VEC3', 'min': [0, 0, 0], 'max': [1, 1, 0]}],
                'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}], 'nodes': [{'mesh': 0}], 'scenes': [{'nodes': [0]}]}
        glb = cc0.pack_glb(gltf, {'tri.bin': bin_}.__getitem__)
        self.assertEqual(glb[:4], b'glTF')
        self.assertEqual(struct.unpack_from('<I', glb, 8)[0], len(glb))
        jl = struct.unpack_from('<I', glb, 12)[0]
        doc = json.loads(glb[20:20 + jl])
        self.assertNotIn('uri', doc['buffers'][0])
        self.assertEqual(glb[28 + jl:28 + jl + len(bin_)], bin_)

    def test_build_embeds_local_assets_and_credits(self):
        img, _ = sky_hdri()
        (self.tmp / 'sky.hdr').write_bytes(cc0.write_hdr(img))
        tex = self.tmp / 'stone'
        tex.mkdir()
        Image.new('RGB', (64, 64), (120, 110, 100)).save(tex / 'stone_diff_1k.jpg')
        Image.new('RGB', (64, 64), (128, 128, 255)).save(tex / 'stone_nor_gl_1k.png')
        Image.new('L', (64, 64), 180).save(tex / 'stone_rough_1k.png')
        src = self.tmp / 'page.src.html'
        src.write_text('<script type="module">/*@KIT*/\nconst ASSETS = /*@ASSETS*/{"sky": "hdri:./sky.hdr", "ground": "tex:./stone"};\n</script>',
                       encoding='utf-8')
        out = self.tmp / 'page.html'
        log = build(src, out)
        self.assertIn('asset sky', log)
        line = next(l for l in out.read_text(encoding='utf-8').splitlines() if l.startswith('const ASSETS = '))
        assets = json.loads(line[len('const ASSETS = '):].rstrip(';'))
        self.assertEqual(assets['sky']['kind'], 'hdri')
        self.assertTrue(assets['sky']['backdrop'].startswith('data:image/jpeg;base64,'))
        self.assertEqual(len(assets['sky']['sh']), 27)
        self.assertEqual(assets['ground']['kind'], 'tex')
        for k in ('color', 'normal', 'rough'):
            Image.open(io.BytesIO(base64.b64decode(assets['ground'][k].split(',', 1)[1]))).verify()
        self.assertIn('local file', (self.tmp / 'page.html.credits.txt').read_text())
        build(src, out)                                   # second build comes from the processed cache
        self.assertTrue(any((self.tmp / 'cache' / 'processed').glob('*.json')))

    def test_zip_texture(self):
        z = self.tmp / 'Rock_1K-JPG.zip'
        with zipfile.ZipFile(z, 'w') as f:
            for name, colour in (('Rock_1K-JPG_Color.jpg', (90, 90, 90)), ('Rock_1K-JPG_NormalGL.jpg', (128, 128, 255)),
                                 ('Rock_1K-JPG_NormalDX.jpg', (128, 128, 0)), ('Rock_1K-JPG_Roughness.jpg', (200, 200, 200))):
                b = io.BytesIO(); Image.new('RGB', (32, 32), colour).save(b, 'JPEG'); f.writestr(name, b.getvalue())
        p = cc0.resolve('tex:./Rock_1K-JPG.zip', base=self.tmp)
        nor = Image.open(io.BytesIO(base64.b64decode(p['normal'].split(',', 1)[1]))).convert('RGB')
        self.assertGreater(nor.getpixel((0, 0))[2], 200)          # picked the OpenGL normal map, not DirectX

    def test_offline_failure_falls_back_to_null(self):
        src = self.tmp / 'page.src.html'
        src.write_text('<script type="module">/*@KIT*/\nconst ASSETS = /*@ASSETS*/{"sky": "hdri:never_downloaded_sky"};\n</script>', encoding='utf-8')
        out = self.tmp / 'page.html'
        log = build(src, out, '--offline')
        self.assertIn('not embedded', log)
        self.assertIn('const ASSETS = {"sky":null}', out.read_text(encoding='utf-8'))
        self.assertFalse((self.tmp / 'page.html.credits.txt').exists())

    def test_bad_spec_and_bad_json(self):
        with self.assertRaises(cc0.AssetError):
            cc0.parse('picture:foo')
        src = self.tmp / 'page.src.html'
        src.write_text("<script>/*@KIT*/\nconst ASSETS = /*@ASSETS*/{'sky': 'hdri:x'};</script>", encoding='utf-8')
        self.assertIn('strict JSON', build(src, self.tmp / 'o.html', success=False))

    def test_example_page_builds_offline(self):
        out = self.tmp / 'hdri.html'
        build(ASSETS / 'example-hdri.src.html', out, '--offline')
        text = out.read_text(encoding='utf-8')
        self.assertIn('kit.environment(ASSETS.sky', text)
        self.assertIn('"sky":null', text)

    def test_kit_syntax(self):
        node = subprocess.run(['node', '--version'], capture_output=True)
        if node.returncode:
            self.skipTest('node not installed')
        js = self.tmp / 'kit.mjs'
        js.write_text((ASSETS / 'kit.js').read_text(encoding='utf-8'), encoding='utf-8')
        proc = subprocess.run(['node', '--check', js], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == '__main__':
    unittest.main()
