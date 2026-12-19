"""Real-world CC0 assets for vibe-video: HDRI skies/light, PBR textures and GLB models from Poly Haven and ambientCG,
plus rigged, animated characters you download once (Quaternius, Kenney, …) and import into the cache.

Usage:
  python3 cc0.py search hdri sunset            # Poly Haven HDRIs whose name, tags or categories match
  python3 cc0.py search tex asphalt [--ambientcg]
  python3 cc0.py search model bench
  python3 cc0.py fetch hdri:kloofendal_48d_partly_cloudy [tex:aerial_asphalt_01 …]   # download, process, cache, print a summary
  python3 cc0.py library [wood brick …]       # the curated texture library: categories, names, what each is good for
  python3 cc0.py prefetch [wood brick …] [--paint]   # download library textures now, so pages build offline later
  python3 cc0.py sheet out.png [wood …] [--paint]    # contact sheet (PNG) of the library's colour maps, to pick by eye
  python3 cc0.py import-character pack.zip --source "Quaternius Universal Base Characters"   # rigged GLB/glTF → cache
  python3 cc0.py characters                   # imported characters: name, bones, clips, source, licence

Asset specs (used in a page's /*@ASSETS*/{…} block, see references/api.md "Real-world CC0 assets"):
  hdri:<polyhaven id>[@1k|2k|4k]         sky backdrop + sun + ambient light (default 2k)
  hdri:<path to .hdr>                    a local Radiance .hdr file
  tex:<polyhaven id>[@1k|2k]             colour + normal + roughness maps (default 1k)
  tex:ambientcg:<Id>[@1k|2k]             the same from ambientCG (e.g. tex:ambientcg:Asphalt026C)
  tex:<folder>                           local folder with *color*/*diff*, *normal*/*nor_gl*, *rough* images
  tex:lib:<category>/<name>              an entry of the curated library assets/texture-library.json (wood, brick, stone,
                                         metal, fabric, ground, wall, roof, floor, road; `python3 cc0.py library`)
  tex:…~paint                            any texture made hand-painted: flat colour patches, softer bumps (toon / Arcane looks)
  model:<polyhaven id>[@1k|2k]           glTF model packed into one GLB (default 1k)
  model:<path to .glb>                   a local GLB
  char:<name>                            a character imported with import-character (kit.actor: skeleton + clips)
  char:<path to .glb|.gltf>              a local rigged GLB / glTF (not stored in the repo or the cache)

build.py calls resolve() for every entry: downloads are cached (VIBE_ASSET_CACHE, else the user cache folder), so a page
builds offline once its assets were fetched. A failed download returns None and the page falls back to the kit's own look.

Licences: Poly Haven and ambientCG assets are CC0 (no credit required). Imported characters keep the licence given to
import-character (default CC0: Quaternius and Kenney packs are CC0, check the pack's own page); credits.txt names it. Poly Haven's API terms ask every client to send a
unique User-Agent and to say the assets came from Poly Haven, so build.py writes "Powered by Poly Haven" into
<page>.credits.txt.
"""
import argparse, base64, hashlib, io, json, math, os, pathlib, re, sys, urllib.parse, urllib.request, zipfile

import numpy as np

UA = os.environ.get('VIBE_ASSET_UA', 'vibe-studio-assets/1.0')
PH = 'https://api.polyhaven.com'
ACG = 'https://ambientcg.com'
TIMEOUT = 60
VERSION = 1          # bump when processing changes, so cached results are rebuilt


class AssetError(Exception):
    pass


def cache_dir():
    if os.environ.get('VIBE_ASSET_CACHE'):
        d = pathlib.Path(os.environ['VIBE_ASSET_CACHE'])
    elif sys.platform == 'win32':
        d = pathlib.Path(os.environ.get('LOCALAPPDATA', pathlib.Path.home())) / 'vibe-studio' / 'assets'
    else:
        d = pathlib.Path(os.environ.get('XDG_CACHE_HOME', pathlib.Path.home() / '.cache')) / 'vibe-studio' / 'assets'
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---------------------------------------------------------------- network + cache
def http(url, offline=False):
    """GET bytes, cached by URL. offline=True only reads the cache."""
    key = hashlib.sha256(url.encode()).hexdigest()[:24]
    path = cache_dir() / 'raw' / key
    if path.exists():
        return path.read_bytes()
    if offline:
        raise AssetError(f'not in the cache and --offline: {url}')
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            data = r.read()
    except Exception as e:  # network errors, HTTP errors, proxies
        raise AssetError(f'download failed: {url} ({e})') from None
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.part')
    tmp.write_bytes(data)
    tmp.replace(path)
    return data


def http_json(url, offline=False):
    try:
        return json.loads(http(url, offline))
    except json.JSONDecodeError:
        raise AssetError(f'not JSON: {url}') from None


def b64(data):
    return base64.b64encode(data).decode()


def data_uri(data, mime):
    return f'data:{mime};base64,{b64(data)}'


