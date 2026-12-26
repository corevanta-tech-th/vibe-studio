  // ============================================================================
  // people.js: the smooth body, face and clothes of the kit's people (rigs 'human' and 'chibi').
  // Joined into kit.js at its PEOPLE marker by scripts/runtime.py kit_source().
  //
  // One rig has two looks on the same joints, so poses, IK, walking, lip-sync and props work the same in both:
  //   pixel  = the faceted body and 16x16 face the retro and low-poly styles are made of (ps1, n64, gameboy, vhs, toon, clean, soft)
  //   smooth = one skinned surface, drawn face and cloth with folds, for every style with smooth normals (real, anime, pastel, clay, noir)
  // The style picks the look; makeCharacter({ look: 'smooth' | 'pixel' }) fixes it.
  // ============================================================================
  const smoothLook = R => R.opts.look ? R.opts.look === 'smooth' : !!STYLES[state.style].smoothN;
  const people = (() => {
    const TAU = Math.PI * 2, HALF = Math.PI / 2, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
    const bump = (x, s) => Math.exp(-(x / s) * (x / s)), cache = {}, once = (k, f) => cache[k] || (cache[k] = f());
    const BONES = ['hips', 'torso', 'head', 'L.sh', 'L.el', 'L.hp', 'L.kn', 'R.sh', 'R.el', 'R.hp', 'R.kn'], B = Object.fromEntries(BONES.map((k, i) => [k, i]));

    // ---- textures ----
    const texOf = (c, srgb = true, repeat = false) => { const t = new THREE.CanvasTexture(c); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = maxAniso;
      if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.userData.crisp = true; return t; };   // crisp: applyStyle leaves its filters alone (linear + mips here)
    const canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d', { willReadFrequently: true }), w, h); return c; };
    const rough = v => once('r' + v, () => { const g = Math.round(v * 255); return texOf(canvas(4, 4, c => { c.fillStyle = `rgb(${g},${g},${g})`; c.fillRect(0, 0, 4, 4); }), false); });
    function normalFrom(c, k, soft = 0, w = c.width, h = c.height) {   // a grey height drawing (or its numbers) → tangent-space normal map
      let s = c; if (c.getContext) { const px = c.getContext('2d').getImageData(0, 0, w, h).data; s = Float32Array.from({ length: w * h }, (_, i) => px[i * 4]); }
      for (let pass = 0; pass < (soft ? 2 : 0); pass++) for (const across of [1, 0]) { const o = new Float32Array(w * h), A = across ? h : w, L = across ? w : h, at = (a, i) => across ? a * w + (i + L) % L : clamp(i, 0, L - 1) * w + a;   // box blur, twice each way: folds, not scratches
        for (let a = 0; a < A; a++) { let sum = 0; for (let i = -soft; i <= soft; i++) sum += s[at(a, i)]; for (let i = 0; i < L; i++) { o[at(a, i)] = sum / (2 * soft + 1); sum += s[at(a, i + soft + 1)] - s[at(a, i - soft)]; } } s = o; }
      const H = (x, y) => s[clamp(y, 0, h - 1) * w + (x + w) % w];
      return texOf(canvas(w, h, g => { const im = g.createImageData(w, h), d = im.data;
        for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const nx = (H(x - 1, y) - H(x + 1, y)) * k, ny = (H(x, y + 1) - H(x, y - 1)) * k, l = 1 / Math.hypot(nx, ny, 1), i = (y * w + x) * 4;
          d[i] = (nx * l * .5 + .5) * 255; d[i + 1] = (ny * l * .5 + .5) * 255; d[i + 2] = (l * .5 + .5) * 255; d[i + 3] = 255; }
        g.putImageData(im, 0, 0); }), false);
    }
    const shade = (hex, k) => { const c = new THREE.Color(hex); return '#' + (k < 0 ? c.lerp(new THREE.Color('#120c0a'), -k) : c.lerp(new THREE.Color('#ffffff'), k)).getHexString(); };
    const blend = (a, b, k) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString();
    // folds in cloth: ridges of stretched noise, only where where(u, v) says the cloth bunches. tile: u wraps around the limb
    const vnoise = (x, y, px, sd) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, a = f * f * (3 - 2 * f), b = g * g * (3 - 2 * g), h = (p, q) => hash3(((i + p) % px + px) % px, j + q, sd); return (h(0, 0) * (1 - a) + h(1, 0) * a) * (1 - b) + (h(0, 1) * (1 - a) + h(1, 1) * a) * b; };
    const foldHeight = (W, H, sd, fu, fv, where) => { const o = new Float32Array(W * H);
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const u = x / W, v = y / H, k = where(u, v); if (k < .004) continue;
        const warp = vnoise(u * fu * 2, v * fv * .35, fu * 2, sd + 5) - .5, n = vnoise(u * fu, v * fv + warp * 3.2, fu, sd), m = vnoise(u * fu * 2, v * fv * 1.7 + warp * 4 + 9, fu * 2, sd + 1), r = 1 - Math.abs(2 * n - 1), q = 1 - Math.abs(2 * m - 1);
        o[y * W + x] = k * (r * r * 62 + q * q * 24); }
      return o; };
    // cloth of a sleeve or a trouser leg: grey detail (times the garment's colour) + folds at the bend and the hem. u runs around, v along the limb
    const limbCloth = kind => once('limb' + kind, () => { const R = seeded(kind === 'leg' ? 5 : 9), W = 256, H = 512, leg = kind === 'leg';
      const h = foldHeight(W, H, leg ? 3 : 8, 3, leg ? 26 : 20, (u, v) => .16 + .84 * bump(v - (leg ? .53 : .55), .075) + .7 * bump(v - .97, .06) + .5 * bump(v - .06, .09));
      const c = canvas(W, H, g => { g.fillStyle = '#f1f0ee'; g.fillRect(0, 0, W, H); weave(g, W, H, R);
        for (const x of [W * .25, W * .75]) { g.fillStyle = 'rgba(0,0,0,.2)'; g.fillRect(x - 1, 0, 2, H); g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(x + 1.5, 0, 1.5, H); }   // side seams
        g.fillStyle = 'rgba(0,0,0,.16)'; g.fillRect(0, H * .972, W, 1.6); });
      return { map: texOf(c, true, true), nm: normalFrom(h, .055, 1, W, H) }; });
    function weave(g, W, H, R) { for (let i = 0; i < W * H / 60; i++) { g.fillStyle = R() < .5 ? `rgba(0,0,0,${.02 + R() * .035})` : `rgba(255,255,255,${.03 + R() * .05})`; g.fillRect(R() * W, R() * H, 1 + R() * 2, 1); } }

    // the top, unrolled: x = metres around from the middle of the chest, y = metres up from the waist joint (hem -.15, collar .55)
    const TOP = { w: 1.0, y0: -.15, y1: .55 };
    function topSmooth(kind, color) { const W = 1024, H = 1024, sx = W / TOP.w, sy = H / (TOP.y1 - TOP.y0), R = seeded(21);
      const sheet = draw => canvas(W, H, g => { g.setTransform(sx, 0, 0, -sy, W / 2, H + TOP.y0 * sy); draw(g); });
      const line = (g, c, w, pts) => { g.strokeStyle = c; g.lineWidth = w; g.lineJoin = g.lineCap = 'round'; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); };
      const area = (g, c, pts) => { g.fillStyle = c; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fill(); };
      const dot = (g, c, x, y, r) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, r, r, 0, 0, TAU); g.fill(); };
      const c = canvas(W, H, g => { g.fillStyle = color; g.fillRect(0, 0, W, H); weave(g, W, H, R); g.setTransform(sx, 0, 0, -sy, W / 2, H + TOP.y0 * sy);
        const dk = 'rgba(0,0,0,.26)', st = 'rgba(0,0,0,.16)', lt = 'rgba(255,255,255,.2)';
        for (const s of [-1, 1]) { line(g, st, .0022, [[s * .25, -.15], [s * .25, .4]]); line(g, lt, .0014, [[s * .2475, -.15], [s * .2475, .4]]); }   // side seams
        line(g, st, .002, [[-.5, -.136], [.5, -.136]]);
        if (kind === 'shirt') { area(g, 'rgba(255,255,255,.07)', [[-.016, -.15], [.016, -.15], [.016, .55], [-.016, .55]]); line(g, dk, .0016, [[.016, -.15], [.016, .55]]); line(g, st, .0012, [[-.013, -.15], [-.013, .55]]); line(g, st, .0012, [[.012, -.15], [.012, .55]]);
          for (let y = -.1; y < .5; y += .082) { dot(g, 'rgba(0,0,0,.3)', .001, y - .001, .0066); dot(g, '#eee9df', 0, y, .0056); dot(g, '#a9a398', -.0015, y, .0009); dot(g, '#a9a398', .0015, y, .0009); }
          line(g, dk, .0015, [[.055, .365], [.055, .292], [.085, .278], [.115, .292], [.115, .365], [.055, .365]]); line(g, st, .001, [[.057, .352], [.113, .352]]); }
        if (kind === 'vest') { line(g, 'rgba(0,0,0,.45)', .004, [[0, -.15], [0, .55]]); line(g, 'rgba(255,255,255,.3)', .0012, [[.003, -.15], [.003, .55]]);
          const strip = (pts, w) => { line(g, blend(color, '#e8ff3a', .7), w + .022, pts); line(g, '#d9dcd8', w, pts); for (let i = -w / 2 + .003; i < w / 2; i += .005) line(g, 'rgba(120,125,125,.28)', .0008, pts.map(([x, y]) => pts[0][1] === pts[1][1] ? [x, y + i] : [x + i, y])); };
          g.lineCap = 'butt'; strip([[-.5, .06], [.5, .06]], .028); strip([[-.5, .2], [.5, .2]], .028); for (const s of [-1, 1]) { strip([[s * .105, .21], [s * .105, .56]], .024); strip([[s * .4, .21], [s * .4, .56]], .024); } }
        if (kind === 'suit') { area(g, '#f3f1ec', [[-.062, .56], [0, .2], [.062, .56]]); area(g, '#9c2430', [[-.011, .535], [.011, .535], [.0165, .26], [0, .235], [-.0165, .26]]); area(g, '#7f1a26', [[-.014, .55], [.014, .55], [.009, .515], [-.009, .515]]);
          for (const s of [-1, 1]) { area(g, shade(color, .06), [[s * .062, .56], [0, .195], [s * .02, .215], [s * .11, .4], [s * .085, .42], [s * .118, .445], [s * .095, .56]]); line(g, 'rgba(0,0,0,.42)', .0018, [[0, .195], [s * .02, .215], [s * .11, .4], [s * .085, .42], [s * .118, .445], [s * .095, .56]]);
            line(g, dk, .002, [[s * .075, .03], [s * .15, .036]]); }
          line(g, 'rgba(0,0,0,.4)', .0018, [[0, .195], [.012, -.15]]); dot(g, shade(color, -.6), .008, .165, .0075); dot(g, shade(color, -.6), .009, .085, .0075); area(g, '#f3f1ec', [[.09, .345], [.13, .35], [.13, .362], [.09, .358]]); }
        if (kind === 'hoodie') { line(g, dk, .003, [[-.115, -.07], [-.115, .01], [-.075, .085], [.075, .085], [.115, .01], [.115, -.07]]); line(g, st, .0014, [[-.11, -.07], [-.11, .008], [-.073, .08], [.073, .08], [.11, .008], [.11, -.07]]);
          area(g, 'rgba(0,0,0,.14)', [[-.5, -.15], [.5, -.15], [.5, -.1], [-.5, -.1]]); for (let x = -.5; x < .5; x += .006) line(g, 'rgba(0,0,0,.12)', .0012, [[x, -.15], [x, -.102]]);
          for (const s of [-1, 1]) { line(g, 'rgba(0,0,0,.25)', .007, [[s * .034, .53], [s * .036, .37]]); line(g, '#ece7dc', .005, [[s * .033, .53], [s * .035, .375]]); line(g, '#8f8a80', .0058, [[s * .035, .378], [s * .0352, .366]]); } }
      });
      const nm = once('topN' + kind, () => { const h = canvas(W / 2, H / 2, g => { g.fillStyle = '#808080'; g.fillRect(0, 0, W / 2, H / 2);
          g.setTransform(sx / 2, 0, 0, -sy / 2, W / 4, (H + TOP.y0 * sy) / 2); const e = 'rgba(0,0,0,.4)', hi = 'rgba(255,255,255,.35)';
          if (kind === 'shirt') { line(g, hi, .028, [[0, -.15], [0, .55]]); line(g, e, .003, [[.016, -.15], [.016, .55]]); area(g, 'rgba(255,255,255,.2)', [[.055, .365], [.055, .292], [.085, .278], [.115, .292], [.115, .365]]); }
          if (kind === 'suit') for (const s of [-1, 1]) area(g, hi, [[s * .062, .56], [0, .195], [s * .02, .215], [s * .11, .4], [s * .085, .42], [s * .118, .445], [s * .095, .56]]);
          if (kind === 'hoodie') area(g, 'rgba(255,255,255,.3)', [[-.115, -.07], [-.115, .01], [-.075, .085], [.075, .085], [.115, .01], [.115, -.07]]);
        });
        // drag lines under the arms, soft bunching at the waist and above the hem
        const w = W / 2, hh = H / 2, px = h.getContext('2d').getImageData(0, 0, w, hh).data, f = foldHeight(w, hh, 13, 5, 15, (u, v) => { const a = Math.abs(Math.abs(u - .5) - .25); return .1 + .75 * bump(v - .62, .13) + .45 * bump(v - .96, .07) + .6 * bump(a, .06) * bump(v - .3, .16); });
        for (let i = 0; i < w * hh; i++) f[i] += px[i * 4]; return normalFrom(f, .06, 1, w, hh); });
      return { map: texOf(c, true, true), nm };
    }

    // ---- shapes ----
    // closed tube through rings [y, rx, front, back, x, z]: smooth along y, a rounded oval around; u = .5 in front, v = 0 at the first ring
    function loft(rings, { seg = 40, sub = 6, n = 2.2, weight, close = [0, 0] }) {
      const P = [], N = rings.length, cr = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t), rows = [];
      for (let i = 0; i < N - 1; i++) for (let s = 0; s < sub + (i === N - 2 ? 1 : 0); s++) { const t = s / sub, r = k => rings[clamp(k, 0, N - 1)]; rows.push(rings[0].map((_, c) => cr(r(i - 1)[c] ?? 0, r(i)[c] ?? 0, r(i + 1)[c] ?? 0, r(i + 2)[c] ?? 0, t))); }
      const uv = [], idx = [], si = [], sw = [], y0 = rows[0][0], y1 = rows[rows.length - 1][0], put = (x, y, z, u, v) => { P.push(x, y, z); uv.push(u, v); if (weight) { const w = weight(x, y, z).filter(q => q[1] > 1e-3).slice(0, 4), t = w.reduce((a, q) => a + q[1], 0); for (let k = 0; k < 4; k++) { si.push(w[k] ? B[w[k][0]] : 0); sw.push(w[k] ? w[k][1] / t : 0); } } };
      rows.forEach(r => { for (let j = 0; j <= seg; j++) { const a = (j / seg - .5) * TAU, S = Math.sin(a), C = Math.cos(a), e = 2 / n;
        put((r[4] || 0) + r[1] * Math.sign(S) * Math.abs(S) ** e, r[0], (r[5] || 0) + (C > 0 ? r[2] : r[3]) * Math.sign(C) * Math.abs(C) ** e, j / seg, (r[0] - y0) / (y1 - y0)); } });
      const up = y1 > y0, w = seg + 1; for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < seg; j++) { const a = i * w + j, b = a + 1, c = a + w, d = c + 1; up ? idx.push(a, b, d, a, d, c) : idx.push(a, d, b, a, c, d); }
      [0, rows.length - 1].forEach((ri, e) => { if (!close[e]) return; const r = rows[ri], k = P.length / 3; put(r[4] || 0, r[0], r[5] || 0, .5, e); for (let j = 0; j < seg; j++) { const a = ri * w + j; (e === 0) === up ? idx.push(k, a + 1, a) : idx.push(k, a, a + 1); } });
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
      const nr = g.attributes.normal; for (let i = 0; i < rows.length; i++) { const a = i * w, b = a + seg, v = [0, 1, 2].map(k => nr.array[a * 3 + k] + nr.array[b * 3 + k]), l = Math.hypot(...v) || 1; nr.setXYZ(a, v[0] / l, v[1] / l, v[2] / l); nr.setXYZ(b, v[0] / l, v[1] / l, v[2] / l); }   // no crease down the back
      if (weight) { g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); }
      return g;
    }
    function join(list) { const g = new THREE.BufferGeometry(), idx = []; let off = 0; list.forEach(q => { q.index.array.forEach(i => idx.push(i + off)); off += q.attributes.position.count; });
      Object.keys(list[0].attributes).forEach(k => { const s = list[0].attributes[k].itemSize, T = k === 'skinIndex' ? Uint16Array : Float32Array, a = new T(off * s); let o = 0; list.forEach(q => { a.set(q.attributes[k].array, o); o += q.attributes[k].array.length; }); g.setAttribute(k, new THREE.BufferAttribute(a, s)); }); g.setIndex(idx); return g; }
    const ball = (rx, ry, rz, x, y, z, a = 24, b = 16) => new THREE.SphereGeometry(1, a, b).scale(rx, ry, rz).translate(x, y, z);

    // body in the rest pose, in root space: hips at .96, torso joint at 1.06, shoulders at (±.25, 1.56), arms and legs straight down
    const Y = { hips: .96, torso: 1.06, sh: 1.56, el: 1.27, wrist: 1.01, hp: .92, kn: .48, ank: .05 }, X = { sh: .25, hp: .095 };
    const wTorso = (x, y) => { const s = x < 0 ? 'L.sh' : 'R.sh', h = 1 - sm(Y.hips - .02, Y.torso + .1, y), a = .62 * sm(.12, .25, Math.abs(x)) * sm(Y.sh - .16, Y.sh - .02, y); return [['torso', (1 - h) * (1 - a)], ['hips', h], [s, (1 - h) * a]]; };
    const wArm = s => (x, y) => { const e = 1 - sm(Y.el - .045, Y.el + .045, y), t = .2 * sm(Y.sh - .03, Y.sh + .05, y); return [[s + '.el', e], [s + '.sh', (1 - e) * (1 - t)], ['torso', (1 - e) * t]]; };
    const wLeg = s => (x, y) => { const k = 1 - sm(Y.kn - .06, Y.kn + .06, y), h = sm(Y.hp - .09, Y.hp + .07, y); return [[s + '.kn', k], [s + '.hp', (1 - k) * (1 - h)], ['hips', (1 - k) * h]]; };
    const both = f => join(['L', 'R'].map(s => f(s, s === 'L' ? -1 : 1)));
    const DIP = .42;   // a neckline sits lower at the throat than at the nape
    const torsoGeo = belly => once('torso' + !!belly, () => { const b = belly ? 1 : 0, r = (y, x, f, k) => [Y.torso + y, x, f, k];
      const g = loft([r(-.15, .195 + b * .008, .126 + b * .03, .13), r(-.1, .191 + b * .012, .123 + b * .055, .128), r(-.05, .18 + b * .02, .116 + b * .078, .117), r(.03, .163 + b * .03, .106 + b * .085, .098), r(.13, .163 + b * .02, .11 + b * .07, .098), r(.25, .181, .123 + b * .025, .107), r(.35, .201, .124, .114), r(.42, .219, .112, .112), r(.465, .233, .09, .098), r(.495, .222, .072, .084), r(.516, .18, .06, .076), r(.535, .118, .06, .074), r(.548, .085, .06, .07), r(.55, .066, .054, .06)],
        { seg: 56, n: 2.45, weight: wTorso }), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) - DIP * p.getZ(i) * sm(.5, .545, p.getY(i) - Y.torso)); return g; });
    const pelvisGeo = () => once('pelvis', () => loft([[Y.hips + .1, .15, .096, .09], [Y.hips + .05, .163, .102, .1], [Y.hips, .171, .104, .108], [Y.hips - .05, .17, .096, .108], [Y.hips - .1, .13, .078, .09], [Y.hips - .13, .07, .05, .056], [Y.hips - .137, .01, .01, .01]], { seg: 48, close: [1, 1], weight: () => [['hips', 1]] }));
    const legGeo = () => once('legs', () => both((s, d) => { const r = (y, x, f, b, dx = 0) => [y, x, f, b, d * (X.hp + dx), 0];
      return loft([r(Y.hp + .09, .06, .08, .086, -.014), r(Y.hp + .03, .08, .096, .1, -.01), r(Y.hp - .05, .09, .102, .105, -.003), r(Y.hp - .12, .085, .094, .096), r(Y.hp - .24, .073, .08, .08), r(Y.kn + .05, .062, .067, .066), r(Y.kn, .059, .066, .061), r(Y.kn - .1, .058, .059, .066), r(Y.kn - .24, .053, .054, .06), r(Y.kn - .37, .051, .054, .056), r(Y.ank + .008, .053, .058, .056), r(Y.ank + .002, .047, .052, .05)], { seg: 32, weight: wLeg(s) }); }));
    const sleeveGeo = long => once('sleeve' + long, () => both((s, d) => { const r = (y, x, z, dx = 0) => [y, x, z, z, d * (X.sh + dx), 0], top = [r(Y.sh + .031, .006, .006, -.012), r(Y.sh + .027, .025, .027, -.012), r(Y.sh + .012, .043, .046, -.011), r(Y.sh - .012, .053, .057, -.009), r(Y.sh - .05, .056, .062, -.007), r(Y.sh - .13, .053, .06, -.002)];
      return loft(long ? [...top, r(Y.el + .04, .046, .05), r(Y.el, .044, .049), r(Y.el - .09, .043, .046), r(Y.wrist + .05, .036, .038), r(Y.wrist + .012, .035, .037), r(Y.wrist + .006, .029, .031)] : [...top, r(Y.sh - .19, .053, .057), r(Y.sh - .205, .052, .056), r(Y.sh - .207, .044, .047)], { seg: 28, close: [1, 0], weight: wArm(s) }); }));
    // the shoulder line: a yoke from joint to joint that fills the gap between chest and sleeve whichever way the arm points
    const yokeGeo = () => once('yoke', () => { const g = loft([[-.262, .012, .012], [-.258, .032, .036], [-.235, .046, .053], [-.195, .047, .058], [-.14, .03, .036], [0, .02, .024], [.14, .03, .036], [.195, .047, .058], [.235, .046, .053], [.258, .032, .036], [.262, .012, .012]].map(([y, a, b]) => [y, a, b, b]), { seg: 32, sub: 4, close: [1, 1], weight: (x, y) => { const k = .6 * sm(.17, .25, Math.abs(y)); return [['torso', 1 - k], [y < 0 ? 'L.sh' : 'R.sh', k]]; } });
      return g.applyMatrix4(new THREE.Matrix4().set(0, 1, 0, 0, -1, 0, 0, Y.sh - .022, 0, 0, 1, -.002, 0, 0, 0, 1)); });
    const armGeo = () => once('arms', () => both((s, d) => { const r = (y, x, z) => [y, x, z, z, d * X.sh, 0]; return loft([r(Y.sh - .15, .043, .046), r(Y.el + .05, .037, .041), r(Y.el, .036, .04), r(Y.el - .05, .038, .041), r(Y.el - .13, .033, .036), r(Y.wrist + .03, .025, .029), r(Y.wrist - .012, .023, .029)], { seg: 24, weight: wArm(s) }); }));
    const neckGeo = () => once('neck', () => loft([[Y.torso + .5, .062, .056, .062, 0, -.008], [Y.torso + .56, .05, .046, .054, 0, -.008], [Y.torso + .62, .046, .044, .052, 0, -.006], [Y.torso + .68, .046, .044, .05, 0, 0]], { seg: 32, weight: (x, y) => { const h = sm(Y.torso + .55, Y.torso + .64, y); return [['torso', 1 - h], ['head', h]]; } }));
    const collarGeo = kind => once('collar' + kind, () => { const T = Y.torso, w = () => [['torso', 1]];
      if (kind === 'hoodie') return join([loft([[T + .505, .1, .066, .1], [T + .54, .105, .074, .118], [T + .575, .085, .066, .1], [T + .568, .064, .053, .074], [T + .54, .062, .052, .066]], { seg: 40, weight: w })]);
      const h = kind === 'plain' || kind === 'vest' ? .012 : .034;
      return loft([[T + .535, .078, .064, .072], [T + .55 + h * .5, .069, .062, .066], [T + .55 + h, .062, .057, .062], [T + .55 + h * .92, .057, .053, .058], [T + .54, .058, .052, .058]], { seg: 40, sub: 5, weight: w }).applyMatrix4(new THREE.Matrix4().set(1, 0, 0, 0, 0, 1, -DIP, 0, 0, 0, 1, 0, 0, 0, 0, 1)); });
    // hand hanging down from the wrist (elbow space, y = -l at the wrist): palm, four slightly curled fingers, thumb. The palm sits on the grip point
    const handGeo = side => once('hand' + side, () => { const g = [ball(.0165, .046, .031, 0, -.048, .002), ball(.0222, .034, .0285, 0, -.002, 0)], d = -side;   // thumb side faces forward, palm faces the leg
      const finger = (z, y, len, r, curl) => { const parts = []; let px = 0, py = y, a = .1; [0.46, .32, .26].forEach((k, i) => { const l = len * k, q = r * (1 - i * .1), c = new THREE.CapsuleGeometry(q, l, 6, 12); c.translate(0, -l / 2, 0); c.rotateZ(-d * a); c.translate(px, py, z); parts.push(c); px -= d * Math.sin(a) * l; py -= Math.cos(a) * l; a += curl; }); return parts; };
      [[.021, -.083, .066, .0078], [.0065, -.089, .074, .008], [-.0075, -.086, .068, .0077], [-.02, -.078, .053, .0068]].forEach(([z, y, l, r]) => g.push(...finger(z, y, l, r, .2)));
      const t = new THREE.CapsuleGeometry(.0088, .034, 6, 12).rotateX(.55).translate(d * -.004, -.05, .037), t2 = new THREE.CapsuleGeometry(.0078, .022, 6, 12).rotateX(.18).translate(d * -.007, -.079, .046); g.push(t, t2);
      return join(g.map(q => (q.deleteAttribute('uv'), q))); });
    const shoeGeo = part => once('shoe' + part, () => { const g = new THREE.SphereGeometry(1, 36, 28), p = g.attributes.position, sole = part === 'sole';
      for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = Math.sign(z) * Math.abs(z) ** .8, w = .0435 * (1 + .12 * sm(-.2, .5, k) - .22 * sm(.62, 1, k)), sx = Math.sign(x) * Math.abs(x) ** .8 * w * (sole ? 1.06 : 1), sz = .048 + k * .132 * (sole ? 1.02 : 1);
        const top = .052 - .042 * sm(-.15, .72, k); p.setXYZ(i, sx, sole ? -.043 + clamp(y * 3, -1, 1) * .0075 : -.036 + (y > 0 ? y ** .75 * (top + .036) : y * .012), sz); }
      g.computeVertexNormals(); return g; });

    // ---- head ----
    // θ = angle from the front, φ = angle from the crown. The face takes most of the texture: θ ±1.2 and φ .6..2.6 fill 80 % of it each way
    const FT = 1.2, F0 = .6, F1 = 2.6, uOf = t => Math.abs(t) <= FT ? .5 + t / FT * .4 : .5 + Math.sign(t) * (.4 + (Math.abs(t) - FT) / (Math.PI - FT) * .1), vOf = p => p < F0 ? p / F0 * .1 : p > F1 ? .9 + (p - F1) / (Math.PI - F1) * .1 : .1 + (p - F0) / (F1 - F0) * .8;
    const HEADS = {
      human: { W: .0835, H: .13, eyeT: .385, eyeP: 1.545, brow: -.0215, nose: 2.0, mouth: 2.225, eye: .0168, open: .006, iris: .0064, lip: .0225, real: true },
      chibi: { W: .34, H: .34, eyeT: .4, eyeP: 1.62, brow: -.105, nose: 1.9, mouth: 2.08, eye: .062, open: .062, iris: .047, lip: .05, real: false } };
    function headPoint(t, p, out) {   // the human head: jaw, cheekbones, brow, eye sockets, nose, lips, chin
      const s = Math.sin(p), y = Math.cos(p), C = Math.cos(t), S = Math.sin(t), low = sm(.05, -.95, y), front = sm(-.25, .6, C);
      const sk = s ** (y > 0 ? .8 : 1);
      let x = .0835 * sk * s ** (-.3 * low) * Math.sign(S) * Math.abs(S) ** .9 * (1 - .2 * low), Yv = .13 * y - .006 * low * front, z = C > 0 ? .1 * sk * s ** (-.5 * low) * C ** .94 : -.112 * sk * s ** (.7 * low) * Math.abs(C) ** .9;
      const a = Math.abs(t), f = (dt, st, dp, sp) => bump(a - dt, st) * bump(p - dp, sp);
      z -= .0085 * f(.385, .19, 1.545, .12); z += .0035 * bump(a, .5) * bump(p - 1.34, .09); x += Math.sign(S) * .0025 * f(.8, .28, 1.75, .2); z += .0035 * f(.55, .22, 1.8, .16);
      const nk = p < 1.96 ? sm(1.42, 1.96, p) ** 1.25 : 1 - sm(1.96, 2.075, p), nw = .085 + .05 * sm(1.6, 1.97, p); z += .0235 * nk * bump(a, nw); z += .0048 * f(.155, .06, 1.98, .06);   // bridge, tip, wings
      z += .0048 * bump(a, .24) * (bump(p - 2.17, .05) * .9 + bump(p - 2.285, .055)); z -= .0028 * bump(a, .3) * bump(p - 2.4, .06); z += .0065 * bump(a, .3) * bump(p - 2.62, .16);
      return out.set(x, Yv, z);
    }
    const headGeo = kind => once('head' + kind, () => { const g = new THREE.SphereGeometry(1, 128, 96), p = g.attributes.position, uv = g.attributes.uv, v = new THREE.Vector3();
      for (let i = 0; i < p.count; i++) { const t = (uv.getX(i) - .5) * TAU, f = (1 - uv.getY(i)) * Math.PI; if (kind === 'human') headPoint(t, f, v); else v.set(.34 * Math.sin(f) * Math.sin(t), .34 * Math.cos(f), .34 * Math.sin(f) * Math.cos(t)); p.setXYZ(i, v.x, v.y, v.z); uv.setXY(i, uOf(clamp(t, -Math.PI, Math.PI)), 1 - vOf(f)); }
      g.computeVertexNormals(); return g; });
    // short hair: a shell over the head from the crown to the hairline, thick on top, thin at the edge, combed in strands
    const hairline = a => 1.0 + .16 * sm(.35, 1.0, a) + .52 * sm(1.12, 1.32, a) - .3 * sm(1.42, 1.62, a) + .34 * sm(1.62, 1.95, a) + .42 * sm(2.0, 2.7, a);
    const hairGeo = kind => once('hair' + kind, () => { const A = 160, N = 40, P = [], uv = [], idx = [], v = new THREE.Vector3(), q = new THREE.Vector3(), S = kind === 'human' ? 1 : 0;
      for (let i = 0; i <= N; i++) for (let j = 0; j <= A; j++) { const t = (j / A - .5) * TAU, a = Math.abs(t), k = i / N, p = Math.max(1e-3, k * (S ? hairline(a) : 1.02 + .2 * sm(.3, 1.2, a) + .75 * sm(1.25, 1.75, a)));
        if (S) headPoint(t, p, v); else v.set(.34 * Math.sin(p) * Math.sin(t), .34 * Math.cos(p), .34 * Math.sin(p) * Math.cos(t));
        const u = S ? 1 : 2.6, strand = Math.sin(t * 23 + Math.sin(t * 7) * 2) * .5 + Math.sin(t * 51 + p * 3) * .5, thick = u * ((.009 + .002 * sm(1.5, .2, p) + .004 * bump(a, .9) * sm(.4, .9, k)) * (1 - k ** 9) + .0013 * strand * sm(0, .35, p) * (1 - k ** 4) - .0015 * k ** 9);
        q.copy(v).normalize(); v.addScaledVector(q, thick); P.push(v.x, v.y, v.z); uv.push(j / A, 1 - k); }
      const w = A + 1; for (let i = 0; i < N; i++) for (let j = 0; j < A; j++) { const a = i * w + j, c = a + w; idx.push(a, c, a + 1, a + 1, c, c + 1); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g; });
    const hairTex = color => { const nm = once('hairN', () => normalFrom(canvas(1024, 256, g => { const R = seeded(31); g.fillStyle = '#808080'; g.fillRect(0, 0, 1024, 256); for (let i = 0; i < 1500; i++) { g.strokeStyle = R() < .5 ? 'rgba(255,255,255,.22)' : 'rgba(0,0,0,.24)'; g.lineWidth = .8 + R() * 1.8; const x = R() * 1024, y = R() * 200; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (R() - .5) * 26, y + 60 + R() * 120); g.stroke(); } }), .03));
      return { nm, map: texOf(canvas(1024, 256, g => { const R = seeded(37); g.fillStyle = color; g.fillRect(0, 0, 1024, 256); for (let i = 0; i < 2600; i++) { g.strokeStyle = R() < .55 ? shade(color, -.18 - R() * .3) : shade(color, .05 + R() * .12); g.globalAlpha = .35; g.lineWidth = .7 + R() * 1.4; const x = R() * 1024, y = R() * 256 - 40; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (R() - .5) * 26, y + 50 + R() * 130); g.stroke(); } }), true) }; };
    const earGeo = () => once('ears', () => join([-1, 1].flatMap(d => { const g = new THREE.SphereGeometry(1, 28, 20), p = g.attributes.position;
      for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const rim = Math.hypot(y, z), dish = x > 0 ? -.75 * bump(rim, .55) : 0; x = x * .55 + dish; const yy = y * (y < 0 ? .029 : .03), zz = z * .0185 * (1 - .28 * sm(0, -1, y)); p.setXYZ(i, d * (.083 + x * .0095 + (zz < 0 ? -zz * .55 : 0)), yy - .008, zz - .012 - yy * .18); }
      if (d < 0) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) { const a = ix[i]; ix[i] = ix[i + 1]; ix[i + 1] = a; } } g.computeVertexNormals(); return [g]; })));

    // ---- the drawn face: the same expressions, mouth shapes, blinks and look directions as the pixel face (EXPR, MOUTHS) ----
    function drawSmooth(g, F, o, kind, mouth, blink, lookDir) {
      const e = EXPR[kind] || EXPR.idle, look = lookDir ?? e.look ?? 0, shut = blink && e.eyes !== 'arc', real = F.real, u = F.eye, ex = F.W * F.eyeT, ey = F.H * (F.eyeP - HALF), skin = o._skin, dark = shade(skin, -.55), K = '#1c1210';
      const glow = (c, x, y, rx, ry, a) => { g.save(); g.translate(x, y); g.scale(rx, ry); const q = g.createRadialGradient(0, 0, 0, 0, 0, 1); q.addColorStop(0, c); q.addColorStop(1, c.slice(0, 7) + '00'); g.globalAlpha = a; g.fillStyle = q; g.fillRect(-1, -1, 2, 2); g.restore(); };
      const warm = blend(skin, '#c8402e', .5), hairC = o.hair ? shade(o.hair, real ? -.25 : -.1) : '#2a1a10';
      if (o._flush) glow(o._flush, 0, ey + u * .6, F.W * 1.25, F.H * .95, real ? .42 : .6);   // blood rushes to the face; ears and neck stay as they are
      for (const s of [-1, 1]) { glow(warm, s * ex * 1.55, ey + u * 2.1, u * 1.7, u * 1.3, real ? .2 : .34); if (real) { glow(dark, s * ex * .82, ey - u * .1, u * 1.35, u * .85, .3); glow(dark, s * ex, ey + u * .72, u * 1.1, u * .4, .16); } }
      const ny = F.H * (F.nose - HALF);
      if (real) { glow(warm, 0, ny - .004, .017, .014, .22); for (const s of [-1, 1]) { glow(K, s * .0066, ny + .0075, .0042, .0026, .85); glow(dark, s * .0135, ny + .001, .004, .008, .32); } glow(dark, 0, ny + .0105, .012, .0035, .3); }
      else glow(warm, 0, ny, u * .35, u * .22, .6);
      // eyes
      const H = { open: F.open, wide: F.open * 1.42, half: F.open * .58, arc: 0, wink: F.open }[e.eyes] * (shut ? 0 : 1);
      [-1, 1].forEach(s => { const smile = e.eyes === 'arc' || (e.eyes === 'wink' && s > 0 && !shut), h = smile ? 0 : H, lw = u * (real ? .12 : .2); g.save(); g.translate(s * ex, ey); g.scale(s, 1);   // +x = outer corner
        g.lineCap = g.lineJoin = 'round';
        if (h < u * .05) { const b = smile ? -u * .62 : u * (real ? .3 : .42); g.strokeStyle = real ? K : '#1a1412'; g.lineWidth = lw * 1.25; g.beginPath(); g.moveTo(-u, u * .06); g.quadraticCurveTo(0, b * 1.7, u * 1.02, 0); g.stroke();
          if (real) { g.strokeStyle = dark; g.globalAlpha = .45; g.lineWidth = lw * .6; g.beginPath(); g.moveTo(-u * .9, -u * .42); g.quadraticCurveTo(0, -u * .78 + b * .3, u, -u * .4); g.stroke(); } g.restore(); return; }
        const up = -h * (real ? 1.62 : 1.25), dn = h * (real ? .98 : 1.1), lid = p => { p.moveTo(-u, h * .18); p.bezierCurveTo(-u * .55, up, u * .45, up * 1.04, u, -h * .08); }, eye = () => { g.beginPath(); lid(g); g.bezierCurveTo(u * .6, dn, -u * .5, dn * 1.05, -u, h * .18); g.closePath(); };
        if (!real) { g.beginPath(); g.ellipse(0, 0, u * .82, h * .98, 0, 0, TAU); }
        else eye();
        g.save(); g.clip(); g.fillStyle = real ? '#ebe5de' : '#ffffff'; g.fillRect(-u * 1.2, -h * 3, u * 2.4, h * 6);
        const ir = F.iris, ix = look * s * u * (real ? .42 : .24) - (real ? u * .03 : 0), iy = real ? -h * .08 : h * .06, q = g.createRadialGradient(ix, iy, ir * .2, ix, iy, ir), eyeC = o.eyes || '#4a2c1a';
        q.addColorStop(0, shade(eyeC, -.35)); q.addColorStop(.45, eyeC); q.addColorStop(.78, shade(eyeC, .14)); q.addColorStop(1, shade(eyeC, -.7)); g.fillStyle = q; g.beginPath(); g.arc(ix, iy, ir, 0, TAU); g.fill();
        if (real) for (let i = 0; i < 26; i++) { const a = i * 2.4; g.strokeStyle = i % 2 ? 'rgba(255,214,160,.16)' : 'rgba(0,0,0,.2)'; g.lineWidth = ir * .05; g.beginPath(); g.moveTo(ix + Math.cos(a) * ir * .45, iy + Math.sin(a) * ir * .45); g.lineTo(ix + Math.cos(a) * ir * .88, iy + Math.sin(a) * ir * .88); g.stroke(); }
        g.fillStyle = '#080605'; g.beginPath(); g.arc(ix, iy, ir * (e.eyes === 'wide' ? .34 : .44), 0, TAU); g.fill();
        g.fillStyle = 'rgba(255,255,255,.95)'; g.beginPath(); g.arc(ix - s * ir * .34, iy - ir * .36, ir * (real ? .17 : .28), 0, TAU); g.fill(); g.fillStyle = 'rgba(255,255,255,.4)'; g.beginPath(); g.arc(ix + s * ir * .36, iy + ir * .4, ir * (real ? .1 : .14), 0, TAU); g.fill();
        const sh = g.createLinearGradient(0, up, 0, up * .1); sh.addColorStop(0, 'rgba(40,20,14,.6)'); sh.addColorStop(1, 'rgba(40,20,14,0)'); g.fillStyle = sh; g.fillRect(-u * 1.2, up * 1.2, u * 2.4, -up * 1.3);   // the lid's shadow on the eyeball
        if (real) { g.fillStyle = blend(skin, '#c04a40', .55); g.beginPath(); g.arc(-u * .95, h * .2, u * .13, 0, TAU); g.fill(); }
        g.restore();
        if (!real && e.eyes === 'half') { g.fillStyle = skin; g.fillRect(-u, -F.open * 1.1, u * 2, F.open * .62); }
        g.strokeStyle = K; g.lineWidth = lw; g.beginPath(); if (real) lid(g); else { g.ellipse(0, 0, u * .82, h * .98, 0, Math.PI * 1.06, TAU * .97); } g.stroke();
        if (real) { g.lineWidth = lw * .5; for (let i = 0; i < 9; i++) { const k = .25 + i * .085, x = -u + 2 * u * k, y = up * .76 * 4 * k * (1 - k) * (1 - .1 * k); g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + u * .06 * k, y - u * .1, x + u * (.05 + .14 * k), y - u * .15); g.stroke(); }
          g.strokeStyle = dark; g.globalAlpha = .55; g.lineWidth = lw * .55; g.beginPath(); g.moveTo(-u * .86, h * .2 + up * .52 - u * .06); g.bezierCurveTo(-u * .45, up * 1.42 - u * .06, u * .5, up * 1.42 - u * .05, u * 1.12, up * .28); g.stroke();
          g.globalAlpha = .5; g.lineWidth = lw * .45; g.beginPath(); g.moveTo(-u * .85, h * .42); g.bezierCurveTo(-u * .4, dn * 1.05, u * .55, dn, u, h * .02); g.stroke(); }
        g.restore(); });
      // brows: hair strokes along a tapered arc; [lift, tilt] from the expression (tilt > 0 = inner end up)
      const BR = { flat: [0, 0], smug: [-.28, -.1], high: [.62, .06], angry: [-.42, -.42], sad: [.12, .48] };
      [-1, 1].forEach(s => { const [lift, tilt] = e.brow === 'oneup' ? (s > 0 ? [.62, .05] : [-.2, -.08]) : BR[e.brow] || BR.flat, y0 = ey + F.brow - lift * u * (real ? .42 : .5), bw = u * (real ? 1.25 : .95), th = u * (real ? .3 : .17);
        g.save(); g.translate(s * ex, y0); g.scale(s, 1); const at = k => [-bw + k * bw * 2.05, -tilt * u * .75 * (1 - k * 1.5) - Math.sin(k * 2.5) * u * (real ? .3 : .22) + (k > .7 ? (k - .7) * u * .75 : 0)];
        g.fillStyle = hairC; g.globalAlpha = real ? .62 : 1; g.beginPath(); for (let i = 0; i <= 16; i++) { const k = i / 16, [x, y] = at(k); g[i ? 'lineTo' : 'moveTo'](x, y - th * (1 - k ** 3) * .5); } for (let i = 16; i >= 0; i--) { const k = i / 16, [x, y] = at(k); g.lineTo(x, y + th * (1 - k ** 2) * .5); } g.fill();
        if (real) { g.strokeStyle = hairC; g.globalAlpha = .75; g.lineWidth = u * .035; g.lineCap = 'round'; const R = seeded(41); for (let i = 0; i < 70; i++) { const k = R(), [x, y] = at(k), q = (R() - .5) * th * 1.15 * (1 - k * .7); g.beginPath(); g.moveTo(x, y + q); g.lineTo(x + u * (.1 + k * .1), y + q - u * (.13 - k * .16)); g.stroke(); } }
        g.restore(); });
      // mouth: corners at ±w lifted by c, inner opening up/dn, teeth and tongue inside, lips around it
      const L = F.lip, m = mouth || e.mouth, my = F.H * (F.mouth - HALF), M = { line: [.92, 0, 0, 0], closed: [.92, 0, 0, 0], smirk: [1, .1, 0, 0, .3], smile: [1.12, .24, 0, 0], laugh: [1.16, .3, .06, .68, 0, 1, 1], gasp: [.56, 0, .5, .66, 0, 0, 1], teeth: [1, -.1, .2, .26, 0, 2], frown: [.92, -.24, 0, 0], side: [.72, .02, 0, 0, .1],
        small: [.72, .02, .06, .16, 0, 1], open: [.86, .02, .16, .46, 0, 1, 1], wide: [1.12, .1, .14, .42, 0, 1, 1], oo: [.42, 0, .22, .3] }[m] || [.92, 0, 0, 0];
      const w = M[0] * L, c = -M[1] * L, a = -M[2] * L, b = M[3] * L, asym = (M[4] || 0) * L, ox = m === 'side' ? L * .28 : 0, lipC = blend(skin, real ? '#a03c3a' : '#c0504a', real ? .5 : .55), T = L * (real ? .32 : .16), oo = m === 'oo' ? 1.35 : 1;
      g.save(); g.translate(ox, my); const cu = c * .55; g.lineCap = g.lineJoin = 'round';
      if (real) { g.fillStyle = lipC; g.beginPath(); g.moveTo(-w, c); g.bezierCurveTo(-w * .6, c * .6 + a - T * .75, -w * .28, a - T * 1.12 * oo - cu, 0, a - T * .78 * oo - cu); g.bezierCurveTo(w * .28, a - T * 1.12 * oo - cu, w * .6, c * .6 + a - T * .75, w, c - asym); g.bezierCurveTo(w * .55, b + T * 1.3 * oo - cu, -w * .55, b + T * 1.3 * oo - cu, -w, c); g.fill();
        glow('#ffffff', 0, b + T * .5 - cu, w * .5, T * .34, .2); glow(dark, 0, b + T * 1.75 - cu, w * .7, T * .5, .28); for (const s of [-1, 1]) glow(dark, s * w * 1.04, c - (s > 0 ? asym : 0), L * .16, L * .16, .4); }
      const inner = () => { g.beginPath(); g.moveTo(-w * .94, c); g.bezierCurveTo(-w * .5, a * 1.3 - cu * .4, w * .5, a * 1.3 - cu * .4, w * .94, c - asym); g.bezierCurveTo(w * .55, b * 1.32 - cu * .4, -w * .55, b * 1.32 - cu * .4, -w * .94, c); g.closePath(); };
      if (M[2] || M[3]) { inner(); g.save(); g.clip(); g.fillStyle = '#3c0f10'; g.fillRect(-w * 2, -L * 2, w * 4, L * 4);
        if (M[6]) { g.fillStyle = '#b8504c'; g.beginPath(); g.ellipse(0, b * 1.02 - cu * .4, w * .62, b * .42, 0, 0, TAU); g.fill(); }
        if (M[5]) { g.fillStyle = '#f2ece0'; g.beginPath(); g.moveTo(-w, -L); g.lineTo(w, -L); const ty = M[5] === 2 ? b : a + (b - a) * .3; g.lineTo(w, ty + c * .4); g.quadraticCurveTo(0, ty - cu * .5, -w, ty + c * .4); g.fill(); g.strokeStyle = 'rgba(90,60,50,.3)'; g.lineWidth = L * .025; for (let i = -4; i <= 4; i++) { g.beginPath(); g.moveTo(i * w * .2, -L); g.lineTo(i * w * .2, ty * (M[5] === 2 ? 1.2 : .9)); g.stroke(); } if (M[5] === 2) { g.beginPath(); g.moveTo(-w, (a + b) / 2); g.lineTo(w, (a + b) / 2); g.stroke(); } }
        g.restore(); }
      g.strokeStyle = real ? 'rgba(66,22,18,.85)' : '#5a241c'; g.lineWidth = L * (real ? .07 : .16); g.beginPath(); g.moveTo(-w, c); if (M[2] || M[3]) g.bezierCurveTo(-w * .5, a * 1.3 - cu * .4, w * .5, a * 1.3 - cu * .4, w, c - asym); else g.bezierCurveTo(-w * .45, real ? -c * .35 + L * .03 : -c * .5, w * .45, real ? -c * .35 + L * .03 : -c * .5, w, c - asym); g.stroke();
      if (!real && (M[2] || M[3])) { inner(); g.stroke(); }
      g.restore();
      if (o.moustache) { const R = seeded(43), y = my - L * .52; g.strokeStyle = o.hair ? shade(o.hair, -.15) : '#2e2420'; g.lineCap = 'round'; g.lineWidth = L * .05; g.globalAlpha = .9; for (let i = 0; i < 240; i++) { const s = R() < .5 ? -1 : 1, k = R(), x = s * k * L * 1.15; g.beginPath(); g.moveTo(x, y - L * .2 * (1 - k * .8) + R() * L * .3 + k * k * L * .18); g.lineTo(x + s * L * .13, y + L * (.1 + k * .16) + R() * L * .12); g.stroke(); } g.globalAlpha = 1; }
    }
    // texture per (expression, mouth, blink, look), made on first use, like the pixel faces
    function faceSmooth(o, kind) { const F = HEADS[kind], N = 1024, made = new Map(), kx = N * .4 / FT / F.W, ky = N * .8 / (F1 - F0) / F.H, y0 = vOf(HALF) * N; let base = {};
      return key => { if (made.has(key)) return made.get(key); const [k, mouth, blink, look] = key.split('|'), flush = !!(EXPR[k] || {}).flush, skin = o.skin;
        const bg = base[skin] || (base[skin] = canvas(N, N, g => { const R = seeded(29); g.fillStyle = skin; g.fillRect(0, 0, N, N);
          if (F.real) for (let i = 0; i < 5200; i++) { g.fillStyle = R() < .5 ? shade(skin, -.3) : blend(skin, R() < .5 ? '#d2604a' : '#ffffff', .4); g.globalAlpha = .035 + R() * .05; g.beginPath(); g.arc(R() * N, R() * N, .8 + R() * R() * 9, 0, TAU); g.fill(); }   // skin is never one flat colour
          if (o.hair) { g.globalAlpha = 1; g.fillStyle = shade(o.hair, -.1); g.filter = 'blur(5px)'; g.beginPath(); for (let i = -64; i <= 64; i++) { const t = i / 64 * Math.PI, p = F.real ? hairline(Math.abs(t)) - .05 : .95 + .2 * sm(.3, 1.2, Math.abs(t)) + .75 * sm(1.25, 1.75, Math.abs(t)); g.lineTo(uOf(t) * N, vOf(p) * N); } g.lineTo(N, 0); g.lineTo(0, 0); g.fill(); g.filter = 'none'; } }));
        const t = texOf(canvas(N, N, g => { g.drawImage(bg, 0, 0); g.setTransform(kx, 0, 0, ky, N / 2, y0); drawSmooth(g, F, { ...o, _skin: skin, _flush: flush ? o.angrySkin || '#d9604e' : null }, k, mouth || undefined, blink === '1', look === '' ? undefined : +look); }));
        made.set(key, t); return t; }; }
    const faceRough = kind => once('fr' + kind, () => { const F = HEADS[kind], N = 256, kx = N * .4 / FT / F.W, ky = N * .8 / (F1 - F0) / F.H; return texOf(canvas(N, N, g => { g.fillStyle = 'rgb(158,158,158)'; g.fillRect(0, 0, N, N); g.setTransform(kx, 0, 0, ky, N / 2, vOf(HALF) * N);
      g.fillStyle = 'rgb(120,120,120)'; g.beginPath(); g.ellipse(0, F.H * (F.mouth - HALF), F.lip, F.lip * .4, 0, 0, TAU); g.fill(); g.fillStyle = 'rgb(70,70,70)'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * F.W * F.eyeT, F.H * (F.eyeP - HALF), F.eye * .85, F.open * .85, 0, 0, TAU); g.fill(); } }), false); });

    function hatParts(kind, y, r) {   // [geometry, y, z] around the head joint; same sizes as the pixel hats
      const lathe = pts => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0] * r, p[1] * r)), 64);
      if (kind === 'hard') { const g = lathe([[1.0, -.05], [1.2, -.05], [1.23, -.02], [1.2, .02], [1.05, .05], [1.0, .16], [.95, .46], [.79, .75], [.5, .93], [.2, .98], [1e-4, .985]]), p = g.attributes.position;   // the brim runs out into a short peak, a ridge crosses the crown
        for (let i = 0; i < p.count; i++) { const x = p.getX(i) / r, y = p.getY(i) / r, z = p.getZ(i) / r, q = Math.hypot(x, z), out = sm(1.02, 1.2, q) * sm(.2, 1, z / q); p.setXYZ(i, x * r, (y + .06 * bump(x, .16) * sm(.45, .8, y) - .1 * out) * r, (z * 1.1 + .34 * out) * r); }
        g.computeVertexNormals(); return [[g, y, 0]]; }
      if (kind === 'cowboy') return [[lathe([[.7, 0], [1.2, -.04], [1.62, .02], [1.78, .16], [1.8, .2], [1.75, .2], [1.6, .08], [1.2, .02], [.92, .05], [.88, .2], [.84, .6], [.78, .95], [.6, 1.08], [.3, 1.02], [1e-4, .98]]), y + r * .02, 0]];
      if (kind === 'cap') return [[join([lathe([[1.0, -.04], [1.03, 0], [1.02, .3], [.92, .62], [.7, .86], [.38, .98], [1e-4, 1.02]]), ball(r * .07, r * .05, r * .07, 0, r * 1.02, 0)]), y - r * .1, 0], [visor(r, .98, 1.15), y - r * .1, 0]];
      return [];
    }
    function visor(r, inner, len) { const P = [], idx = [], uv = [], n = 28, m = 6; for (const lay of [1, -1]) for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const a = (i / n - .5) * 1.9, k = j / m, reach = inner + len * k * Math.max(0, Math.cos(a * 1.6)) ** .7, x = Math.sin(a) * (inner + (reach - inner) * .35), z = Math.cos(a) * inner + (reach - inner); P.push(x * r, r * (-.1 * k * k - .14 * (x * x) * k + lay * .028 * (1 - .9 * k ** 4)), z * r); uv.push(0, 0); }
      const w = m + 1, off = (n + 1) * w; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = i * w + j, b = a + w; idx.push(a, a + 1, b, b, a + 1, b + 1); idx.push(off + a, off + b, off + a + 1, off + b, off + b + 1, off + a + 1); }
      for (let i = 0; i < n; i++) { const a = i * w + m, b = a + w; idx.push(a, off + a, b, b, off + a, off + b); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g; }

    // ---- put it on the rig ----
    function dress(R, P, PS, hat) {
      const o = R.opts, human = o.rig === 'human', S = { all: [], outlined: false }, cloth = (c, kind) => { const t = limbCloth(kind); return mat(c, t.map, { ...P, normalMap: t.nm, roughMap: rough(.93) }); };
      const skin = mat(o.skin, null, { ...PS, roughMap: rough(.62) }), tt = topSmooth(o.top, o.topColor), top = mat('#ffffff', tt.map, { ...P, normalMap: tt.nm, roughMap: rough(.93) }), hatM = mat(o.hatColor, null, { ...P, roughMap: rough(o.hat === 'hard' ? .35 : .9) });
      S.faces = faceSmooth(o, o.rig); S.faceMat = mat('#ffffff', S.faces(R._faceKey || 'idle|||'), { ...PS, roughMap: faceRough(o.rig) });
      const add = (g, m, parent, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(g, m); q.position.set(x, y, z); parent.add(q); S.all.push(q); return q; };
      const hy = human ? .12 : .3, hz = human ? .01 : 0; add(headGeo(o.rig), S.faceMat, R.headPivot, 0, hy, hz);
      if (o.hair) { const t = hairTex(o.hair); add(hairGeo(o.rig), mat('#ffffff', t.map, { ...P, normalMap: t.nm, roughMap: rough(.55) }), R.headPivot, 0, hy, hz); }
      hatParts(o.hat, hat[0] + (human ? 0 : .04), hat[1]).forEach(([g, y, z]) => add(g, hatM, R.headPivot, 0, y, z));
      if (human) {
        const long = o.sleeves ? o.sleeves === 'long' : o.top === 'suit' || o.top === 'hoodie', shirt = cloth(o.sleeve, 'arm'), shoe = mat(o.shoes, null, { ...P, roughMap: rough(.45) }), sole = mat(shade(o.shoes, -.55), null, { ...P, roughMap: rough(.9) }), pants = cloth(o.pants, 'leg');
        add(earGeo(), skin, R.headPivot, 0, hy, hz);
        // joints back to the rest pose while the skin is bound, then as they were
        const J = [R.hips, R.torso, R.headPivot, R.L.arm.sh, R.L.arm.el, R.L.leg.hp, R.L.leg.kn, R.R.arm.sh, R.R.arm.el, R.R.leg.hp, R.R.leg.kn], was = J.map(j => [j.position.clone(), j.quaternion.clone(), j.scale.clone()]);
        J.forEach((j, i) => { j.position.copy(R._rest[i]); j.quaternion.identity(); j.scale.set(1, 1, 1); }); R.root.updateWorldMatrix(true, true);
        S.skeleton = new THREE.Skeleton(J);
        const skinned = (g, m) => { const q = new THREE.SkinnedMesh(g, m); q.frustumCulled = false; R.root.add(q); q.updateMatrixWorld(true); q.bind(S.skeleton); S.all.push(q); };
        skinned(torsoGeo(o.belly), top); skinned(pelvisGeo(), mat(o.pants, null, { ...P, roughMap: rough(.93) })); skinned(legGeo(), pants); skinned(sleeveGeo(long), shirt); skinned(yokeGeo(), shirt); if (!long) skinned(armGeo(), skin); skinned(neckGeo(), skin);
        skinned(collarGeo(['shirt', 'suit', 'hoodie', 'vest'].includes(o.top) ? o.top : 'plain'), mat(o.top === 'suit' ? '#f3f1ec' : o.top === 'vest' ? o.sleeve : o.topColor, null, { ...P, roughMap: rough(.93) }));
        J.forEach((j, i) => { j.position.copy(was[i][0]); j.quaternion.copy(was[i][1]); j.scale.copy(was[i][2]); }); R.root.updateWorldMatrix(true, true);
        for (const s of ['L', 'R']) { const d = s === 'L' ? -1 : 1; add(handGeo(d), skin, R[s].arm.el, 0, Y.wrist - Y.el, 0); add(shoeGeo('upper'), shoe, R[s].leg.ank); add(shoeGeo('sole'), sole, R[s].leg.ank); }
      } else {   // the toy body is already round: it gets the drawn face, hair and cloth
        const g = once('chibiTorso', () => { const g = new THREE.SphereGeometry(1, 48, 36).rotateY(-HALF).scale(.3, .345, .255), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, clamp((g.attributes.position.getY(i) + .345) / .69)); return g; }); add(g, top, R.torso, 0, .26, 0);
      }
      return S;
    }
    // anime has smooth people and ink lines: the same surfaces, a little fatter, seen from inside
    function ink(S) { S.outlined = true; S.all.slice().forEach(m => { const g = m.geometry.clone(), p = g.attributes.position, n = g.attributes.normal; if (!g.attributes.uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(p.count * 2), 2)); for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * .006, p.getY(i) + n.getY(i) * .006, p.getZ(i) + n.getZ(i) * .006);
      let q; if (m.isSkinnedMesh) { q = new THREE.SkinnedMesh(g, outlineMat); q.frustumCulled = false; m.add(q); q.bind(S.skeleton, m.bindMatrix); } else { q = new THREE.Mesh(g, outlineMat); m.add(q); } outlines.push(q); }); }
    return { dress, ink };
  })();
  // called for every rig when it is made and whenever the style changes
  function setLook(R) {
    if (!R._pixel) return; const on = smoothLook(R);
    if (on && !R._smooth) R._smooth = R._dress();
    if (on && STYLES[state.style].outline && !R._smooth.outlined) people.ink(R._smooth);
    R._pixel.forEach(m => { m.visible = !on; }); if (R._smooth) R._smooth.all.forEach(m => { m.visible = on; }); R._faceKey = null;
  }
