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
from runtime import kit_source  # noqa: E402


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
        with self.assertRaises(cc0.AssetError):
            cc0.parse('hdri:sky~paint')                   # ~paint is for textures only
        with self.assertRaises(cc0.AssetError):
            cc0.parse('tex:asphalt_02~sketch')            # unknown style
        self.assertEqual(cc0.parse('tex:lib:wood/planks@2k~paint'), ('tex', 'lib:wood/planks', '2k', 'paint'))
        src = self.tmp / 'page.src.html'
        src.write_text("<script>/*@KIT*/\nconst ASSETS = /*@ASSETS*/{'sky': 'hdri:x'};</script>", encoding='utf-8')
        self.assertIn('strict JSON', build(src, self.tmp / 'o.html', success=False))

    def test_example_page_builds_offline(self):
        out = self.tmp / 'hdri.html'
        build(ASSETS / 'example-hdri.src.html', out, '--offline')
        text = out.read_text(encoding='utf-8')
        self.assertIn('kit.environment(ASSETS.sky', text)
        self.assertIn('"sky":null', text)

    # ------------------------------------------------------------ curated texture library + ~paint
    def noisy_texture(self, folder, size=128, seed=3):
        """A tiling 'photo' texture: brick-ish blocks plus per-pixel grain, with normal and roughness maps."""
        rng = np.random.default_rng(seed)
        y, x = np.mgrid[:size, :size]
        blocks = (((y // 16) % 2 == 0) ^ (((x + 16 * ((y // 16) % 2)) // 32) % 2 == 0)).astype(np.float32)
        base = np.stack([150 + 40 * blocks, 70 + 20 * blocks, 50 + 10 * blocks], -1)
        img = np.clip(base + rng.normal(0, 22, (size, size, 3)), 0, 255).astype(np.uint8)
        nor = np.clip(np.array([128, 128, 255]) + rng.normal(0, 40, (size, size, 3)), 0, 255).astype(np.uint8)
        rough = np.clip(120 + rng.normal(0, 40, (size, size)), 0, 255).astype(np.uint8)
        folder.mkdir(parents=True, exist_ok=True)
        Image.fromarray(img).save(folder / 'brick_diff_1k.png')
        Image.fromarray(nor).save(folder / 'brick_nor_gl_1k.png')
        Image.fromarray(rough).save(folder / 'brick_rough_1k.png')
        return folder

    def override_library(self):
        """VIBE_TEXTURE_LIBRARY pointing at a library file whose entries use local folders (no network)."""
        self.noisy_texture(self.tmp / 'lib' / 'brick')
        f = self.tmp / 'lib' / 'library.json'
        f.write_text(json.dumps({'categories': {
            'test': {'th': 'ทดสอบ', 'items': {'brick': {'spec': 'tex:./brick', 'th': 'อิฐทดสอบ', 'use': 'tests'}}},
            'brick': {'items': {'red': {'spec': 'tex:./brick', 'th': 'อิฐแดง (local)', 'use': 'tests'}}}}}), encoding='utf-8')
        os.environ['VIBE_TEXTURE_LIBRARY'] = str(f)
        self.addCleanup(os.environ.pop, 'VIBE_TEXTURE_LIBRARY', None)

    def test_library_file_is_valid(self):
        doc = json.loads((ASSETS / 'texture-library.json').read_text(encoding='utf-8'))
        self.assertIn('CC0', doc['license'])
        cats = doc['categories']
        self.assertGreaterEqual(len(cats), 8)
        for want in ('wood', 'brick', 'stone', 'metal', 'fabric', 'ground', 'wall', 'roof'):
            self.assertIn(want, cats)
        specs = []
        for cat, c in cats.items():
            self.assertRegex(cat, r'^[a-z]+$')
            self.assertTrue(c.get('th'), cat)
            self.assertGreaterEqual(len(c['items']), 3, cat)
            for name, e in c['items'].items():
                self.assertRegex(name, r'^[a-z][a-z_]*$')
                self.assertRegex(e['spec'], r'^tex:(ambientcg:[A-Za-z]+\d+[A-Z]?|[a-z0-9_]+)$', f'{cat}/{name}')
                self.assertTrue(e.get('th') and e.get('use'), f'{cat}/{name}')
                if 'kit' in e:
                    self.assertIn(e['kit'], ('sand', 'snow', 'grass', 'dirt', 'asphalt', 'rock', 'tiles', 'wood', 'sidewalk'))
                kind, ref, res, style = cc0.parse(e['spec'])
                self.assertEqual((kind, style), ('tex', None))
                specs.append(e['spec'])
        self.assertEqual(len(specs), len(set(specs)), 'a texture is listed twice')

    def test_library_listing_and_errors(self):
        items = cc0.library_items(['wood', 'roof'])
        self.assertTrue(items and all(c in ('wood', 'roof') for c, _, _ in items))
        with self.assertRaisesRegex(cc0.AssetError, 'have: .*wood'):
            cc0.library_items(['nope'])
        with self.assertRaisesRegex(cc0.AssetError, 'no texture .*planks'):
            cc0.resolve('tex:lib:wood/no_such_thing', offline=True)
        with self.assertRaisesRegex(cc0.AssetError, 'no category'):
            cc0.resolve('tex:lib:candy/stripes', offline=True)
        out = subprocess.run([sys.executable, SCRIPTS / 'cc0.py', 'library', 'roof'], capture_output=True, text=True, timeout=60)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('tex:lib:roof/clay_tiles', out.stdout)

    def test_library_entry_resolves_and_keeps_its_name(self):
        self.override_library()
        p = cc0.resolve('tex:lib:test/brick')
        self.assertEqual((p['kind'], p['library'], p['source']), ('tex', 'test/brick', 'local'))
        self.assertTrue(p['color'].startswith('data:image/jpeg;base64,'))
        self.assertIn('lib:test/brick', cc0.summary(p))
        self.assertEqual(cc0.resolve('tex:lib:brick/red')['library'], 'brick/red')     # an override replaces a built-in entry

    def decode(self, uri, mode):
        return np.asarray(Image.open(io.BytesIO(base64.b64decode(uri.split(',', 1)[1]))).convert(mode), np.float32)

    def test_paint_flattens_colour_and_bumps_and_still_tiles(self):
        self.override_library()
        photo, paint = cc0.resolve('tex:lib:test/brick'), cc0.resolve('tex:lib:test/brick~paint')
        self.assertEqual(paint.get('style'), 'paint')
        self.assertNotIn('style', photo)
        c0, c1 = self.decode(photo['color'], 'RGB'), self.decode(paint['color'], 'RGB')
        grain = lambda a: float(np.abs(np.diff(a, axis=1)).mean())
        self.assertLess(grain(c1), grain(c0) * .5)                                    # fine grain is gone
        self.assertLess(np.abs(c1.mean((0, 1)) - c0.mean((0, 1))).max(), 12)          # same overall colour
        self.assertGreater(c1[:, :, 0].std(), 8)                                     # the block pattern survives
        n0, n1 = self.decode(photo['normal'], 'RGB'), self.decode(paint['normal'], 'RGB')
        flat = np.array([128, 128, 255], np.float32)
        self.assertLess(np.abs(n1 - flat).mean(), np.abs(n0 - flat).mean() * .5)      # softer bumps
        self.assertGreater(self.decode(paint['rough'], 'L').mean(), self.decode(photo['rough'], 'L').mean() + 30)   # matte
        seam = float(np.abs(c1[:, 0] - c1[:, -1]).mean())                            # wrap-around edge vs any neighbour pair
        inner = float(np.abs(c1[:, 60] - c1[:, 61]).mean())
        self.assertLess(seam, inner + 8)

    def test_build_with_library_and_paint(self):
        self.override_library()
        src = self.tmp / 'page.src.html'
        src.write_text('<script type="module">/*@KIT*/\nconst ASSETS = /*@ASSETS*/{"a": "tex:lib:test/brick", "b": "tex:lib:test/brick~paint"};\n</script>',
                       encoding='utf-8')
        out = self.tmp / 'page.html'
        log = build(src, out)
        self.assertIn('lib:test/brick', log)
        line = next(l for l in out.read_text(encoding='utf-8').splitlines() if l.startswith('const ASSETS = '))
        assets = json.loads(line[len('const ASSETS = '):].rstrip(';'))
        self.assertEqual(assets['a']['library'], 'test/brick')
        self.assertEqual(assets['b']['style'], 'paint')
        self.assertNotEqual(assets['a']['color'], assets['b']['color'])

    def test_contact_sheet(self):
        self.override_library()
        png = self.tmp / 'sheet.png'
        self.assertEqual(cc0.contact_sheet(png, ['test'], cols=2, tile=64), [])
        im = Image.open(png)
        self.assertEqual(im.size, (128, 64 + 18))
        self.assertGreater(np.asarray(im.convert('L'))[:64, :64].std(), 5)           # a real picture, not the grey 'missing' tile
        missing = cc0.contact_sheet(self.tmp / 'sheet2.png', ['wood'], offline=True, tile=64)
        self.assertEqual(len(missing), len(cc0.library_items(['wood'])))             # empty cache + offline: every tile marked

    def test_textures_example_builds_offline(self):
        out = self.tmp / 'textures.html'
        log = build(ASSETS / 'example-textures.src.html', out, '--offline')
        text = out.read_text(encoding='utf-8')
        self.assertIn('kit.pbr(ASSETS[key]', text)
        self.assertIn('"brickPaint":null', text)                                     # nothing cached: plain colours, no crash
        self.assertIn('not embedded', log)

    def test_kit_syntax(self):
        node = subprocess.run(['node', '--version'], capture_output=True)
        if node.returncode:
            self.skipTest('node not installed')
        js = self.tmp / 'kit.mjs'
        js.write_text(kit_source(), encoding='utf-8')
        proc = subprocess.run(['node', '--check', js], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == '__main__':
    unittest.main()