# ---------------------------------------------------------------- Radiance .hdr
def read_hdr(data):
    """Decode a Radiance RGBE (.hdr) file → float32 array (H, W, 3), linear. Handles flat and new-style RLE scanlines."""
    pos, header = 0, []
    while True:
        end = data.index(b'\n', pos)
        line = data[pos:end].decode('latin-1').strip()
        pos = end + 1
        if not line:
            break
        header.append(line)
    if not header or not header[0].startswith('#?'):
        raise AssetError('not a Radiance .hdr file')
    if any(h.startswith('FORMAT=') and 'rgbe' not in h for h in header):
        raise AssetError('only 32-bit_rle_rgbe .hdr files are supported')
    end = data.index(b'\n', pos)
    res = data[pos:end].decode('latin-1').split()
    pos = end + 1
    if len(res) != 4 or res[0] not in ('-Y', '+Y') or res[2] != '+X':
        raise AssetError('unsupported .hdr orientation ' + ' '.join(res))
    h, w = int(res[1]), int(res[3])
    out = np.empty((h, w, 4), np.uint8)
    buf = memoryview(data)
    for y in range(h):
        if 8 <= w < 32768 and buf[pos] == 2 and buf[pos + 1] == 2 and not buf[pos + 2] & 0x80:
            if (buf[pos + 2] << 8 | buf[pos + 3]) != w:
                raise AssetError('bad .hdr scanline')
            pos += 4
            for c in range(4):
                row = bytearray()
                while len(row) < w:
                    n = buf[pos]
                    if n > 128:
                        row += bytes([buf[pos + 1]]) * (n - 128)
                        pos += 2
                    else:
                        row += buf[pos + 1:pos + 1 + n]
                        pos += 1 + n
                out[y, :, c] = np.frombuffer(bytes(row[:w]), np.uint8)
        else:  # flat (uncompressed) scanline
            out[y] = np.frombuffer(bytes(buf[pos:pos + 4 * w]), np.uint8).reshape(w, 4)
            pos += 4 * w
    e = out[..., 3].astype(np.int32)
    scale = np.where(e > 0, np.ldexp(1.0, e - 136), 0.0).astype(np.float32)
    img = out[..., :3].astype(np.float32) * scale[..., None]
    return img[::-1] if res[0] == '+Y' else img


def write_hdr(img):
    """Encode float (H, W, 3) as a flat RGBE .hdr (used by tests and local tools)."""
    img = np.asarray(img, np.float32)
    h, w, _ = img.shape
    m = img.max(axis=2)
    mant, ex = np.frexp(m)
    scale = np.where(m > 1e-32, mant * 256.0 / np.maximum(m, 1e-32), 0)
    rgbe = np.zeros((h, w, 4), np.uint8)
    rgbe[..., :3] = np.clip(img * scale[..., None], 0, 255).astype(np.uint8)
    rgbe[..., 3] = np.where(m > 1e-32, ex + 128, 0).astype(np.uint8)
    head = f'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n'.encode()
    return head + rgbe.tobytes()


# ---------------------------------------------------------------- HDRI → light
def directions(h, w):
    """Unit direction and solid angle per pixel, in three.js's equirect convention (top row = +y, u = atan2(z, x))."""
    v = 1 - (np.arange(h) + .5) / h
    u = (np.arange(w) + .5) / w
    lat = (v - .5) * math.pi
    phi = (u - .5) * 2 * math.pi
    cl, sl = np.cos(lat)[:, None], np.sin(lat)[:, None]
    d = np.stack([np.cos(phi)[None, :] * cl, np.broadcast_to(sl, (h, w)), np.sin(phi)[None, :] * cl], -1)
    dw = (2 * math.pi / w) * (math.pi / h) * np.broadcast_to(cl, (h, w))
    return d, dw


def sh_basis(d):
    x, y, z = d[..., 0], d[..., 1], d[..., 2]
    return np.stack([np.full_like(x, .282095), .488603 * y, .488603 * z, .488603 * x, 1.092548 * x * y, 1.092548 * y * z,
                     .315392 * (3 * z * z - 1), 1.092548 * x * z, .546274 * (x * x - y * y)], -1)


SH_BAND = np.array([math.pi, 2 * math.pi / 3, 2 * math.pi / 3, 2 * math.pi / 3] + [math.pi / 4] * 5)


def sh_eval(c, n):
    """Diffuse ambient (irradiance / π) for unit normal n from coefficients c (9, 3); same formula as kit.js."""
    return sh_basis(np.asarray(n, np.float64)) @ c


def downsample(img, w):
    h0, w0, _ = img.shape
    f = max(1, w0 // w)
    h1, w1 = h0 // f, w0 // f
    return img[:h1 * f, :w1 * f].reshape(h1, f, w1, f, 3).mean(axis=(1, 3))


def lum(rgb):
    return rgb @ np.array([.2126, .7152, .0722])


def analyse_hdri(img, target=1.1):
    """Split an HDRI into a sun (direction, colour, strength) and the rest of the sky as order-2 SH irradiance.
    Everything is scaled by one exposure so that sun-at-normal-incidence + ambient-from-above ≈ target (the kit's range)."""
    small = downsample(img.astype(np.float64), 512)
    h, w, _ = small.shape
    d, dw = directions(h, w)
    L = lum(small)
    upper = L[: h // 2]
    med = float(np.median(upper)) + 1e-9
    peak_i = np.unravel_index(np.argmax(L), L.shape)
    peak, pd = float(L[peak_i]), d[peak_i]
    ang = np.degrees(np.arccos(np.clip(d @ pd, -1, 1)))
    sunny = peak > 40 * med
    radius = 8 if sunny else 25
    mask = (ang < radius) & (L > (.05 if sunny else .5) * peak)
    E = (small * dw[..., None])[mask].sum(0)                       # sun irradiance at normal incidence (rgb)
    sdir = (d * (L * dw)[..., None])[mask].sum(0)
    sdir = sdir / (np.linalg.norm(sdir) + 1e-12)
    rest = small.copy()
    if sunny:                                                       # paint the sun out with the sky around it
        ring = (ang >= radius) & (ang < radius + 6)
        rest[mask] = small[ring].mean(0) if ring.any() else 0
    else:
        E = E * 0                                                   # overcast: no distinct sun, the sky is the light
    coeff = np.einsum('hwk,hwc,hw->kc', sh_basis(d), rest, dw) * (SH_BAND / math.pi)[:, None]
    amb_up = float(lum(sh_eval(coeff, [0, 1, 0])))
    sun_e = float(lum(E)) / math.pi
    k = target / max(sun_e + amb_up, 1e-9)
    if sdir[1] < .03:                                               # sun at or under the horizon: keep its colour, no direct light
        sdir = np.array([sdir[0], .03, sdir[2]])
        sdir /= np.linalg.norm(sdir)
        sun_e *= 0
    col = E / max(E.max(), 1e-12) if E.max() > 0 else np.ones(3)
    hz = (np.abs(np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1))) - 2) < 3)
    horizon = soft_clip(small[hz].mean(0) * k)
    return {'sun': {'dir': [round(float(x), 4) for x in sdir], 'color': [round(float(x), 4) for x in col],
                    'strength': round(sun_e * k, 4)},
            'sh': [round(float(x), 5) for x in (coeff * k).reshape(-1)],
            'horizon': '#' + ''.join(f'{int(round(srgb(x) * 255)):02x}' for x in horizon),
            'exposure': k, 'sunny': bool(sunny)}


