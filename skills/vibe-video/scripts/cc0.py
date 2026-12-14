"""Real-world CC0 assets for vibe-video: HDRI skies/light, PBR textures and GLB models from Poly Haven and ambientCG.

Usage:
  python3 cc0.py search hdri sunset            # Poly Haven HDRIs whose name, tags or categories match
  python3 cc0.py search tex asphalt [--ambientcg]
  python3 cc0.py search model bench
  python3 cc0.py fetch hdri:kloofendal_48d_partly_cloudy [tex:aerial_asphalt_01 …]   # download, process, cache, print a summary

Asset specs (used in a page's /*@ASSETS*/{…} block, see references/api.md "Real-world CC0 assets"):
  hdri:<polyhaven id>[@1k|2k|4k]         sky backdrop + sun + ambient light (default 2k)
  hdri:<path to .hdr>                    a local Radiance .hdr file
  tex:<polyhaven id>[@1k|2k]             colour + normal + roughness maps (default 1k)
  tex:ambientcg:<Id>[@1k|2k]             the same from ambientCG (e.g. tex:ambientcg:Asphalt026C)
  tex:<folder>                           local folder with *color*/*diff*, *normal*/*nor_gl*, *rough* images
  model:<polyhaven id>[@1k|2k]           glTF model packed into one GLB (default 1k)
  model:<path to .glb>                   a local GLB

build.py calls resolve() for every entry: downloads are cached (VIBE_ASSET_CACHE, else the user cache folder), so a page
builds offline once its assets were fetched. A failed download returns None and the page falls back to the kit's own look.

Licences: Poly Haven and ambientCG assets are CC0 (no credit required). Poly Haven's API terms ask every client to send a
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


def texture_payload(files, res):
    side = {'1k': 1024, '2k': 2048, '4k': 4096}.get(res, 1024)
    out = {}
    for kind in MAPS:
        name = pick_map(list(files), kind)
        out[kind] = data_uri(to_jpeg(files[name], side, gray=kind == 'rough'), 'image/jpeg') if name else None
    if not out['color']:
        raise AssetError('no colour map found among ' + ', '.join(sorted(files)))
    return out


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
SPEC = re.compile(r'^(hdri|tex|model):(.+?)(?:@(\dk))?$')


def parse(spec):
    m = SPEC.match(spec.strip())
    if not m:
        raise AssetError(f'bad asset spec {spec!r} (want hdri:<id>, tex:<id>, tex:ambientcg:<Id> or model:<id>)')
    kind, ref, res = m.groups()
    return kind, ref, res or ('2k' if kind == 'hdri' else '1k')


def resolve(spec, base=pathlib.Path('.'), offline=False):
    """spec → JSON-ready payload for kit.js. Raises AssetError."""
    kind, ref, res = parse(spec)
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
        out.update(texture_payload(files, res))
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
        return f'tex {p["id"]}: ' + ', '.join(f'{k} {len(v) * 3 // 4 // 1024} KB' for k in MAPS if (v := p.get(k)))
    return f'model {p["id"]}: {len(p["glb"]) * 3 // 4 // 1024} KB GLB'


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
    a = ap.parse_args()
    try:
        if a.cmd == 'search':
            for spec, name in search(a.kind, a.words, a.ambientcg):
                print(spec, ('  ' + name) if name else '')
            if not a.ambientcg:
                print('(Powered by Poly Haven, CC0)')
        else:
            for spec in a.specs:
                print(summary(resolve(spec, offline=a.offline)))
    except AssetError as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
