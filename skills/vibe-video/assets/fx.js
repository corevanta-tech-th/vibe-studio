  // ================= living effects: smoke, dust, steam, fire, sparks, blasts, spray (pasted into kit.js by scripts/build.py) =================
  // One instanced mesh in the air layer draws every puff, flame, spark and drop, sorted back to front, so they cover and light each other correctly.
  //   · puffs are pictures of a rolling 3D cloud, drawn once at start-up with the light that reaches it from six sides: sun, sky, lamps and fire shade them like a solid
  //   · flames are frames of a small fluid simulation (hot gas rising, curling and tearing off), looped
  //   · every particle's path (gravity, drag, wind, eddies, bounces) is worked out once when it is first needed, then only read: any frame can be drawn in any order
  const LIVE = { list: [], mesh: null, cap: 0, hot: false, mirror: { value: 0 } }, MIRROR_LAYER = 4;
  const PUFF = 0, FLAME = 1, SPARK = 2, SHADE = 3, FLASH = 4, DROP = 5;

  // ---- noise block for the cloud pictures: soft lumps in r, creased "cauliflower" lumps in g; tiles in all directions ----
  let fxNoise = null, fxPuff = null, fxFire = null;
  function noiseBlock() {
    if (fxNoise) return fxNoise;
    const N = 48, D = new Uint8Array(N * N * N * 4), lat = f => { const L = new Float32Array(f * f * f), R = seeded(f * 97 + 5); for (let i = 0; i < L.length; i++) L[i] = R(); return L; };
    const oct = [4, 8, 16].map(f => [f, lat(f)]), s = v => v * v * (3 - 2 * v);
    const at = (f, L, x, y, z) => { x *= f / N; y *= f / N; z *= f / N; const i = x | 0, j = y | 0, k = z | 0, u = s(x - i), v = s(y - j), w = s(z - k), g = (a, b, c) => L[((k + c) % f * f + (j + b) % f) * f + (i + a) % f];
      const h = c => (g(0, 0, c) * (1 - u) + g(1, 0, c) * u) * (1 - v) + (g(0, 1, c) * (1 - u) + g(1, 1, c) * u) * v; return h(0) * (1 - w) + h(1) * w; };
    for (let z = 0, i = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++, i += 4) { const n = oct.map(([f, L]) => at(f, L, x, y, z)), b = n.map(v => 1 - Math.abs(v * 2 - 1));
      D[i] = 255 * (n[0] * .56 + n[1] * .29 + n[2] * .15); D[i + 1] = 255 * (b[0] * .5 + b[1] * .32 + b[2] * .18); D[i + 3] = 255; }
    const t = new THREE.Data3DTexture(D, N, N, N); t.format = THREE.RGBAFormat; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return (fxNoise = t);
  }
  // ---- puff flipbook: 36 moments in the life of a ball of smoke that rolls over itself, swells and frays; drawn once on the graphics side ----
  // first picture: light passed on from the right, left and top + coverage · second: from below, front and behind + how deep inside the cloud we look
  const PF = 6, PCELL = 128;
  function puffBook() {
    if (fxPuff) return fxPuff;
    const W = PF * PCELL, T = new THREE.WebGLRenderTarget(W, W, { count: 2, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
    const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: { tN: { value: noiseBlock() } }, vertexShader: 'out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: `precision highp sampler3D; uniform sampler3D tN; in vec2 vUv; layout(location = 0) out vec4 A; layout(location = 1) out vec4 B; float age;
        vec3 roll(vec3 p){ float r = length(p.xz) + 1e-4; vec2 q = vec2(r - .45, p.y); float g = age*3.4*exp(-dot(q, q)*3.), c = cos(g), s = sin(g); q = vec2(c*q.x - s*q.y, s*q.x + c*q.y); return vec3(p.xz/r*(q.x + .45), q.y).xzy; }   // turns over like a smoke ring
        float dens(vec3 p, float fine){ float r = length(p); if(r > .98) return 0.; vec3 q = roll(p);
          float n = texture(tN, q*.27 + vec3(.13, .37 - age*.06, .71)).r, b = fine > .5 ? texture(tN, q*.62 + vec3(.5, .1 - age*.12, .3)).g : .5;
          float body = 1.02 - r*1.12, d = body + (n - .5)*mix(1.5, 2.1, age) + (b - .5)*mix(.62, 1., age) - .1 - age*age*.46;
          return clamp(d*mix(3., 1.15, sqrt(age)), 0., 1.)*smoothstep(.98, .8, r); }
        float reach(vec3 p, vec3 d){ return exp(-(dens(p + d*.14, 0.) + dens(p + d*.34, 0.)*1.5 + dens(p + d*.62, 0.)*1.6)*(1.25 - age*.55)); }
        void main(){ vec2 g = vUv*${PF}., c = floor(g), q = (fract(g)*2. - 1.)*1.03; age = (c.y*${PF}. + c.x)/${PF * PF - 1}.; float rr = dot(q, q); A = vec4(.6, .6, .6, 0.); B = vec4(.6, .6, .6, 0.); if(rr >= 1.) return;
          float h = sqrt(1. - rr), T = 1., ds = 2.*h/15.; vec3 a = vec3(0.), b = vec3(0.); float w = 0., core = 0.;
          for(int i = 0; i < 15; i++){ vec3 p = vec3(q, h - (float(i) + .5)*ds); float d = dens(p, 1.); if(d < .01) continue;
            float k = 1. - exp(-d*ds*(7.5 - age*3.4)); float v = T*k; T *= 1. - k; w += v; core += v*smoothstep(.15, .95, d)*(1. - length(p)*.55);
            a += v*vec3(reach(p, vec3(1., 0., 0.)), reach(p, vec3(-1., 0., 0.)), reach(p, vec3(0., 1., 0.))); b += v*vec3(reach(p, vec3(0., -1., 0.)), reach(p, vec3(0., 0., 1.)), reach(p, vec3(0., 0., -1.))); if(T < .02) break; }
          if(w > .004){ A.rgb = a/w; B = vec4(b/w, core/w); } A.a = 1. - T; }` });
    const sc = new THREE.Scene(), q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); q.frustumCulled = false; sc.add(q); const keep = renderer.getRenderTarget();
    renderer.setRenderTarget(T); renderer.render(sc, new THREE.Camera()); renderer.setRenderTarget(keep); m.dispose(); return (fxPuff = T);
  }
  // ---- flame flipbook: 48 frames (2 s) of a 2D fluid simulation; one byte per point: how hot the gas is there ----
  const FW = 96, FH = 144, FX = 8, FY = 6, FN = FX * FY;
  function fireBook() {
    if (fxFire) return fxFire;
    const W = FW, H = FH, S = W * H, R = seeded(77), dt = 1 / 48, blend = 10;
    let u = new Float32Array(S), v = new Float32Array(S), T = new Float32Array(S), u2 = new Float32Array(S), v2 = new Float32Array(S), T2 = new Float32Array(S); const p = new Float32Array(S), dv = new Float32Array(S), w = new Float32Array(S);
    const at = (f, x, y) => { x = x < 0 ? 0 : x > W - 1.001 ? W - 1.001 : x; y = y < 0 ? 0 : y > H - 1.001 ? H - 1.001 : y; const i = x | 0, j = y | 0, a = x - i, b = y - j, k = j * W + i; return (f[k] * (1 - a) + f[k + 1] * a) * (1 - b) + (f[k + W] * (1 - a) + f[k + W + 1] * a) * b; };
    const jets = [...Array(7)].map((_, i) => ({ x: W * (.5 + ((i + .5) / 7 - .5) * .56), w: 3 + R() * 3.5, f: 3 + R() * 5, p: R() * 6.28, k: 1 - Math.abs((i + .5) / 7 - .5) * 1.1 }));   // burning spots that flare up and die down
    const step = t => {
      for (let y = 0, k = 0; y < H; y++) for (let x = 0; x < W; x++, k++) { const X0 = x - u[k] * dt, Y0 = y - (v[k] + 70) * dt; u2[k] = at(u, X0, Y0); v2[k] = at(v, X0, Y0); T2[k] = at(T, X0, Y0); }   // carried by the flow
      [u, u2] = [u2, u]; [v, v2] = [v2, v]; [T, T2] = [T2, T];
      for (let y = 0; y < 12; y++) for (let x = 0; x < W; x++) { let s = 0; for (const j of jets) { const d = (x - j.x - 5 * Math.sin(t * j.f * .5 + j.p)) / j.w; s += Math.exp(-d * d) * j.k * (.5 + .5 * Math.sin(t * j.f * 1.7 + j.p * 3) * Math.sin(t * j.f + j.p)); }
        const k = y * W + x; T[k] = Math.max(T[k], Math.min(1, s * 1.3 - .16) * Math.sin(Math.min(1, (y + 1) / 7) * 1.57) * (y > 8 ? .8 : 1)); }
      for (let k = 0; k < S; k++) { const c = T[k]; T[k] = Math.max(0, c - dt * (.75 + 1.3 * c * c * c + 1.1 * (k / W / H))); v[k] = (v[k] + c * 420 * dt) * (1 - .35 * dt); u[k] *= 1 - .35 * dt; }   // cools as it rises; heat lifts it
      for (const f of [u, v]) { for (let k = W; k < S - W; k++) w[k] = f[k] * .6 + (f[k - 1] + f[k + 1] + f[k - W] + f[k + W]) * .1; for (let k = W; k < S - W; k++) f[k] = w[k]; }
      for (let k = W + 1; k < S - W - 1; k++) w[k] = (v[k + 1] - v[k - 1] - u[k + W] + u[k - W]) * .5;
      for (let y = 2; y < H - 2; y++) for (let x = 2; x < W - 2; x++) { const k = y * W + x, gx = Math.abs(w[k + 1]) - Math.abs(w[k - 1]), gy = Math.abs(w[k + W]) - Math.abs(w[k - W]), l = Math.hypot(gx, gy) + 1e-4, e = 13 * dt * w[k]; u[k] += gy / l * e; v[k] -= gx / l * e; }   // keeps the small curls alive
      for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const k = y * W + x; dv[k] = (u[k + 1] - u[k - 1] + v[k + W] - v[k - W]) * .5 - T[k] * (y < 24 ? 1.6 : .2); }
      for (let n = 0; n < 24; n++) for (let y = 1; y < H - 1; y++) for (let x = 1, k = y * W + 1; x < W - 1; x++, k++) p[k] = (p[k - 1] + p[k + 1] + p[k - W] + p[k + W] - dv[k]) * .25;
      for (let x = 0; x < W; x++) { p[x] = p[x + W]; p[(H - 1) * W + x] = 0; } for (let y = 0; y < H; y++) p[y * W] = p[y * W + W - 1] = 0;
      for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) { const k = y * W + x; u[k] -= (p[k + 1] - p[k - 1]) * .5; v[k] -= (p[k + W] - p[k - W]) * .5; }
      for (let x = 0; x < W; x++) v[x] = 0;
    };
    let t = 0; const F = []; for (let i = 0; i < 60; i++) { step(t); t += dt; } for (let f = 0; f < FN + blend; f++) { for (let i = 0; i < 2; i++) { step(t); t += dt; } F.push(T.slice()); }
    for (let f = 0; f < blend; f++) { const k = (f + .5) / blend; for (let i = 0; i < S; i++) F[f][i] = F[f][i] * k + F[FN + f][i] * (1 - k); }   // the end flows into the start: no jump when it loops
    const D = new Uint8Array(W * FX * H * FY); for (let f = 0; f < FN; f++) { const cx = f % FX * W, cy = (f / FX | 0) * H; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) D[(cy + y) * W * FX + cx + x] = 255 * Math.min(1, F[f][y * W + x]) * Math.min(1, Math.min(x, W - 1 - x) / 8) * Math.min(1, (H - 1 - y) / 16); }
    const tx = new THREE.DataTexture(D, W * FX, H * FY, THREE.RedFormat); tx.minFilter = tx.magFilter = THREE.LinearFilter; tx.unpackAlignment = 1; tx.needsUpdate = true; return (fxFire = tx);
  }

  // ---- movement: wind that gusts, eddies shared by neighbours, bounces ----
  const gustAt = t => .75 + .25 * Math.sin(t * .37) + .7 * Math.max(0, Math.sin(t * .21 + 1)) ** 6;     // the same gusts that bend the trees
  function eddy(x, y, z, t, out) {                            // swirling air without sources or sinks: neighbours are carried along together
    const a = x * .9 + t * .31, b = y * .9 - t * .42, c = z * .9 + t * .27, d = x * 2.3 - t * .8, e = y * 2.3 - t * 1.1, f = z * 2.3 + t * .7;
    out[0] = Math.sin(c) + Math.cos(b) + .55 * (Math.sin(f) + Math.cos(e)); out[1] = Math.sin(a) + Math.cos(c) + .55 * (Math.sin(d) + Math.cos(f)); out[2] = Math.sin(b) + Math.cos(a) + .55 * (Math.sin(e) + Math.cos(d)); return out;
  }
  const _ed = [0, 0, 0];
  // path of one particle → positions every `dt`: { p, v, t0 (clip time), life, grav, drag, wind, swirl, scale, lift(age), floor, bounce, rate }
  function fly(o) {
    const dt = 1 / (o.rate || 30), n = Math.ceil(o.life / dt) + 2, P = new Float32Array(n * 3), sub = 2, h = dt / sub; let [x, y, z] = o.p, [vx, vy, vz] = o.v; const W = (o.wind ?? 1) * env.wind * 1.15, sw = o.swirl || 0, sc = o.scale || 1, floor = o.floor ?? -1e9;
    for (let i = 0; i < n; i++) { P[i * 3] = x; P[i * 3 + 1] = y; P[i * 3 + 2] = z;
      for (let j = 0; j < sub; j++) { const a = (i + j / sub) * dt, g = W * gustAt(o.t0 + a) * Math.min(1, .25 + Math.max(0, y) * .6); let ax = g, ay = 0, az = g * .35;
        if (sw) { eddy((x + (o.sx || 0)) * sc, y * sc, z * sc, o.t0 + a, _ed); ax += _ed[0] * sw; ay += _ed[1] * sw * .7; az += _ed[2] * sw; }
        const k = 1 - Math.exp(-(o.drag || 0) * h); vx += (ax - vx) * k; vy += (ay - vy) * k + ((o.grav || 0) + (o.lift ? o.lift(a / o.life) : 0)) * h; vz += (az - vz) * k;   // drag pulls it towards the speed of the air around it
        x += vx * h; y += vy * h; z += vz * h;
        if (y < floor) { y = floor + (floor - y) * (o.bounce || 0); vy = Math.abs(vy) * (o.bounce || 0); vx *= o.slide ?? .6; vz *= o.slide ?? .6; } } }
    return { P, n, dt };
  }
  function along(q, a, out) { const f = Math.max(0, Math.min(q.n - 1.001, a / q.dt)), i = f | 0, k = f - i, j = i * 3, P = q.P; out[0] = P[j] + (P[j + 3] - P[j]) * k; out[1] = P[j + 1] + (P[j + 4] - P[j + 1]) * k; out[2] = P[j + 2] + (P[j + 5] - P[j + 2]) * k; return out; }

  // ---- the shared mesh ----
  const LIVE_VS = `attribute vec4 iP, iA, iC, iV; uniform vec3 uLight, uSunColor, uSky, uGround, uPLPos, uPLColor; uniform float uDiff, uAmb, uKey, uFill, uPLI, uLampN, uLampShadow, uShadow, uFogNear, uFogFar, uMirror; uniform vec2 uRes;
    uniform vec4 uLampPos[8], uLampDir[8]; uniform vec3 uLampCol[8]; uniform sampler2D uShadowMap; uniform mat4 uShadowMat;
    varying vec2 vQ; varying vec4 vA, vC; varying vec3 vL[6]; varying float vZ, vFog, vSoft; vec3 cu[6]; vec2 cr;
    float lit(vec3 w){ if(uShadow < .01) return 1.; vec4 q = uShadowMat*vec4(w, 1.); if(q.w <= 0.) return 1.; vec3 p = q.xyz/q.w*.5 + .5; if(min(min(p.x, p.y), min(1. - p.x, 1. - p.y)) < 0. || p.z > 1.) return 1.; return mix(1., step(p.z - .002, texture2D(uShadowMap, p.xy).r), min(1., uShadow*1.15)); }
    void add(vec3 d, vec3 c){ d = mat3(viewMatrix)*d; d.xy = vec2(cr.x*d.x + cr.y*d.y, -cr.y*d.x + cr.x*d.y); if(iP.w < 0.) d.x = -d.x; vec3 p = max(d, 0.), n = max(-d, 0.);
      cu[0] += c*p.x; cu[1] += c*n.x; cu[2] += c*p.y; cu[3] += c*n.y; cu[4] += c*p.z; cu[5] += c*n.z*1.7; }                                   // smoke lights up when the light is behind it
    void main(){ float kind = iA.w, size = abs(iP.w); vec2 q = position.xy; vQ = q; vA = iA; vC = iC; vSoft = .25; cr = vec2(cos(iA.y), sin(iA.y)); for(int i=0;i<6;i++) cu[i] = vec3(0.); vec4 mv;
      if(kind < .5){ vec2 o = vec2(iP.w < 0. ? -q.x : q.x, q.y); mv = viewMatrix*vec4(iP.xyz, 1.); mv.xy += vec2(cr.x*o.x - cr.y*o.y, (cr.y*o.x + cr.x*o.y)*(1. - iV.x*abs(viewMatrix[1][1])))*size*.5; vSoft = size*.3; }
      else if(kind < 1.5){ vec3 fwd = iP.xyz - cameraPosition, up = normalize(vec3(0., 1., 0.) + mat3(1.)*vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1])*.35), side = normalize(cross(fwd, up)); float y = q.y*.5 + .5;   // a standing sheet of flame, bent over by the wind
        vec3 w = iP.xyz + side*q.x*.5*iP.w + up*y*iV.w + iV.xyz*y*y; mv = viewMatrix*vec4(w, 1.); vSoft = size*.12; }
      else if(kind < 2.5 || kind > 4.5){ vec4 a = viewMatrix*vec4(iP.xyz, 1.), b = viewMatrix*vec4(iP.xyz + iV.xyz, 1.); vec2 d = a.xy/a.z*b.z - b.xy; float l = length(d); d = l > 1e-5 ? d/l : vec2(0., 1.); d *= sign(-b.z)*1.;                // a streak from where it was to where it is
        float px = -a.z/(projectionMatrix[1][1]*uRes.y*.5), wd = max(size, px*1.1); vA.z *= min(1., size/wd*1.6); float k = q.y*.5 + .5; mv = mix(b, a, k); mv.xy += vec2(-d.y, d.x)*q.x*wd*.5 + d*q.y*wd*.5; vSoft = .05; }
      else if(kind < 3.5){ mv = viewMatrix*vec4(iP.xyz + vec3(q.x, 0., q.y)*size*.5, 1.); vSoft = iV.w; }
      else { mv = viewMatrix*vec4(iP.xyz, 1.); mv.xy += q*size*.5; vSoft = size*.12; }
      vZ = -mv.z; gl_Position = projectionMatrix*mv; vFog = smoothstep(uFogNear, uFogFar, vZ);
      if(kind < .5 || kind > 4.5){ vec3 w = iP.xyz; float r = size*.28;
        float s = uLampShadow < -.5 ? (lit(w)*2. + lit(w + vec3(r, 0., 0.)) + lit(w - vec3(r, 0., 0.)) + lit(w + vec3(0., r, 0.)) + lit(w + vec3(0., 0., r)))/6. : 1.;
        add(uLight, uSunColor*uDiff*uKey*s*.72);
        vec3 up = mat3(viewMatrix)*vec3(0., 1., 0.); up.xy = vec2(cr.x*up.x + cr.y*up.y, -cr.y*up.x + cr.x*up.y); if(iP.w < 0.) up.x = -up.x; float am = uAmb*uFill*.22;
        for(int i=0;i<3;i++){ cu[i*2] += mix(uGround, uSky, .5 + .5*up[i])*am; cu[i*2+1] += mix(uGround, uSky, .5 - .5*up[i])*am; }
        for(int i=0;i<8;i++){ if(float(i) >= uLampN) break; vec3 dl = uLampPos[i].xyz - w; float d2 = dot(dl, dl), d = sqrt(d2), win = pow(clamp(1. - pow(d/uLampPos[i].w, 4.), 0., 1.), 2.); vec3 L = dl/max(d, 1e-4);
          float cone = uLampDir[i].w < -1. ? 1. : smoothstep(uLampDir[i].w, uLampDir[i].w + .14, dot(-L, uLampDir[i].xyz)); add(L, uLampCol[i]*win*cone/(d2 + .6)*(abs(float(i) - uLampShadow) < .5 ? lit(w) : 1.)); }
        if(uPLI > 0.){ vec3 dl = uPLPos - w; float dd = dot(dl, dl); add(dl/sqrt(dd + .05), uPLColor*min(uPLI, 6.)/(1. + dd*.5)*.34); } }
      for(int i=0;i<6;i++) vL[i] = cu[i]; }`;
  const LIVE_FS = `uniform sampler2D tDepth, tPuffA, tPuffB, tFire; uniform vec2 uRes; uniform vec3 uFogColor; uniform float uGlowPass, uMirror, uTime; varying vec2 vQ; varying vec4 vA, vC; varying vec3 vL[6]; varying float vZ, vFog, vSoft;
    float dz(){ float d = texture2D(tDepth, gl_FragCoord.xy/uRes).r, n = .05, f = 260.; return 2.*n*f/(f + n - (d*2. - 1.)*(f - n)) - vZ; }
    vec3 heat(float t){ return vec3(pow(t, 1.25)*2.3, pow(max(t - .05, 0.), 2.)*.86, pow(max(t - .35, 0.), 2.2)*.62); }                          // colour of glowing soot: dull red → orange → yellow-white
    vec2 cell(vec2 q, float i, vec2 n, vec2 px){ vec2 c = vec2(mod(i, n.x), floor(i/n.x)); return (c + clamp(q, px, 1. - px))/n; }
    void main(){ float kind = vA.w, a, k; vec3 c = vec3(0.), e = vec3(0.); vec2 q = vQ*.5 + .5;
      float near = smoothstep(.15, .9, vZ);
      if(kind < .5){ float f = clamp(vA.x, 0., 1.)*${PF * PF - 1}., i = floor(f), m = f - i; vec2 n = vec2(${PF}.), px = vec2(${(.6 / PCELL).toFixed(5)}); vec2 u0 = cell(q, i, n, px), u1 = cell(q, min(i + 1., ${PF * PF - 1}.), n, px);
        vec4 A = mix(texture2D(tPuffA, u0), texture2D(tPuffA, u1), m); a = A.a*vA.z; if(a < .004) discard; a *= near*(uMirror > .5 ? 1. : clamp(dz()/vSoft, 0., 1.)); if(a < .004) discard;
        vec4 B = mix(texture2D(tPuffB, u0), texture2D(tPuffB, u1), m); vec3 l = vL[0]*A.r + vL[1]*A.g + vL[2]*A.b + vL[3]*B.r + vL[4]*B.g + vL[5]*B.b, all = (vL[0] + vL[1] + vL[2] + vL[3] + vL[4] + vL[5])*.06;
        c = vC.rgb*(l + all); if(vC.a > 0.){ float h = clamp(vC.a*1.6 - (1. - B.a)*1.35 - (1. - A.a)*.3 - .1, 0., 1.); e = heat(h)*1.5; c *= 1. - h*.8; } }
      else if(kind < 1.5){ float f = fract(vA.x)*${FN}., i = floor(f), m = f - i; vec2 n = vec2(${FX}., ${FY}.), px = vec2(${(.6 / FW).toFixed(5)}, ${(.6 / FH).toFixed(5)}); q.x += .02*sin(q.y*17. + vA.y*9. - uTime*9.)*q.y; if(vC.r < 0.) q.x = 1. - q.x;
        float t = mix(texture2D(tFire, cell(q, i, n, px)).r, texture2D(tFire, cell(q, mod(i + 1., ${FN}.), n, px)).r, m); t = max(0., t*1.08 - (1. - vC.a)*(.35 + q.y*.9)); if(t < .03) discard;
        k = near*(uMirror > .5 ? 1. : clamp(dz()/vSoft, 0., 1.))*vA.z; e = heat(min(t, 1.))*k*.8; a = smoothstep(.05, .6, t)*.5*k; gl_FragColor = uGlowPass > .5 ? vec4(e*.3, a) : vec4(e, a); return; }
      else if(kind < 2.5){ float d = length(vec2(vQ.x, max(abs(vQ.y) - .75, 0.)*4.)); k = smoothstep(1., .1, d)*(vA.x > .5 ? 1. : .35 + .65*q.y)*vA.z*near*(uMirror > .5 ? 1. : clamp(dz()/vSoft + .3, 0., 1.)); if(k < .004) discard;
        e = (vC.r < -.5 ? heat(vC.a)*2.2 : vC.rgb*(1. + vC.a*3.))*k; gl_FragColor = uGlowPass > .5 ? vec4(e*(vA.x > .5 ? .06 : .3), 0.) : vec4(e, min(1., k*.4)); return; }
      else if(kind < 3.5){ if(uGlowPass > .5 || uMirror > .5) discard; float r = length(vQ); k = exp(-r*r*2.6)*(1. - smoothstep(.75, 1., r))*vA.z*(1. - smoothstep(.06, .3, abs(dz()))); if(k < .004) discard; gl_FragColor = vec4(0., 0., 0., k*(1. - vFog)); return; }   // the shadow smoke leaves on the ground
      else if(kind < 4.5){ float r = length(vQ); k = max(exp(-r*r*7.) - .0009, 0.)*.55 + exp(-r*r*60.); k *= vA.z*near*(uMirror > .5 ? 1. : clamp(dz()/vSoft + .15, 0., 1.)); if(k < .003) discard; e = vC.rgb*k; gl_FragColor = vec4(uGlowPass > .5 ? e*.25 : e, 0.); return; }
      else { float d = length(vec2(vQ.x, max(abs(vQ.y) - .6, 0.)*2.5)); a = smoothstep(1., .55, d)*vA.z*near*(uMirror > .5 ? 1. : clamp(dz()/vSoft + .3, 0., 1.)); if(a < .01) discard; vec3 s = vL[0] + vL[1] + vL[2] + vL[3] + vL[4] + vL[5]; float g = 1. - abs(vQ.x + .25);
        c = vC.rgb*s*.3 + s*vC.a*pow(max(g, 0.), 6.)*.6; }                                                                                       // a lit drop or a grain of earth
      c = mix(c, uFogColor, vFog*.9); gl_FragColor = uGlowPass > .5 ? vec4(e*a*.3, a) : vec4((c + e)*a, a); }`;
  function liveMesh(cap) {
    if (LIVE.mesh) { LIVE.mesh.removeFromParent(); LIVE.mesh.geometry.dispose(); }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    LIVE.attr = ['iP', 'iA', 'iC', 'iV'].map(k => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); return a; }); LIVE.cap = cap;
    if (!LIVE.mat) { const B = puffBook(); LIVE.mat = new THREE.ShaderMaterial({ vertexShader: LIVE_VS, fragmentShader: LIVE_FS, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
      uniforms: { ...['uLight', 'uSunColor', 'uSky', 'uGround', 'uPLPos', 'uPLColor', 'uDiff', 'uAmb', 'uKey', 'uFill', 'uPLI', 'uLampN', 'uLampShadow', 'uShadow', 'uFogNear', 'uFogFar', 'uFogColor', 'uLampPos', 'uLampDir', 'uLampCol', 'uShadowMap', 'uShadowMat', 'uTime'].reduce((o, k) => (o[k] = U[k], o), {}),
        uRes: AIR.res, tDepth: AIR.depth, uGlowPass: GLOW.pass, uMirror: LIVE.mirror, tPuffA: { value: B.textures[0] }, tPuffB: { value: B.textures[1] }, tFire: { value: null } } }); }
    const m = new THREE.Mesh(g, LIVE.mat); m.frustumCulled = false; m.renderOrder = 5; m.layers.set(AIR_LAYER); m.layers.enable(MIRROR_LAYER); world.add(m); return (LIVE.mesh = m);
  }
  const BUF = { n: 0, d: new Float32Array(16 * 512), z: new Float32Array(512), id: [] };
  // one thing to draw: kind, centre, size (negative = mirrored), age 0..1, turn, opacity, colour, heat, extra vector
  function put(kind, x, y, z, size, age, rot, alpha, r, g, b, heat, ax = 0, ay = 0, az = 0, aw = 0) {
    if (alpha <= .003) return; const i = BUF.n++; if (i * 16 >= BUF.d.length) { const d = new Float32Array(BUF.d.length * 2); d.set(BUF.d); BUF.d = d; const q = new Float32Array(BUF.z.length * 2); q.set(BUF.z); BUF.z = q; }
    BUF.d.set([x, y, z, size, age, rot, alpha, kind, r, g, b, heat, ax, ay, az, aw], i * 16); if (kind === FLAME) LIVE.flames = true; if (kind === FLAME || kind === SPARK || kind === FLASH || heat > 0) LIVE.hot = true;
  }
  function puffAt(p, x, y, z, size, age, alpha, col, heat, floor, flat = 0) {   // flat: 0..1 squashes it towards the ground
    put(PUFF, x, y, z, p.flip ? -size : size, age, p.rot + p.turn * age, alpha, col.r, col.g, col.b, heat, flat);
    const L = U.uLight.value, h = y - floor; if (U.uLampShadow.value < 0 && L.y > .12 && h < 7 && U.uDiff.value > .1) put(SHADE, x - L.x / L.y * h, floor + .03, z - L.z / L.y * h, size * 1.35 + h * .25, 0, 0, Math.min(.5, alpha * .42 * U.uShadow.value * (1 - heat) * U.uDiff.value * 1.4) * (1 - h / 7), 0, 0, 0, 0);
  }
  // register an effect: make() builds its particles the first time it is drawn (wind and floor are known by then), draw(time) puts them
  function live(o, make, draw, real = false) { const L = { o, make, draw, real, parts: null, at: [0, 0, 0], floor: 0 }; LIVE.list.push(L); return L; }
  const _la = [0, 0, 0], _lb = [0, 0, 0], _lv = new THREE.Vector3();
  function updateLive(time, realT) {
    if (!LIVE.list.length) { if (LIVE.mesh) LIVE.mesh.visible = false; return; }
    BUF.n = 0; LIVE.hot = false;
    for (const L of LIVE.list) { const t = (L.real ? realT : time) - (L.o.t || 0); if (t < 0 || t > (L.end ?? 1e9)) continue;
      if (L.o.follow) { const r = L.o.follow; if (r.headPivot) { headTop(r, _lv); _lv.y -= (r.opts.height || 2.5) * .1; } else r.getWorldPosition(_lv); L.at = _lv.toArray(); } else L.at = L.o.at || [0, 0, 0];
      if (!L.parts) { const s = L.o.at || L.at, ground = L.o.floor ?? groundAt(s[0], s[2]); L.floor = L.o.follow ? -1e9 : Math.min(ground, s[1]); L.parts = L.make(L.o.follow ? -1e9 : L.floor - s[1]) || []; L.end = L.parts.reduce((m, p) => Math.max(m, p.b + p.life), 0) || 1e9; if (L.o.loop) L.end = 1e9; if (t > L.end) continue; }
      L.draw(t, L, time); }
    const n = BUF.n; if (!n) { if (LIVE.mesh) LIVE.mesh.visible = false; return; }
    if (!LIVE.mesh || LIVE.cap < n) liveMesh(Math.max(256, 2 ** Math.ceil(Math.log2(n))));
    if (LIVE.flames && !LIVE.mat.uniforms.tFire.value) LIVE.mat.uniforms.tFire.value = fireBook();
    camera.updateMatrixWorld(); const e = camera.matrixWorldInverse.elements, D = BUF.d, Z = BUF.z, id = BUF.id; id.length = n;
    for (let i = 0; i < n; i++) { const j = i * 16; Z[i] = D[j + 7] === SHADE ? -1e6 : e[2] * D[j] + e[6] * D[j + 1] + e[10] * D[j + 2] + e[14]; id[i] = i; } id.sort((a, b) => Z[a] - Z[b] || a - b);   // far things first
    for (let i = 0; i < n; i++) { const j = id[i] * 16; for (let k = 0; k < 4; k++) for (let c = 0; c < 4; c++) LIVE.attr[k].array[i * 4 + c] = D[j + k * 4 + c]; }
    LIVE.attr.forEach(a => { a.clearUpdateRanges(); a.addUpdateRange(0, n * 4); a.needsUpdate = true; }); LIVE.mesh.geometry.instanceCount = n; LIVE.mesh.visible = true;
    if (LIVE.hot) LIVE.mesh.layers.enable(GLOW_LAYER); else LIVE.mesh.layers.disable(GLOW_LAYER);
  }
  const col3 = (c, d) => new THREE.Color(c || d), sm = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
  const fxRand = o => { const R = seeded(1000 + LIVE.list.length * 97 + (o.seed || 0)); for (let i = 0; i < 3; i++) R(); const f = (a, b) => a + (b - a) * R(); f.dir = (up = 0) => { const z = f(up, 1), a = f(0, 6.283), r = Math.sqrt(1 - z * z); return [r * Math.cos(a), z, r * Math.sin(a)]; }; return f; };
  const loose = (q, p) => Object.assign(p, { rot: q(0, 6.283), turn: q(-.7, .7), flip: q(0, 1) < .5 });

  // cloud of puffs: o + { n, birth(i), life, p(i), v(i), size: [from, to], alpha, color, heat(age, p), … } — the base of smoke, dust, steam, wakes
  // a small cloud moves fast for its size (speed goes with √scale): below scale 1 its puffs are slowed a little and swollen by as much, so they still melt into one another instead of flying apart as balls
  function cloud(o, c) {
    const e = o.s < 1 ? o.s ** .25 : 1, S = o.s / e, slow = v => e < 1 ? v.map(x => x * e) : v;
    const q = fxRand(o), col = col3(c.color, '#8a8783'), colB = col3(c.colorB || c.color, '#8a8783'), _c = new THREE.Color();
    return live(o, floor => [...Array(Math.max(1, Math.round(c.n)))].map((_, i) => { const life = q(...c.life), b = c.birth ? c.birth(i, q) : 0, p = c.p(i, q), size = q(.75, 1.25);
        return loose(q, { b, life, size, k: q(.7, 1.2), cool: c.cool ? q(...c.cool) : 1, path: fly({ p, v: slow(c.v(i, q, p)), t0: (o.t || 0) + b, life, drag: c.drag, grav: c.grav && c.grav * e, lift: c.lift && (a => c.lift(a) * e), wind: (c.wind ?? 1) * e, swirl: (c.swirl || 0) * e, scale: c.scale, floor: floor + c.size[0] * S * .22, slide: .9 }) }); }),
      (t, L) => { for (const p of L.parts) { const a = (t - p.b) / p.life; if (a < 0 || a >= 1) continue; along(p.path, t - p.b, _la); const g = 1 - (1 - a) ** (c.swell || 2.2), h = c.heat ? c.heat(a, p) : 0;
          const al = c.alpha * p.k * sm(0, c.fadeIn ?? .1, a) * (1 - sm(c.hold ?? .3, 1, a)); puffAt(p, L.at[0] + _la[0], L.at[1] + _la[1], L.at[2] + _la[2], (c.size[0] + (c.size[1] - c.size[0]) * g) * p.size * S, Math.min(1, (c.age0 || 0) + a * (1 - (c.age0 || 0))), Math.min(1, al), _c.copy(col).lerp(colB, a), h, L.floor, c.flat); } });
  }
  // hot specks with real weight: they arc, slow down, skip off the ground, cool from white to red and go out
  function specks(o, c) {
    const q = fxRand(o), tint = c.color ? col3(c.color) : null;
    return live(o, floor => { const out = []; for (let i = 0; i < Math.round(c.n); i++) { const life = q(...c.life) * (q(0, 1) < .2 ? 1.5 : 1), b = c.birth ? c.birth(i, q) : q(0, .03), path = fly({ p: c.p ? c.p(i, q) : [0, 0, 0], v: c.v(i, q), t0: (o.t || 0) + b, life, grav: c.grav ?? -9.8, drag: q(...(c.drag || [.5, 1.8])), wind: c.wind ?? .4, swirl: c.swirl || 0, scale: 1.6, floor, bounce: .38, slide: .7, rate: c.rate || 60 });
          out.push({ b, life, path, size: q(...c.size), hot: q(.75, 1), f: q(20, 60), ph: q(0, 6.28) });
          if (c.fork && q(0, 1) < c.fork) { const e = along(path, life, [0, 0, 0]); for (let j = 0; j < 4; j++) { const l = q(.1, .22); out.push({ b: b + life * .985, life: l, path: fly({ p: e.slice(), v: q.dir(-.6).map(v => v * q(1.2, 3)), t0: 0, life: l, grav: -9.8, drag: 3, floor, bounce: .3, rate: 60 }), size: c.size[0], hot: 1, f: 0, ph: 0 }); } } }   // some burst at the end, like burning steel
        return out; },
      (t, L) => { for (const p of L.parts) { const a = (t - p.b) / p.life; if (a < 0 || a >= 1) continue; along(p.path, t - p.b, _la); along(p.path, Math.max(0, t - p.b - (c.trail ?? .024)), _lb);
          const cool = p.hot * (1 - a) ** .7, al = (c.alpha ?? 1) * (p.f ? .82 + .18 * Math.sin(t * p.f + p.ph) : 1) * Math.min(1, (1 - a) * 4), v = [_lb[0] - _la[0], _lb[1] - _la[1], _lb[2] - _la[2]];
          put(SPARK, L.at[0] + _la[0], L.at[1] + _la[1], L.at[2] + _la[2], p.size, 0, 0, al, ...(tint ? [tint.r, tint.g, tint.b] : [-1, 0, 0]), tint ? cool : .25 + cool * .75, ...v, 0); } });
  }
  // cold specks: earth, grit, water; lit by the scene
  function grains(o, c) {
    const q = fxRand(o), col = col3(c.color, '#5d4c39');
    return live(o, floor => [...Array(Math.round(c.n))].map((_, i) => { const life = q(...c.life), b = c.birth ? c.birth(i, q) : 0; return { b, life, size: q(...c.size), k: q(.6, 1.25), path: fly({ p: c.p ? c.p(i, q) : [0, 0, 0], v: c.v(i, q), t0: (o.t || 0) + b, life, grav: -9.8, drag: c.drag ?? .4, wind: .2, floor, bounce: c.bounce ?? .2, slide: .5, rate: 60 }) }; }),
      (t, L) => { for (const p of L.parts) { const a = (t - p.b) / p.life; if (a < 0 || a >= 1) continue; along(p.path, t - p.b, _la); along(p.path, Math.max(0, t - p.b - .009), _lb);
          put(DROP, L.at[0] + _la[0], L.at[1] + _la[1], L.at[2] + _la[2], p.size, 0, 0, Math.min(1, (1 - a) * 5), col.r * p.k, col.g * p.k, col.b * p.k, 0, _lb[0] - _la[0], _lb[1] - _la[1], _lb[2] - _la[2], c.shine || 0); } });
  }
  const flash = (o, size, dur, color, power, real) => { const c = col3(color); return live({ ...o }, () => [{ b: 0, life: dur }], (t, L) => { const k = (1 - t / dur) ** 2; put(FLASH, ...L.at, size * (.75 + .5 * (1 - k)), 0, 0, k, c.r * power, c.g * power, c.b * power, 0); }, real); };
  // a lightning channel: one jagged path that every stroke runs down again, forks that only the first stroke fills; it lights up, dies and flickers back
  function strike(o, from, to, c) {
    const segs = [], q = fxRand({ seed: 83 + (o.seed || 0) }), jag = (a, b, depth, amp, w) => { let P = [a, b]; for (let d = 0; d < depth; d++) { const N = []; for (let i = 0; i < P.length - 1; i++) { const l = P[i].distanceTo(P[i + 1]) * amp, m = P[i].clone().lerp(P[i + 1], q(.42, .58)); m.x += q(-l, l); m.y += q(-l, l) * .35; m.z += q(-l, l); N.push(P[i], m); } N.push(b); P = N; }
      for (let i = 0; i < P.length - 1; i++) segs.push([P[i], P[i + 1], w * (1 - .55 * (w < 1 ? i / P.length : 0)), w < 1]); return P; };
    const len = from.distanceTo(to), depth = Math.max(5, Math.min(9, Math.ceil(Math.log2(len / .07)))), main = jag(from, to, depth, .15 * c.jag, 1);
    for (let i = 0; i < c.branches; i++) { const s = main[Math.floor(q(.15, .8) * main.length)], d = to.clone().sub(from).multiplyScalar(q(.12, .3)), e = s.clone().add(d).add(new THREE.Vector3(q(-1, 1), q(-.2, .3), q(-1, 1)).multiplyScalar(d.length() * .8)); const b = jag(s, e, depth - 2, .24 * c.jag, .45); if (q(0, 1) < .6) { const s2 = b[Math.floor(b.length * q(.3, .7))]; jag(s2, s2.clone().add(d.multiplyScalar(.4)).add(new THREE.Vector3(q(-.5, .5), 0, q(-.5, .5))), depth - 3, .24 * c.jag, .22); } }
    const col = col3(c.color), dur = c.strikes * c.gap + .16;
    return live({ ...o, at: [0, 0, 0], follow: null }, () => [{ b: 0, life: dur }], t => { const i = Math.min(c.strikes - 1, Math.floor(t / c.gap)), k = Math.exp(-(t - i * c.gap) * 26) * [1, .7, .85, .6][i % 4]; if (k < .02) return; const g = Math.min(1, k * 1.6);
      for (const [a, b, w, fork] of segs) { if (fork && i) continue; put(SPARK, a.x, a.y, a.z, .04 * o.s * w, 1, 0, g, .55 + col.r * .45, .55 + col.g * .45, .55 + col.b * .45, 1.4, b.x - a.x, b.y - a.y, b.z - a.z); }
      for (let j = 0; j < main.length - 1; j += Math.max(1, main.length >> 5)) put(FLASH, main[j].x, main[j].y, main[j].z, 1.1 * o.s, 0, 0, g * .035, col.r, col.g, col.b, 0); });
  }
  const S3v = (v, k) => v.map(x => x * k), ringAt = (q, r) => { const a = q(0, 6.283); return [Math.cos(a) * r, 0, Math.sin(a) * r]; };

  // ---- the presets kit.vfx() calls; o.s = scale, o.k = amount ----
  Object.assign(VFX, {
    // smoke: leaves the source dense and quick, slows, swells, leans with the wind and frays away
    smoke: o => cloud(o, { n: 15 * o.dur * o.k + 2, birth: (i, q) => (i + q(0, 1)) / (15 * o.dur * o.k + 2) * o.dur, life: [2.4 + .5 * o.s, 3.4 + o.s], p: (i, q) => [q(-.13, .13) * o.s, q(.05, .15) * o.s, q(-.13, .13) * o.s], v: (i, q) => [q(-.2, .2), q(1, 1.6) * Math.sqrt(o.s), q(-.2, .2)],
      drag: 1.5, lift: a => 1.35 * Math.sqrt(o.s) * (1 - a * .75), wind: .8, swirl: .3 * Math.sqrt(o.s), scale: 1.5 / o.s, age0: .16, size: [.3, 1.75], alpha: o.alpha ?? .42, color: o.color || '#75726d', colorB: o.color || '#a3a09b', fadeIn: .06, hold: .18 }),
    // dust: a thin low skirt that runs out from the edge of the contact, rolls up at its front, hangs and settles; grit jumps with it. at = the surface that was hit; radius = the foot of the thing that landed
    dust: o => { const s = o.s, r0 = o.radius ?? .16 * s, col = o.color || '#a8957a', v0 = Math.sqrt(s);
      cloud({ ...o, floor: (o.at || [0, 0, 0])[1], seed: 3 }, { n: 84 * o.k, life: [1.2 + .5 * v0, 2.2 + 1 * v0], birth: (i, q) => q(0, .05), p: (i, q) => { const p = ringAt(q, r0 * q(.8, 1.1)); p[1] = .02 * s; return p; }, v: (i, q, p) => { const l = Math.hypot(p[0], p[2]) || 1, v = q(1.1, 4.6) * v0; return [p[0] / l * v, q(.1, .95) * v0, p[2] / l * v]; },
        drag: 4.2, lift: a => .16 * (1 - a * 2.4), wind: .7, swirl: .1 * v0, scale: 1.8 / s, size: [.2, 1.1], alpha: .1, color: col, colorB: col, fadeIn: .05, hold: .1, swell: 3, age0: .42, flat: .42 });
      return grains({ ...o, floor: (o.at || [0, 0, 0])[1], seed: 5 }, { n: 34 * o.k, life: [.5, 1.3], p: (i, q) => ringAt(q, r0), v: (i, q) => { const d = q.dir(.25); return S3v(d, q(.8, 3) * v0); }, size: [.006 * v0, .018 * v0], color: new THREE.Color(col).multiplyScalar(.55), drag: .8 }); },
    // sparks: white-hot steel; streaks follow the real arc, skip off the ground, cool to red, some burst at the end
    sparks: o => { light({ t: o.t, dur: .3, at: o.at || [0, 0, 0], color: o.color || '#ffc070', intensity: 2.5 * o.s });
      return specks({ ...o, seed: 1 }, { n: 85 * o.k, life: [.35, 1.1], v: (i, q) => S3v(q.dir(.02), q(1.5, 9.5) * q(.5, 1) * o.s), drag: [.7, 2.6], size: [.007 * Math.sqrt(o.s), .016 * Math.sqrt(o.s)], color: o.color, fork: .12 }); },
    // fire: sheets of simulated flame that catch one after another, lick, tear and lean with the wind; embers, thin smoke and moving light belong to it
    // spread: metres the fire grows outwards from `at` while it burns · smoke: 0 for none
    fire: o => { const s = o.s, at = o.at || [0, 0, 0], q = fxRand({ seed: 41 }), R0 = .2 * s, grow = o.spread || 0, n = Math.max(3, Math.round((5 + grow * grow * 9) * o.k)), out = .8, catchT = .7;
      const cards = [...Array(n)].map((_, i) => { const r = i < 4 ? R0 * Math.sqrt(i / 4) : (R0 + grow) * Math.sqrt(i / n), a = i * 2.4 + .6, k = i < 1 ? 1.1 : q(.5, .95); return { b: grow && i >= 4 ? r / (R0 + grow) * o.dur * .55 : q(0, .25), life: 1, x: Math.cos(a) * r, z: Math.sin(a) * r, w: s * 1.3 * k, h: s * 2.05 * k * q(.85, 1.15), ph: q(0, 1), sp: q(.44, .56), f: q(1.1, 2.3), g: q(0, 6.28), flip: q(0, 1) < .5 ? -1 : 1 }; });
      const flick = t => .8 + .13 * Math.sin(t * 11.3) * Math.sin(t * 4.7 + 1) + .1 * Math.sin(t * 23.1 + 2) * Math.sin(t * 7.9), life = t => sm(0, .6, t) * (1 - sm(o.dur, o.dur + out, t));   // not a sine: two beating pairs never repeat within a shot
      light({ t: o.t, dur: o.dur + out, at: [at[0], at[1] + .7 * s, at[2]], follow: o.follow, color: '#ff7a2a', intensity: 3.4 * s, curve: t => flick(t) * life(t), sway: .1 * s });
      heatHaze({ t: o.t, dur: o.dur + out, at, follow: o.follow, w: .55 * s + grow, h: 2.6 * s, k: life });
      specks({ ...o, seed: 43 }, { n: 9 * o.dur * o.k * Math.max(1, s), birth: (i, q2) => .3 + q2(0, 1) * o.dur, life: [.9, 2.4], p: (i, q2) => { const p = ringAt(q2, (R0 + grow * .6) * Math.sqrt(q2(0, 1))); p[1] = q2(.2, .7) * s; return p; }, v: (i, q2) => [q2(-.4, .4), q2(1.4, 3) * Math.sqrt(s), q2(-.4, .4)], grav: 1.1, drag: [1, 2], wind: 1, swirl: .9 * Math.min(1, Math.sqrt(s)), size: [.006 * Math.min(1, Math.sqrt(s)), .015 * Math.min(1, Math.sqrt(s))], trail: .012, rate: 30 });
      if (o.smoke !== 0) VFX.smoke({ ...o, t: o.t + .35, at: [at[0], at[1] + 1.05 * s, at[2]], s: s * .62, k: .55 * (o.smoke ?? 1), dur: o.dur, color: '#4a4541', alpha: .26 });
      return live({ ...o }, () => { cards.end = o.dur + out; cards.push({ b: 0, life: o.dur + out, end: 1 }); return cards; }, (t, L, clip) => { const W = env.wind * gustAt(clip), L0 = L.at;
        const base = sm(0, .7, t) * (1 - sm(o.dur - .1, o.dur + out, t)); put(FLASH, L0[0], L0[1] + .16 * s, L0[2], (1.5 + grow) * s, 0, 0, base * flick(clip) * .3, 1.4, .36, .05, 0);
        for (const c of cards) { if (c.end || t < c.b) continue; const h = sm(0, catchT, t - c.b) * (1 - sm(o.dur - .15 + c.ph * .3, o.dur + out, t)); if (h <= .01) continue; const beat = 1 + .16 * Math.sin(clip * c.f * 2.9 + c.g) + .09 * Math.sin(clip * c.f * 7.3 + c.g * 2);
          put(FLAME, L0[0] + c.x, L0[1] - .03 * s, L0[2] + c.z, c.w * (.75 + .25 * h), clip * c.sp + c.ph, c.g, .82, c.flip, 0, 0, .25 + .75 * h, (W * .42 + .12 * Math.sin(clip * c.f + c.g)) * c.h, 0, W * .15 * c.h, c.h * beat * (.55 + .45 * h)); } }); },
    // blast: flash → a ball of fire that shoves outwards, turns over and burns out into its own smoke → burning bits trailing smoke → a skirt of dust; the smoke then drifts off
    explosion: o => { const s = o.s, at = o.at || [0, 1, 0], ground = [at[0], o.floor ?? Math.max(0, Math.min(at[1], groundAt(at[0], at[2]))), at[2]], r = Math.sqrt(s);
      light({ t: o.t, dur: .22, at, color: '#ffe2b0', intensity: 14 * s }); light({ t: o.t, dur: 1.3, at: [at[0], at[1] + .6 * s, at[2]], color: '#ff6a20', intensity: 9 * s, curve: t => (1 - t / 1.3) ** 1.6 * (.85 + .15 * Math.sin(t * 31)) });
      shockwave({ t: o.t, at: ground, size: 1.4 * s, power: 1.5 }); flash({ ...o, at, follow: null }, 7 * s, .1, '#ffd9a0', 2.6);
      const fireball = (n, sp, size, seed, cool, life) => cloud({ ...o, at, seed }, { n: n * o.k, life, birth: (i, q) => q(0, .035), p: (i, q) => S3v(q.dir(-.5), .12 * s), v: (i, q) => S3v(q.dir(-.25), q(...sp) * r), drag: 4.6, lift: a => 6.2 * r * Math.max(0, 1 - a * 3.2) + .5, wind: .8, swirl: .35 * r, scale: 1 / s, size, alpha: .95, color: o.color || '#2b2723', colorB: o.color || '#5f5851', fadeIn: .015, hold: .16, swell: 3.4, age0: .06, cool, heat: (a, p) => { const x = a * p.life / p.cool; return x >= 1 ? 0 : (1 - x) ** 1.15; } });
      fireball(20, [2, 9], [.65, 2], 11, [.5, 1.15], [1.7, 3]); fireball(12, [1, 4], [.8, 2.4], 13, [.8, 1.6], [2.4, 3.8]);
      const q = fxRand({ seed: 61 }), arms = [...Array(Math.round(6 * Math.min(1.6, o.k)))].map(() => { const d = q.dir(.3); return fly({ p: [0, 0, 0], v: S3v(d, q(6.5, 11) * r * Math.min(1, r)), t0: 0, life: 1.4, grav: -9.8, drag: .7, wind: 0, floor: ground[1] - at[1], bounce: .2, rate: 60 }); }), per = 13;
      cloud({ ...o, at, seed: 63 }, { n: arms.length * per, life: [.7, 1.5], birth: i => .03 + (i % per) / per * .85, p: i => along(arms[i / per | 0], .03 + (i % per) / per * .85, [0, 0, 0]).slice(), v: (i, q2) => [q2(-.3, .3), q2(0, .4), q2(-.3, .3)], drag: 2, lift: () => .4, wind: .8, swirl: .15, size: [.14, .5], alpha: .5, color: '#3c3732', colorB: '#8a847d', heat: (a, p) => Math.max(0, .95 - p.b * .7) * Math.max(0, 1 - a * 4.5), hold: .1, fadeIn: .02 });
      VFX.sparks({ ...o, at, k: o.k * 1.5, s: s * 1.1, color: undefined });
      grains({ ...o, at, seed: 65 }, { n: 70 * o.k, life: [.9, 1.8], v: (i, q2) => S3v(q2.dir(.15), q2(3, 10) * r), size: [.007 * r, .022 * r], color: '#2c2621', drag: .5 });
      return VFX.dust({ ...o, at: ground, s: s * 1.7, k: o.k * 1.1, radius: .5 * s, color: o.dustColor }); },
    // steam from a hot head or a pipe: two short jets that turn to nothing
    steam: o => { [-1, 1].forEach(sd => cloud({ ...o, seed: sd + 2, at: o.at && [o.at[0] + sd * .12 * o.s, o.at[1], o.at[2]] }, { n: 24 * o.dur * o.k, birth: (i, q) => (i + q(0, 1)) / (24 * o.dur * o.k) * o.dur, life: [.55, .95], p: () => [sd * (o.follow ? .14 : 0), 0, 0], v: (i, q) => [sd * q(1, 1.7) * o.s, q(.7, 1.2) * o.s, q(-.15, .15)], drag: 3, lift: () => 1.6 * Math.min(1, Math.sqrt(o.s)), wind: .8, swirl: .35 * Math.min(1, Math.sqrt(o.s)), scale: 3 / Math.min(1, o.s), age0: .3, flat: 0, size: [.06, .5], alpha: .2, color: o.color || '#f2f4f6', fadeIn: .08, hold: .12 })); return true; },
    // spray: a jet that breaks into drops along `dir`, a fine mist around it and splashes where it falls
    spray: o => { const d = new THREE.Vector3(...(o.dir || [0, 1, 0])).normalize(), s = o.s, col = o.color || '#16120e', aim = (q, w, a, b) => { const v = d.clone().add(new THREE.Vector3(q(-w, w), q(-w, w), q(-w, w))).normalize().multiplyScalar(q(a, b) * Math.sqrt(s)); return [v.x, v.y, v.z]; }, n = 420 * o.dur * o.k;
      cloud({ ...o, seed: 7 }, { n: 20 * o.dur * o.k, birth: (i, q) => (i + q(0, 1)) / (20 * o.dur * o.k) * o.dur, life: [.5, 1], p: () => [0, 0, 0], v: (i, q) => aim(q, .12, 4, 6.5), drag: 2.2, grav: -3, wind: .8, size: [.1, .7], alpha: .13, color: new THREE.Color(col).lerp(new THREE.Color('#dfe7ea'), .45), fadeIn: .1, hold: .1 });
      return grains({ ...o, seed: 9 }, { n, birth: (i, q) => (i + q(0, 1)) / n * o.dur, life: [.8, 1.5], v: (i, q) => aim(q, .09, 5.2, 7.4), size: [.008 * Math.sqrt(s), .026 * Math.sqrt(s)], color: col, shine: 1.4, drag: .35, bounce: .16 }); },
    // ground mist or blown dust that slides past the camera for the whole clip
    wisps: o => { const n = Math.round(44 * o.k), q = fxRand({ seed: 21 }), col = col3(o.color, '#d9b88f'), P = [...Array(n)].map(() => loose(q, { b: 0, life: 1, L: q(5, 8), ph: q(0, 1), x: q(0, 24), z: q(0, 24), y: q(.1, .5), v: q(.7, 1.5), s: q(2, 3.8) }));
      return live({ ...o, loop: 1 }, () => P, (t, L, clip) => { const c = camera.position, W = .5 + env.wind; for (const p of P) { const T = clip / p.L + p.ph, a = T - Math.floor(T), i = Math.floor(T), wrap = (v, m) => m + ((v - m + 12) % 24 + 24) % 24 - 12, x = wrap(p.x + i * 11.3 + a * p.L * p.v * W, c.x), z = wrap(p.z + i * 7.9 + a * p.L * p.v * W * .35, c.z), d = Math.hypot(x - c.x, z - c.z);
        puffAt(p, x, p.y + a * .3, z, p.s * (.7 + a), a, .34 * Math.sin(a * 3.1416) * sm(1, 3, d) * sm(12, 9, d), col, 0, 0, .5); } }); },
    // rain, snow, drifting dust and fireflies are the realistic kit.air ones, wherever they are asked for
    rain: o => airFx(weather('rain', { k: o.k, color: o.color })), snowfall: o => airFx(weather('snow', { k: o.k, color: o.color })), motes: o => airFx(weather('dust', { k: o.k * 1.4, color: o.color })),
    fireflies: o => airFx(...[...Array(9)].map((_, i) => fireflies({ at: [(o.at || [0, 0, 0])[0] + (i % 2 ? -1 : 1) * (1.6 + i * 7 % 5), .2, (o.at || [0, 0, 0])[2] - 14 + i * 3.4], radius: 3, count: Math.round(8 * o.k), seed: 61 + i, color: o.color }))),
    // leaves let go somewhere above the camera's surroundings, rock and slide down on the wind, turn over, land and lie still
    leaves: o => { const cs = o.colors || ['#6d8a3a', '#9a9440', '#b97f2f', '#a5522a'], w = Math.max(.35, env.wind); return airFx(...cs.map((c, i) => petals({ kind: 'leaf', geo: leafGeo({ size: .125 * o.s, seed: 5 + i }), area: [-8, -8, 8, 8], wrap: 16, height: 4.6, count: Math.round(130 * o.k), wind: [1.15 * w, .4 * w], fall: .75, life: 11, color: c, thinColor: c, seed: 31 + i, floor: o.floor ?? .02 }))); },
    // confetti: curled slips of paper and foil; thrown up, they stall, flutter and come to rest
    confetti: o => { const cs = (o.colors || ['#e0405c', '#f0bd2e', '#2fa9bb', '#5fbf73', '#8a5fe0', '#f4f1ea']).map(c => new THREE.Color(c)), q = fxRand({ seed: 71 }), n = Math.round(150 * o.k), s = o.s;
      const g = new THREE.PlaneGeometry(.034 * s, .062 * s, 2, 6), P = g.attributes.position; for (let i = 0; i < P.count; i++) P.setZ(i, Math.cos(P.getY(i) / (.031 * s) * 1.25) * .014 * s + P.getX(i) * .25); g.computeVertexNormals();
      const im = new THREE.InstancedMesh(g, mat('#ffffff', null, { side: THREE.DoubleSide, thin: .35, gloss: .25 }), n); im.frustumCulled = false; im.visible = false; world.add(im); for (let i = 0; i < n; i++) im.setColorAt(i, cs[Math.floor(q(0, cs.length))]);
      const m4 = new THREE.Matrix4(), e = new THREE.Euler(), qt = new THREE.Quaternion(), ps = new THREE.Vector3(), sc = new THREE.Vector3();
      const L = live(o, floor => [...Array(n)].map(() => { const life = q(4.5, 7), v = S3v(q.dir(.5), q(3.5, 8.5) * Math.sqrt(s)), path = fly({ p: [0, 0, 0], v, t0: o.t || 0, life, grav: -5.5, drag: q(2.4, 3.6), wind: .8, swirl: .55, scale: 1.4, floor: floor + .012, bounce: 0, slide: .2 }); let land = life; for (let i = 0; i < path.n; i++) if (path.P[i * 3 + 1] <= floor + .013 && i > 4) { land = i * path.dt; break; }
          return { b: q(0, .04), life, path, land, a: q(0, 6.28), sp: q(5, 11), sq: q(-3, 3), k: q(.8, 1.3) }; }),
        (t, L) => { im.visible = true; L.parts.forEach((p, i) => { const a = Math.max(0, Math.min(p.life, t - p.b)), f = Math.min(a, p.land), rest = sm(p.land - .25, p.land, a); along(p.path, a, _la); ps.set(L.at[0] + _la[0], L.at[1] + _la[1], L.at[2] + _la[2]);
          e.set((f * p.sp + p.a) * (1 - rest) + (Math.round((f * p.sp + p.a) / Math.PI) * Math.PI + Math.PI / 2) * rest, p.a + f * p.sq, Math.sin(f * p.sp * .5 + p.a) * .6 * (1 - rest)); im.setMatrixAt(i, m4.compose(ps, qt.setFromEuler(e), sc.setScalar(t < p.b || t > p.b + p.life ? 0 : p.k * sm(p.life, p.life - .5, a)))); }); im.instanceMatrix.needsUpdate = true; });
      L.solid = im; return L; }
  });
  const airFx = (...objs) => { const G = objs.length === 1 ? objs[0] : new THREE.Group(); if (objs.length > 1) { objs.forEach(o => G.add(o)); world.add(G); } return { obj: G, removeFromParent: () => G.removeFromParent() }; };
  // a pointed leaf, folded along its rib and curling as it dries
  function leafGeo({ size = .1, seed = 1 } = {}) {
    const P = [], T = [], I = [], nu = 4, nv = 8, R = seeded(seed * 71 + 3), curl = .5 + R() * .7, bend = (R() - .5) * .3;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const v = j / nv, u = i / nu * 2 - 1, wid = Math.pow(Math.sin(Math.PI * Math.pow(v, .82)), .85) * .27 * (1 + .1 * Math.sin(j * 2.1 + i)), x = u * wid + bend * v * v; P.push(x * size, (v - .5) * size, (Math.abs(u) * wid * .5 + (v - .45) ** 2 * curl) * size); const k = u ? .82 + .18 * Math.abs(u) : .62; T.push(k * 1.05, k, k * .9); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; I.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aTint', new THREE.Float32BufferAttribute(T, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(P.length / 3 * 2), 2)); g.setIndex(I); g.computeVertexNormals(); return g;
  }
  // hot air above a fire bends what is behind it: { t, dur, at, w, h, k(time) } (the post pass reads the strongest one)
  const hazes = []; function heatHaze(o) { hazes.push(o); }
  // broken stone for debris: a lump cut by a few planes, its corners worn round
  const shards = []; function shard(i) {
    i %= 6; if (shards[i]) return shards[i]; const g = new THREE.SphereGeometry(1, 16, 12), P = g.attributes.position, R = seeded(i * 37 + 11), v = new THREE.Vector3(), cuts = [...Array(9)].map(() => { const z = R() * 2 - 1, a = R() * 6.283, r = Math.sqrt(1 - z * z); return [new THREE.Vector3(r * Math.cos(a), z, r * Math.sin(a)), .5 + R() * .4]; });
    for (let k = 0; k < P.count; k++) { v.fromBufferAttribute(P, k).normalize(); let s = 0; for (const [n, d] of cuts) { const c = v.dot(n); if (c > .05) s += (c / d) ** 14; } const r = Math.min(1.15, s ? s ** (-1 / 14) : 1.15) * (1 + (noise3(v.x * 4 + i, v.y * 4, v.z * 4) - .5) * .12); P.setXYZ(k, v.x * r, v.y * r * .8, v.z * r * .95); }
    g.computeVertexNormals(); return (shards[i] = g);
  }
  // ================= end of the living effects =================