def soft_clip(x, knee=.8):
    """Linear below the knee, then rolls off to 1 (keeps the sun's glow without hard clipping)."""
    x = np.asarray(x, np.float64)
    over = np.maximum(x - knee, 0)
    return np.where(x <= knee, x, knee + (1 - knee) * (1 - np.exp(-over / (1 - knee))))


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - .055)


def backdrop_jpeg(img, k, width=2048, quality=90):
    from PIL import Image
    w0 = img.shape[1]
    small = downsample(img.astype(np.float64), min(width, w0)) if w0 > width else img
    rgb = (srgb(soft_clip(small * k)) * 255 + .5).astype(np.uint8)
    out = io.BytesIO()
    Image.fromarray(rgb).save(out, 'JPEG', quality=quality, optimize=True)
    return out.getvalue()


def process_hdri(raw, res):
    img = read_hdr(raw)
    info = analyse_hdri(img)
    width = {'1k': 1024, '2k': 2048, '4k': 4096}.get(res, 2048)
    info['backdrop'] = data_uri(backdrop_jpeg(img, info.pop('exposure'), width), 'image/jpeg')
    return info


# ---------------------------------------------------------------- textures
MAPS = {'color': ('diff', 'diffuse', 'color', 'col', 'albedo', 'basecolor'),
        'normal': ('nor_gl', 'normalgl', 'normal_gl', 'normal', 'nor'),
        'rough': ('rough', 'roughness')}


def pick_map(names, kind):
    """Pick the file for a map kind from file names (Poly Haven: _diff_ / _nor_gl_ / _rough_; ambientCG: _Color / _NormalGL / _Roughness)."""
    best = None
    for n in names:
        stem = re.sub(r'[^a-z0-9]+', '_', pathlib.Path(n).stem.lower())
        parts = stem.split('_')
        for rank, key in enumerate(MAPS[kind]):
            if key in parts or ('_' in key and key in stem) or stem.endswith(key):
                if kind == 'normal' and ('nor_dx' in stem or 'normaldx' in stem):
                    continue
                if best is None or rank < best[0]:
                    best = (rank, n)
                break
    return best and best[1]


def to_jpeg(data, max_side=2048, quality=88, gray=False):
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    im = im.convert('L' if gray else 'RGB')
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    out = io.BytesIO()
    im.save(out, 'JPEG', quality=quality, optimize=True)
    return out.getvalue()


def texture_payload(files, res, style=None):
    side = {'1k': 1024, '2k': 2048, '4k': 4096}.get(res, 1024)
    out = {}
    for kind in MAPS:
        name = pick_map(list(files), kind)
        data = files[name] if name else None
        if data is not None and style == 'paint':
            data = PAINT[kind](data)
        out[kind] = data_uri(to_jpeg(data, side, gray=kind == 'rough'), 'image/jpeg') if name else None
    if not out['color']:
        raise AssetError('no colour map found among ' + ', '.join(sorted(files)))
    if style:
        out['style'] = style
    return out


# ---------------------------------------------------------------- ~paint: hand-painted textures (toon / Arcane looks)
def _wrap_filter(im, filt, pad=8):
    """Apply a PIL filter with wrap-around edges, so a tiling texture still tiles afterwards."""
    from PIL import Image
    a = np.asarray(im)
    padded = np.pad(a, [(pad, pad), (pad, pad)] + [(0, 0)] * (a.ndim - 2), mode='wrap')
    out = np.asarray(Image.fromarray(padded).filter(filt))
    return Image.fromarray(np.ascontiguousarray(out[pad:-pad, pad:-pad]))


def _open(data, mode):
    from PIL import Image
    return Image.open(io.BytesIO(data)).convert(mode)


def _png(im):
    out = io.BytesIO()
    im.save(out, 'PNG')
    return out.getvalue()


def paint_color(data, colours=14):
    """Photo → painted: small details melt into flat patches of a few colours, edges stay soft. Keeps the texture tiling."""
    from PIL import Image, ImageFilter
    im = _open(data, 'RGB')
    w, h = im.size
    small = im.resize((max(16, w // 2), max(16, h // 2)), Image.LANCZOS)
    small = _wrap_filter(small, ImageFilter.MedianFilter(5))
    small = small.quantize(colors=colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    small = _wrap_filter(small, ImageFilter.ModeFilter(5))
    return _png(_wrap_filter(small.resize((w, h), Image.LANCZOS), ImageFilter.GaussianBlur(.7)))


def paint_normal(data, keep=.45):
    """Bumps of a painted surface: the big shapes stay, the photo's fine grain goes."""
    from PIL import Image, ImageFilter
    im = _wrap_filter(_open(data, 'RGB'), ImageFilter.GaussianBlur(2))
    a = np.asarray(im, np.float32)
    a = a * keep + np.array([128, 128, 255], np.float32) * (1 - keep)
    return _png(Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)))


def paint_rough(data):
    """Paint is matte: roughness pulled up and smoothed."""
    from PIL import Image, ImageFilter
    im = _wrap_filter(_open(data, 'L'), ImageFilter.GaussianBlur(2))
    a = np.asarray(im, np.float32) * .4 + 215 * .6
    return _png(Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8)))


PAINT = {'color': paint_color, 'normal': paint_normal, 'rough': paint_rough}
STYLES = ('paint',)


# ---------------------------------------------------------------- curated texture library (assets/texture-library.json)
LIBRARY_FILE = pathlib.Path(__file__).resolve().parents[1] / 'assets' / 'texture-library.json'


def library():
    """{category: {'th': …, 'items': {name: entry}}}. VIBE_TEXTURE_LIBRARY names an extra JSON file of the same shape
    whose categories and entries are added (or replace ours); a local path in its specs is relative to that file."""
    cats = {}
    files = [LIBRARY_FILE] + ([pathlib.Path(os.environ['VIBE_TEXTURE_LIBRARY'])] if os.environ.get('VIBE_TEXTURE_LIBRARY') else [])
    for f in files:
        try:
            doc = json.loads(f.read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError) as e:
            raise AssetError(f'cannot read texture library {f}: {e}') from None
        for cat, c in doc.get('categories', {}).items():
            slot = cats.setdefault(cat, {'th': c.get('th', cat), 'items': {}})
            for name, entry in c.get('items', {}).items():
                slot['items'][name] = dict(entry, _base=str(f.parent))
    return cats


def library_items(categories=None):
    """[(category, name, entry)] in library order, optionally only some categories (unknown names raise)."""
    cats = library()
    for c in categories or []:
        if c not in cats:
            raise AssetError(f'no texture category {c!r} (have: {" ".join(cats)})')
    return [(c, n, e) for c, v in cats.items() if not categories or c in categories for n, e in v['items'].items()]


def library_entry(ref):
    """'wood/planks' → the entry, or AssetError naming what exists."""
    cats = library()
    cat, _, name = ref.partition('/')
    if cat not in cats:
        raise AssetError(f'tex:lib:{ref}: no category {cat!r} (have: {" ".join(cats)})')
    items = cats[cat]['items']
    if name not in items:
        raise AssetError(f'tex:lib:{ref}: no texture {name!r} in {cat} (have: {" ".join(items)})')
    return items[name]


# ---------------------------------------------------------------- glTF → GLB
def pack_glb(gltf, read):
    """Pack a .gltf (dict) whose buffers/images are separate files into one GLB. read(uri) → bytes."""
    gltf = json.loads(json.dumps(gltf))
    blob = bytearray()

    def add(data):
        while len(blob) % 4:
            blob.append(0)
        off = len(blob)
        blob.extend(data)
        return off

    offsets = []
    for b in gltf.get('buffers', []):
        uri = b.get('uri', '')
        data = base64.b64decode(uri.split(',', 1)[1]) if uri.startswith('data:') else read(urllib.parse.unquote(uri))
        offsets.append(add(data))
    for v in gltf.get('bufferViews', []):
        v['byteOffset'] = v.get('byteOffset', 0) + offsets[v.get('buffer', 0)]
        v['buffer'] = 0
    views = gltf.setdefault('bufferViews', [])
    for img in gltf.get('images', []):
        uri = img.pop('uri', None)
        if uri is None:
            continue
        data = base64.b64decode(uri.split(',', 1)[1]) if uri.startswith('data:') else read(urllib.parse.unquote(uri))
        mime = 'image/png' if data[:4] == b'\x89PNG' else 'image/jpeg'
        if mime == 'image/jpeg' and data[:2] != b'\xff\xd8':     # webp/ktx etc.: re-encode to JPEG
            data = to_jpeg(data)
        views.append({'buffer': 0, 'byteOffset': add(data), 'byteLength': len(data)})
        img['bufferView'] = len(views) - 1
        img['mimeType'] = mime
    while len(blob) % 4:
        blob.append(0)
    gltf['buffers'] = [{'byteLength': len(blob)}]
    js = json.dumps(gltf, separators=(',', ':')).encode()
    js += b' ' * (-len(js) % 4)
    total = 12 + 8 + len(js) + 8 + len(blob)
    return (b'glTF' + (2).to_bytes(4, 'little') + total.to_bytes(4, 'little') +
            len(js).to_bytes(4, 'little') + b'JSON' + js + len(blob).to_bytes(4, 'little') + b'BIN\x00' + bytes(blob))


# ---------------------------------------------------------------- sources
def ph_files(asset_id, offline):
    return http_json(f'{PH}/files/{urllib.parse.quote(asset_id)}', offline)


def pick_res(table, res):
    if res in table:
        return res
    order = ['1k', '2k', '4k', '8k', '16k']
    have = [r for r in order if r in table]
    if not have:
        raise AssetError('no resolutions listed')
    return min(have, key=lambda r: abs(order.index(r) - order.index(res if res in order else '1k')))


def polyhaven_hdri(asset_id, res, offline):
    files = ph_files(asset_id, offline)
    if 'hdri' not in files:
        raise AssetError(f'{asset_id} is not a Poly Haven HDRI')
    r = pick_res(files['hdri'], res)
    f = files['hdri'][r].get('hdr') or next(iter(files['hdri'][r].values()))
    return http(f['url'], offline), f.get('md5', '')


def polyhaven_texture(asset_id, res, offline):
    files = ph_files(asset_id, offline)
    got = {}
    for name, table in files.items():
        if not isinstance(table, dict) or name in ('blend', 'gltf', 'mtlx'):
            continue
        try:
            r = pick_res(table, res)
        except AssetError:
            continue
        f = table[r].get('jpg') or table[r].get('png')
        if f and f.get('url'):
            got[name] = f
    wanted = {k: pick_map(list(got), k) for k in MAPS}
    if not wanted['color']:
        raise AssetError(f'{asset_id}: no colour map among ' + ', '.join(sorted(got)))
    return {got[n]['url'].rsplit('/', 1)[-1]: http(got[n]['url'], offline) for n in wanted.values() if n}


def polyhaven_model(asset_id, res, offline):
    files = ph_files(asset_id, offline)
    if 'gltf' not in files:
        raise AssetError(f'{asset_id} has no glTF download (is it a Poly Haven model?)')
    r = pick_res(files['gltf'], res)
    entry = files['gltf'][r]['gltf']
    gltf = json.loads(http(entry['url'], offline))
    inc = {k.lstrip('./'): v['url'] for k, v in (entry.get('include') or {}).items()}

    def read(uri):
        key = uri.lstrip('./')
        url = inc.get(key) or urllib.parse.urljoin(entry['url'], uri)
        return http(url, offline)
    return pack_glb(gltf, read)


def walk(obj):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk(v)


def ambientcg_texture(asset_id, res, offline):
    attr = f'{res.upper()}-JPG'
    url = None
    try:   # API v3 (download fields are not documented: look for any zip link that names the attribute)
        meta = http_json(f'{ACG}/api/v3/assets?id={urllib.parse.quote(asset_id)}&include=downloads', offline)
        for d in walk(meta):
            for k in ('rawLink', 'url', 'downloadLink', 'link', 'href'):
                link = d.get(k)
                if isinstance(link, str) and attr.lower() in link.lower() and '.zip' in link.lower():
                    url = link
                    break
            if url:
                break
    except AssetError:
        pass
    url = url or f'{ACG}/get?file={urllib.parse.quote(asset_id)}_{attr}.zip'
    raw = http(url, offline)
    try:
        z = zipfile.ZipFile(io.BytesIO(raw))
    except zipfile.BadZipFile:
        raise AssetError(f'ambientCG did not return a zip for {asset_id} ({url})') from None
    return {n: z.read(n) for n in z.namelist() if n.lower().endswith(('.jpg', '.jpeg', '.png'))}


def local_texture(folder):
    folder = pathlib.Path(folder)
    if folder.suffix.lower() == '.zip':
        z = zipfile.ZipFile(folder)
        return {n: z.read(n) for n in z.namelist() if n.lower().endswith(('.jpg', '.jpeg', '.png'))}
    return {p.name: p.read_bytes() for p in folder.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png')}


# ---------------------------------------------------------------- resolve
SPEC = re.compile(r'^(hdri|tex|model|char):(.+?)(?:@(\dk))?(?:~(\w+))?$')


def parse(spec):
    """'tex:lib:wood/planks@2k~paint' → ('tex', 'lib:wood/planks', '2k', 'paint')."""
    m = SPEC.match(spec.strip())
    if not m:
        raise AssetError(f'bad asset spec {spec!r} (want hdri:<id>, tex:<id>, tex:ambientcg:<Id>, tex:lib:<category>/<name> '
                         'model:<id> or char:<imported name>)')
    kind, ref, res, style = m.groups()
    if style and (kind != 'tex' or style not in STYLES):
        raise AssetError(f'bad asset spec {spec!r}: ~{style} only works on textures (tex:…~paint)')
    return kind, ref, res or ('2k' if kind == 'hdri' else '1k'), style


def resolve(spec, base=pathlib.Path('.'), offline=False):
    """spec → JSON-ready payload for kit.js. Raises AssetError."""
    kind, ref, res, style = parse(spec)
    if kind == 'tex' and ref.startswith('lib:'):
        entry = library_entry(ref[4:])
        ikind, iref, ires, istyle = parse(entry['spec'])
        if ikind != 'tex':
            raise AssetError(f'tex:{ref}: library entry is not a texture ({entry["spec"]})')
        inner = f'tex:{iref}@{res if SPEC.match(spec.strip()).group(3) else ires}' + (f'~{style or istyle}' if style or istyle else '')
        out = dict(resolve(inner, pathlib.Path(entry['_base']), offline))
        out['library'] = ref[4:]
        return out
    if kind == 'char':
        return character(ref, base)
    local = pathlib.Path(ref) if pathlib.Path(ref).is_absolute() else base / ref
    is_local = ('/' in ref or '\\' in ref or ref.endswith(('.hdr', '.glb'))) and local.exists()
    source = 'local' if is_local else ('ambientCG' if ref.startswith('ambientcg:') else 'Poly Haven')
    ident = local.name if is_local else ref.split(':', 1)[-1]
    tag = hashlib.sha256(f'{VERSION}|{spec}|{local.resolve() if is_local else ""}|'
                         f'{local.stat().st_mtime_ns if is_local else ""}'.encode()).hexdigest()[:24]
    done = cache_dir() / 'processed' / f'{tag}.json'
    if done.exists():
        return json.loads(done.read_text(encoding='utf-8'))
    out = {'kind': kind, 'id': ident, 'source': source, 'res': res}
    if kind == 'hdri':
        raw = local.read_bytes() if is_local else polyhaven_hdri(ident, res, offline)[0]
        out.update(process_hdri(raw, res))
    elif kind == 'tex':
        if is_local:
            files = local_texture(local)
        elif source == 'ambientCG':
            files = ambientcg_texture(ident, res, offline)
        else:
            files = polyhaven_texture(ident, res, offline)
        out.update(texture_payload(files, res, style))
    else:
        glb = local.read_bytes() if is_local else polyhaven_model(ident, res, offline)
        if glb[:4] != b'glTF':
            raise AssetError(f'{ident}: not a GLB')
        out['glb'] = b64(glb)
    out['credit'] = credit(out)
    done.parent.mkdir(parents=True, exist_ok=True)
    done.write_text(json.dumps(out), encoding='utf-8')
    return out


def credit(p):
    if p['kind'] == 'char':
        return f'"{p["id"]}" from {p["source"]}, {p["licence"]}'
    if p['source'] == 'Poly Haven':
        return f'"{p["id"]}" from Poly Haven (polyhaven.com), CC0'
    if p['source'] == 'ambientCG':
        return f'{p["id"]} from ambientCG.com, CC0 1.0'
    return f'{p["id"]} (local file)'


def summary(p):
    if p['kind'] == 'hdri':
        s = p['sun']
        return (f'hdri {p["id"]}: sun dir {s["dir"]} strength {s["strength"]} ({"sunny" if p.get("sunny") else "overcast"}), '
                f'horizon {p["horizon"]}, backdrop {len(p["backdrop"]) * 3 // 4 // 1024} KB')
    if p['kind'] == 'tex':
        name = (f'lib:{p["library"]} = ' if p.get('library') else '') + p['id'] + (f' ~{p["style"]}' if p.get('style') else '')
        return f'tex {name}: ' + ', '.join(f'{k} {len(v) * 3 // 4 // 1024} KB' for k in MAPS if (v := p.get(k)))
    if p['kind'] == 'char':
        clips = p.get('clips') or []
        return (f'char {p["id"]}: {p.get("bones", 0)} bones, {len(clips)} clips ({", ".join(clips[:8])}{" …" if len(clips) > 8 else ""}), '
                f'{len(p["glb"]) * 3 // 4 // 1024} KB GLB, {p["licence"]}')
    return f'model {p["id"]}: {len(p["glb"]) * 3 // 4 // 1024} KB GLB'


# ---------------------------------------------------------------- imported characters (rigged + animated GLB/glTF)
# Packs like Quaternius' Universal Base Characters / Universal Animation Library or Kenney's Animated Characters have no
# download API: the user downloads the zip once, import-character copies its glTF/GLB files into the cache (never the repo).
CLIP_KEYS = {'idle': r'idle|stand|breath', 'walk': r'walk', 'run': r'run|jog|sprint', 'talk': r'talk|convers|speak|chat|explain',
             'wave': r'wave|greet|hello', 'sit': r'sit'}
CLIP_AVOID = re.compile(r'start|end|stop|turn|left|right|back|strafe|carry|gun|pistol|rifle|sword|crouch|injur|aim|shoot|push|pull')


def guess_clip(key, names):
    """Same guess as kit.actor: the shortest matching name, loops first, odd variants (turn, carry, gun …) last."""
    hits = [n for n in names if re.search(CLIP_KEYS[key], n.lower().split('|')[-1])]
    return min(hits, key=lambda n: (bool(CLIP_AVOID.search(n.lower())) * 100 - 5 * ('loop' in n.lower()) + len(n) * .1), default=None)


def glb_json(glb):
    if glb[:4] != b'glTF':
        raise AssetError('not a GLB file')
    n = int.from_bytes(glb[12:16], 'little')
    return json.loads(glb[20:20 + n])


def char_info(glb):
    j = glb_json(glb)
    joints = {i for s in j.get('skins', []) for i in s.get('joints', [])}
    return {'skins': len(j.get('skins', [])), 'bones': len(joints),
            'clips': [a.get('name') or f'clip{i}' for i, a in enumerate(j.get('animations', []))]}


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-') or 'character'


def chars_dir():
    d = cache_dir() / 'characters'
    d.mkdir(parents=True, exist_ok=True)
    return d


def chars_index():
    f = chars_dir() / 'index.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}


def _gltf_files(src):
    """(stem, glb bytes) for every .glb / .gltf in a zip, a folder or one file. .gltf is packed into one GLB."""
    src = pathlib.Path(src)
    out, other = [], []
    if src.is_file() and src.suffix.lower() == '.zip':
        with zipfile.ZipFile(src) as z:
            names = [n for n in z.namelist() if not n.startswith('__MACOSX/') and not n.endswith('/')]
            for n in sorted(names):
                low = n.lower()
                if low.endswith('.glb'):
                    out.append((pathlib.PurePosixPath(n).stem, z.read(n)))
                elif low.endswith('.gltf'):
                    folder = pathlib.PurePosixPath(n).parent
                    def read(uri, folder=folder):
                        key = str((folder / uri).as_posix()).lstrip('./')
                        try:
                            return z.read(key)
                        except KeyError:
                            raise AssetError(f'{n}: missing {uri} in the zip')
                    out.append((pathlib.PurePosixPath(n).stem, pack_glb(json.loads(z.read(n)), read)))
                elif low.endswith(('.fbx', '.obj', '.blend', '.dae')):
                    other.append(n)
    else:
        files = sorted(src.rglob('*')) if src.is_dir() else [src]
        for f in files:
            low = f.name.lower()
            if low.endswith('.glb'):
                out.append((f.stem, f.read_bytes()))
            elif low.endswith('.gltf'):
                out.append((f.stem, pack_glb(json.loads(f.read_text(encoding='utf-8')), lambda uri, d=f.parent: (d / uri).read_bytes())))
            elif low.endswith(('.fbx', '.obj', '.blend', '.dae')):
                other.append(f.name)
    if not out:
        raise AssetError(f'{src}: no .glb or .gltf files' + (f' (found {len(other)} FBX/OBJ/Blend files: download the pack\'s glTF '
                                                             'version, or export glTF from Blender)' if other else ''))
    return out


def import_character(src, name=None, source=None, licence='CC0'):
    """Copy the rigged or animated GLB/glTF files of a downloaded pack into the cache. Returns [(name, info)]."""
    found = _gltf_files(src)
    keep = [(stem, glb, char_info(glb)) for stem, glb in found]
    keep = [k for k in keep if k[2]['skins'] or k[2]['clips']]
    if not keep:
        raise AssetError(f'{src}: none of its {len(found)} glTF file(s) has a skeleton or animations (static props: use model:<path>)')
    source = source or pathlib.Path(src).stem
    index, done = chars_index(), []
    for stem, glb, info in keep:
        nm = slug(name if name and len(keep) == 1 else f'{name}-{stem}' if name else stem)
        (chars_dir() / f'{nm}.glb').write_bytes(glb)
        index[nm] = {'file': f'{nm}.glb', 'source': source, 'licence': licence, 'from': pathlib.Path(src).name, **info}
        done.append((nm, index[nm]))
    (chars_dir() / 'index.json').write_text(json.dumps(index, indent=1), encoding='utf-8')
    return done


def character(ref, base=pathlib.Path('.')):
    """char:<imported name> or char:<path> → {'kind': 'char', 'glb', 'clips', 'bones', …} (not cached: the GLB is already local)."""
    index = chars_index()
    if ref in index:
        e = index[ref]
        f = chars_dir() / e['file']
        if not f.exists():
            raise AssetError(f'char:{ref}: {f} is gone; import the pack again')
        glb, ident, source, lic = f.read_bytes(), ref, e.get('source', 'imported'), e.get('licence', 'CC0')
    else:
        local = pathlib.Path(ref) if pathlib.Path(ref).is_absolute() else base / ref
        if not local.exists():
            have = ', '.join(sorted(index)) or 'none yet: python3 cc0.py import-character <pack.zip>'
            raise AssetError(f'char:{ref}: not an imported character or a file (imported: {have})')
        glb = _gltf_files(local)[0][1]
        ident, source, lic = local.stem, 'a local file', 'licence: see its source'
    info = char_info(glb)
    if not info['skins']:
        print(f'char:{ref}: no skin (animations only): use it as anims: for kit.actor, not as the actor itself', file=sys.stderr)
    out = {'kind': 'char', 'id': ident, 'source': source, 'licence': lic, 'res': '', 'glb': b64(glb), **info}
    out['credit'] = credit(out)
    return out


def print_characters():
    index = chars_index()
    if not index:
        print('no imported characters yet: python3 cc0.py import-character <pack.zip|folder|file.glb> --source "<pack name>"')
    for nm, e in sorted(index.items()):
        keys = ', '.join(f'{k}={c}' for k in CLIP_KEYS if (c := guess_clip(k, e.get('clips', []))))
        print(f'char:{nm}  {e.get("bones", 0)} bones, {len(e.get("clips", []))} clips  [{e.get("source")}, {e.get("licence")}]' +
              (f'\n    guessed: {keys}' if keys else ''))


# ---------------------------------------------------------------- search
def search(kind, words, use_acg=False, limit=20):
    words = [w.lower() for w in words]
    if use_acg:
        meta = http_json(f'{ACG}/api/v3/assets?type=material&q={urllib.parse.quote(" ".join(words))}&sort=popular&limit={limit}')
        ids = []
        for d in walk(meta):
            i = d.get('assetId') or d.get('id')
            if isinstance(i, str) and re.match(r'^[A-Za-z]+\d+[A-Z]?$', i) and i not in ids:
                ids.append(i)
        return [(f'tex:ambientcg:{i}', '') for i in ids[:limit]]
    t = {'hdri': 'hdris', 'tex': 'textures', 'model': 'models'}[kind]
    assets = http_json(f'{PH}/assets?type={t}')
    hits = []
    for aid, a in assets.items():
        hay = ' '.join([aid, a.get('name', ''), *a.get('tags', []), *a.get('categories', []), str(a.get('category', ''))]).lower()
        if all(w in hay for w in words):
            hits.append((a.get('download_count', 0), f'{kind}:{aid}', a.get('name', '')))
    return [(s, n) for _, s, n in sorted(hits, reverse=True)[:limit]]


# ---------------------------------------------------------------- library commands
def print_library(categories=None):
    cats = library()
    last = None
    for c, n, e in library_items(categories):
        if c != last:
            print(f'\n{c} ({cats[c]["th"]})')
            last = c
        print(f'  tex:lib:{c}/{n:<17} {e.get("th", "")}: {e.get("use", "")}  [{e["spec"]}]')
    print('\nAdd @2k for 2K maps and ~paint for a hand-painted look, e.g. tex:lib:brick/red~paint. All CC0.')


def prefetch(categories=None, paint=False, offline=False, res='1k'):
    """Download and process library textures into the cache. Returns the specs that failed."""
    failed = []
    for c, n, _ in library_items(categories):
        spec = f'tex:lib:{c}/{n}@{res}' + ('~paint' if paint else '')
        try:
            print(summary(resolve(spec, offline=offline)))
        except AssetError as e:
            print(f'FAILED {spec}: {e}', file=sys.stderr)
            failed.append(spec)
    return failed


def contact_sheet(path, categories=None, paint=False, offline=False, tile=192, cols=6):
    """PNG grid of every library texture's colour map (2×2 repeats, so seams show), labelled category/name.
    Missing textures (offline, failed download) are drawn as a grey tile marked 'missing'."""
    from PIL import Image, ImageDraw
    items = library_items(categories)
    rows = math.ceil(len(items) / cols)
    label = 18
    sheet = Image.new('RGB', (cols * tile, rows * (tile + label)), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    missing = []
    for i, (c, n, _) in enumerate(items):
        x, y = (i % cols) * tile, (i // cols) * (tile + label)
        spec = f'tex:lib:{c}/{n}' + ('~paint' if paint else '')
        try:
            p = resolve(spec, offline=offline)
            im = Image.open(io.BytesIO(base64.b64decode(p['color'].split(',', 1)[1]))).convert('RGB')
            half = im.resize((tile // 2, tile // 2), Image.LANCZOS)
            for dx in (0, tile // 2):
                for dy in (0, tile // 2):
                    sheet.paste(half, (x + dx, y + dy))
        except AssetError:
            draw.rectangle([x + 2, y + 2, x + tile - 3, y + tile - 3], fill=(70, 70, 70))
            draw.text((x + 8, y + tile // 2 - 6), 'missing', fill=(230, 230, 230))
            missing.append(spec)
        draw.text((x + 4, y + tile + 3), f'{c}/{n}', fill=(235, 235, 235))
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)
    return missing


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('search')
    s.add_argument('kind', choices=['hdri', 'tex', 'model'])
    s.add_argument('words', nargs='*')
    s.add_argument('--ambientcg', action='store_true', help='search ambientCG materials instead (tex only)')
    f = sub.add_parser('fetch')
    f.add_argument('specs', nargs='+')
    f.add_argument('--offline', action='store_true')
    lb = sub.add_parser('library', help='list the curated texture library')
    lb.add_argument('categories', nargs='*')
    pf = sub.add_parser('prefetch', help='download library textures into the cache now')
    pf.add_argument('categories', nargs='*')
    pf.add_argument('--paint', action='store_true', help='also make the ~paint versions')
    pf.add_argument('--res', default='1k', choices=['1k', '2k'])
    sh = sub.add_parser('sheet', help='contact sheet PNG of the library')
    sh.add_argument('out')
    sh.add_argument('categories', nargs='*')
    sh.add_argument('--paint', action='store_true')
    sh.add_argument('--offline', action='store_true')
    ic = sub.add_parser('import-character', help='copy a downloaded rigged/animated GLB or glTF pack into the cache (char:<name>)')
    ic.add_argument('src', help='the pack .zip, a folder, or one .glb/.gltf')
    ic.add_argument('--name', help='name to use (one file) or name prefix (several)')
    ic.add_argument('--source', help='where it came from, for credits (e.g. "Quaternius Universal Animation Library")')
    ic.add_argument('--licence', default='CC0', help="the pack's licence as its page states it (default CC0)")
    sub.add_parser('characters', help='list imported characters')
    a = ap.parse_args()
    try:
        if a.cmd == 'search':
            for spec, name in search(a.kind, a.words, a.ambientcg):
                print(spec, ('  ' + name) if name else '')
            if not a.ambientcg:
                print('(Powered by Poly Haven, CC0)')
        elif a.cmd == 'library':
            print_library(a.categories)
        elif a.cmd == 'prefetch':
            failed = prefetch(a.categories, a.paint, res=a.res)
            if a.paint:
                failed += prefetch(a.categories, False, res=a.res)
            if failed:
                sys.exit(f'{len(failed)} texture(s) could not be fetched (see above); pages fall back to the kit look for them')
        elif a.cmd == 'import-character':
            for nm, e in import_character(a.src, a.name, a.source, a.licence):
                keys = ', '.join(f'{k}={c}' for k in CLIP_KEYS if (c := guess_clip(k, e['clips'])))
                kind = 'character' if e['skins'] else 'animations only (use as anims:)'
                print(f'char:{nm}  {kind}, {e["bones"]} bones, {len(e["clips"])} clips' + (f'\n    guessed: {keys}' if keys else ''))
            if a.licence.upper().replace(' ', '') not in ('CC0', 'CC0-1.0', 'CC01.0'):
                print(f'licence {a.licence}: not CC0, so credits.txt must stay with the clip (and check the terms allow your use)')
        elif a.cmd == 'characters':
            print_characters()
        elif a.cmd == 'sheet':
            missing = contact_sheet(a.out, a.categories, a.paint, a.offline)
            print(f'wrote {a.out}' + (f' ({len(missing)} missing: {" ".join(missing)})' if missing else ''))
        else:
            for spec in a.specs:
                print(summary(resolve(spec, offline=a.offline)))
    except AssetError as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
