// ============================================================================
// vibe-kit — code-only low-poly 3D for story clips.  createKit(THREE, renderer)
// Pages put the line  /*@KIT*/  inside their module script; scripts/build.py
// pastes this file there. Everything below is deterministic (seeded rnd).
// ============================================================================
function createKit(THREE, renderer) {
  // ---------------- styles ----------------
  // shadow: strength 0..1 · pcf: soft-shadow radius in taps (0 hard) · spec: highlight · smoothN: smooth normals · key/fill: sun/ambient gain
  // rim: back/edge light on characters (default .35; 0 off) — gives round bodies a lit outline so they read as 3D
  // grading (post): filmic · sat · contrast · vig(nette) · grain · bw · shTint/hiTint (colour of shadows / highlights) · ao · bloom
  const STYLES = {
    ps1:     { label: 'PS1',     lowRes: 240, smooth: 0, snap: 1, affine: 1, dither: 1, bands: 0, outline: 0, poseFps: 15, fog: [18, 75],  shadow: .5,  pcf: 0 },
    n64:     { label: 'N64',     lowRes: 240, smooth: 1, snap: 0, affine: 0, dither: 0, bands: 0, outline: 0, poseFps: 20, fog: [10, 50],  shadow: .45, pcf: 1 },
    gameboy: { label: 'GAMEBOY', lowRes: 160, smooth: 0, snap: 1, affine: 0, dither: 1, bands: 4, outline: 0, poseFps: 10, fog: [18, 75],  shadow: .5,  pcf: 0, post: 1, rim: 0 },
    vhs:     { label: 'VHS',     lowRes: 360, smooth: 1, snap: 0, affine: 0, dither: 0, bands: 0, outline: 0, poseFps: 0,  fog: [25, 100], shadow: .5,  pcf: 1, post: 2 },
    toon:    { label: 'TOON',    lowRes: 0,   smooth: 1, snap: 0, affine: 0, dither: 0, bands: 3, outline: 1, poseFps: 12, fog: [30, 110], shadow: .55, pcf: 0 },
    anime:   { label: 'ANIME',   lowRes: 0,   smooth: 1, snap: 0, affine: 0, dither: 0, bands: 2, outline: 1, poseFps: 12, fog: [40, 150], shadow: .6,  pcf: 0, smoothN: 1,
               sat: 1.25, contrast: 1.05, shTint: [.82, .9, 1.15], bloom: .3, fill: 1.1 },
    clean:   { label: 'CLEAN',   lowRes: 0,   smooth: 1, snap: 0, affine: 0, dither: 0, bands: 0, outline: 0, poseFps: 0,  fog: [30, 110], shadow: .6,  pcf: 1, spread: 1, spec: .15, ao: .35, crispTex: 1, dof: .35 },
    soft:    { label: 'SOFT 3D', lowRes: 0,   smooth: 1, snap: 0, affine: 0, dither: 0, bands: 0, outline: 0, poseFps: 0,  fog: [60, 220], shadow: .72, pcf: 1, spread: 1.2, spec: .1, ao: .45, crispTex: 1,
               bloom: .12, filmic: 1, contrast: 1.08, sat: 1.08, vig: .2, shTint: [.93, .98, 1.07], hiTint: [1.05, 1, .93], key: 1.15, dof: .6 },
    pastel:  { label: 'PASTEL',  lowRes: 0,   smooth: 1, snap: 0, affine: 0, dither: 0, bands: 0, outline: 0, poseFps: 0,  fog: [30, 120], shadow: .35, pcf: 2, spread: 3, ao: .4, smoothN: 1,
               key: .8, fill: 1.35, sat: .72, contrast: .85, shTint: [1.03, .97, 1.08], hiTint: [1.04, 1, 1.02], dof: .5 },
    clay:    { label: 'CLAY',    lowRes: 0,   smooth: 1, snap: 0, affine: 0, dither: 0, bands: 0, outline: 0, poseFps: 12, fog: [35, 140], shadow: .6,  pcf: 2, spread: 3, spec: .08, ao: 1, smoothN: 1,
               sat: .95, contrast: 1.08, grain: .05, vig: .25, hiTint: [1.06, 1, .92], dof: .9 },
    real:    { label: 'REAL',    lowRes: 0,   smooth: 1, snap: 0, affine: 0, dither: 0, bands: 0, outline: 0, poseFps: 0,  fog: [40, 160], shadow: .78, pcf: 2, spread: 1.4, spec: .35, smoothN: 1,
               key: 1.3, fill: .85, ao: .6, bloom: .3, filmic: 1, sat: 1.12, vig: .38, shTint: [.9, .98, 1.08], hiTint: [1.07, 1, .9], dof: .7 },
    noir:    { label: 'NOIR',    lowRes: 0,   smooth: 1, snap: 0, affine: 0, dither: 0, bands: 0, outline: 0, poseFps: 0,  fog: [20, 90],  shadow: .9,  pcf: 1, spread: 1.5, ao: .8, smoothN: 1,
               key: 1.4, fill: .6, bw: 1, contrast: 1.45, grain: .08, vig: .5, dof: .6 }
  };
  const state = { style: 'ps1', fogScale: 1, fov: 55 };

  const scene = new THREE.Scene();
  const FOG = new THREE.Color('#f0b98a'); scene.background = FOG;
  const camera = new THREE.PerspectiveCamera(55, 1, 0.05, 260);
  const world = new THREE.Group(), cast = new THREE.Group(); scene.add(world, cast);

  // ---------------- one shader for everything ----------------
  const U = {
    uRes: { value: new THREE.Vector2(320, 240) }, uSnap: { value: 1 }, uAffine: { value: 1 }, uBands: { value: 0 },
    uFogColor: { value: FOG }, uFogNear: { value: 18 }, uFogFar: { value: 75 },
    uLight: { value: new THREE.Vector3(0.5, 0.8, 0.35).normalize() }, uDiff: { value: 0.65 }, uAmb: { value: 0.45 },
    uSunColor: { value: new THREE.Color('#ffffff') }, uSky: { value: new THREE.Color('#ffffff') }, uGround: { value: new THREE.Color('#ffffff') },
    uKey: { value: 1 }, uFill: { value: 1 }, uSpec: { value: 0 }, uSmoothN: { value: 0 }, uRim: { value: .35 },
    uShadow: { value: .5 }, uPcf: { value: 0 }, uShadowMap: { value: null }, uShadowMat: { value: new THREE.Matrix4() }, uShadowTexel: { value: 1 / 2048 }, uSpread: { value: 1 }, uNoFog: { value: 0 },
    uPLPos: { value: new THREE.Vector3() }, uPLColor: { value: new THREE.Color('#ffb060') }, uPLI: { value: 0 },
    // lamps (kit.lamp): xyz + range · colour × intensity · spot direction + cos(cone) (w < -1: omni); one lamp may cast shadows
    uLampPos: { value: Array.from({ length: 8 }, () => new THREE.Vector4()) }, uLampCol: { value: Array.from({ length: 8 }, () => new THREE.Vector3()) },
    uLampDir: { value: Array.from({ length: 8 }, () => new THREE.Vector4(0, -1, 0, -2)) }, uLampN: { value: 0 }, uLampShadow: { value: -1 },
    // wet ground (kit.wet): wetness, puddles, rain ripples, planar reflection
    uWet: { value: 0 }, uPuddle: { value: 0 }, uRainI: { value: 0 }, uReflOn: { value: 0 }, uReflPass: { value: 0 }, tRefl: { value: null }, uReflMat: { value: new THREE.Matrix4() },
    // realism kit (kit.clearWater, kit.gi): light net under water · probe grid for bounce light
    tCaus: { value: null }, uCausK: { value: 0 }, uPond: { value: new THREE.Vector4() }, uGiOn: { value: 0 }, uGiMin: { value: new THREE.Vector3() }, uGiSize: { value: new THREE.Vector3(1, 1, 1) }, uGiN: { value: new THREE.Vector3(2, 2, 2) },
    tGiR: { value: null }, tGiG: { value: null }, tGiB: { value: null },
    uTime: { value: 0 }, uWind: { value: 0 }, uCloud: { value: 0 },   // environment life: clock, wind strength (gusty), drifting cloud shadows
    // image-based light (kit.environment): order-2 spherical-harmonic ambient from an HDRI, turned about y by uEnvRot (cos, sin)
    uEnvOn: { value: 0 }, uSH: { value: Array.from({ length: 9 }, () => new THREE.Vector3()) }, uEnvRot: { value: new THREE.Vector2(1, 0) }
  };
  const VS = `uniform vec2 uRes; uniform float uSnap, uFogNear, uFogFar, uTime, uWind, sway; attribute vec3 normalS;
  varying vec2 vUv, vUvA; varying float vW, vFog; varying vec3 vN, vNS, vWorld; varying vec3 vInst; uniform float flutterK;
  #ifdef USE_TINT
  attribute vec3 aTint;
  #endif
  #ifdef USE_FLY
  attribute vec4 aFly, aFly2; uniform vec3 uFlyWind;   // kit.petals: start xyz + seed · life, fall speed, size, seed 2 · wind x, floor y, wind z
  float blown(float t){ return t - .62*cos(t*.8)/.8 - .38*cos(t*1.9 + 1.)/1.9; }   // distance carried by a gusty wind: the integral of 1 + .62 sin + .38 sin
  mat3 turn(vec3 a, float r){ float c = cos(r), s = sin(r), k = 1. - c; return mat3(a.x*a.x*k + c, a.x*a.y*k + a.z*s, a.x*a.z*k - a.y*s, a.x*a.y*k - a.z*s, a.y*a.y*k + c, a.y*a.z*k + a.x*s, a.x*a.z*k + a.y*s, a.y*a.z*k - a.x*s, a.z*a.z*k + c); }
  #endif
  #include <skinning_pars_vertex>
  void main(){ vec3 transformed = position, objectNormal = normal, objNS = normalS; vInst = vec3(1.0);
    #ifdef USE_INSTANCING_COLOR
    vInst = instanceColor;
    #endif
    #ifdef USE_SKINNING
    #include <skinbase_vertex>
    #include <skinnormal_vertex>
    objNS = (skinMatrix * vec4(objNS, 0.0)).xyz;
    #include <skinning_vertex>
    #endif
    #ifdef USE_INSTANCING
    transformed = (instanceMatrix*vec4(transformed,1.0)).xyz; objectNormal = mat3(instanceMatrix)*objectNormal; objNS = mat3(instanceMatrix)*objNS;
    #endif
    #ifdef USE_TINT
    vInst *= aTint;
    #endif
    #ifdef USE_FLY
    float fAge = mod(uTime + aFly.w*aFly2.x*7.31, aFly2.x), fT0 = uTime - fAge, fLand = max(aFly.y - uFlyWind.y, .01)/aFly2.y, fA = min(fAge, fLand), fAir = 1. - smoothstep(fLand - .45, fLand, fAge), fP = aFly.w*40., fQ = fA*(2.2 + aFly2.w*1.6) + fP;
    vec2 fSlip = vec2(cos(fP*3.), sin(fP*3.));                                     // side-slip direction: a falling petal rocks and slides, it doesn't drop straight
    vec3 fPos = aFly.xyz + vec3(uFlyWind.x, 0., uFlyWind.z)*(blown(fT0 + fA) - blown(fT0))*(.6 + aFly2.w*.8); fPos.y -= aFly2.y*fA + fAir*.045*sin(fQ*2.);
    fPos.xz += fSlip*(.16*sin(fQ)*smoothstep(0., .8, fA)*mix(.4, 1., fAir) + .1*fA*(aFly2.w - .5)); fPos.y = max(fPos.y, uFlyWind.y);
    mat3 fM = turn(vec3(0., 1., 0.), fP + fA*(aFly2.w - .5)*3.)*turn(normalize(vec3(fSlip.y, 0., -fSlip.x)), fAir*(sin(fQ + 1.)*1.15 + fA*(aFly.w - .3)*4.))*turn(vec3(1., 0., 0.), -1.5708 + .16*(1. - fAir)*sin(fP*5.));
    float fS = aFly2.z*smoothstep(0., .35, fAge)*(1. - smoothstep(aFly2.x - .8, aFly2.x, fAge)); transformed = fPos + fM*transformed*fS; objectNormal = fM*objectNormal;
    #endif
    vec4 wp = modelMatrix*vec4(transformed,1.0);
    if(flutterK > 0.) wp.xyz += normalize(mat3(modelMatrix)*objectNormal)*sin(uTime*8.5 + dot(wp.xyz, vec3(9., 5., 7.)))*sin(uTime*2.1 + dot(wp.xz, vec2(1.7, 2.3)))*.007*flutterK*min(uWind, 2.);   // each leaf trembles
    if(sway > 0.){ float h = max(wp.y - .4, 0.), ph = wp.x*.31 + wp.z*.23;              // wind: tops bend more, neighbours out of phase, gusts from uWind
      float b = (sin(uTime*1.7 + ph) + .45*sin(uTime*3.9 + ph*2.3) + .25*sin(uTime*7.1 + wp.y*1.7)) * sway * uWind * h * .045;
      wp.xz += vec2(1., .35) * (b + sway * uWind * h * .03); }
    vWorld = wp.xyz;
    vec4 mv = viewMatrix*wp; vec4 p = projectionMatrix*mv;
    if(uSnap>0.5){ vec2 g=uRes*0.5; p.xy=floor(p.xy/p.w*g+0.5)/g*p.w; }
    gl_Position=p; vUv=uv; vUvA=uv*p.w; vW=p.w;
    vN=normalize(mat3(modelMatrix)*objectNormal); vNS = dot(objNS,objNS)>0.01 ? normalize(mat3(modelMatrix)*objNS) : vN;
    vFog=smoothstep(uFogNear,uFogFar,-mv.z); }`;
  const FS = `uniform sampler2D map, uShadowMap, nmap, rmap; uniform mat4 uShadowMat;
  uniform float useNmap, useRmap, nScale, equirect, uEnvOn, rimK, wrapK, uRim; uniform vec3 sssCol; uniform vec2 uvMul, uEnvRot; uniform vec3 uSH[9];
  uniform float useMap, ambK, uAffine, uBands, unlit, emisMask, uDiff, uAmb, uKey, uFill, uSpec, uSmoothN, uShadow, uPcf, uShadowTexel, uSpread, noFog, uTime, uWind, uCloud, scroll;
  uniform vec3 color, uFogColor, uLight, uSunColor, uSky, uGround, uPLPos, uPLColor; uniform float uPLI;
  uniform vec4 uLampPos[8], uLampDir[8]; uniform vec3 uLampCol[8]; uniform float uLampN, uLampShadow, uWet, uPuddle, uRainI, uReflOn, uReflPass;
  uniform sampler2D tRefl; uniform mat4 uReflMat; uniform float triK, mossK, dampK, weatherK; uniform vec3 mossCol;
  uniform sampler2D tCaus; uniform float uCausK, uGiOn, thinK; uniform vec4 uPond; uniform vec3 uGiMin, uGiSize, uGiN, thinCol; uniform sampler3D tGiR, tGiG, tGiB;
  vec4 bounced(vec3 p, vec3 n){                // light gathered by the kit.gi probes for this spot and direction; a = 1 inside the grid, fading out at its edge
    vec3 q = (p + n*uGiSize/uGiN*.35 - uGiMin)/uGiSize, e = min(q, 1. - q)*uGiN; float a = clamp(min(e.x, min(e.y + 1., e.z))*.7 + .5, 0., 1.); q = (clamp(q, 0., 1.)*(uGiN - 1.) + .5)/uGiN; vec4 k = vec4(1., n*.6667);
    return vec4(max(vec3(dot(texture(tGiR, q), k), dot(texture(tGiG, q), k), dot(texture(tGiB, q), k)), 0.), a); }
  varying vec2 vUv, vUvA; varying float vW, vFog; varying vec3 vN, vNS, vWorld; varying vec3 vInst;
  float shadowTap(vec2 uv, float z){        // 4 depth compares blended by sub-texel position (bilinear PCF)
    vec2 tc = uv/uShadowTexel - .5, f = fract(tc), b = (floor(tc) + .5)*uShadowTexel; float t = uShadowTexel;
    float a = step(z, texture2D(uShadowMap, b).r), c = step(z, texture2D(uShadowMap, b + vec2(t, 0.)).r),
          d = step(z, texture2D(uShadowMap, b + vec2(0., t)).r), e = step(z, texture2D(uShadowMap, b + vec2(t)).r);
    return mix(mix(a, c, f.x), mix(d, e, f.x), f.y); }
  float shadowAt(float ndl){
    if(uShadow<0.01) return 1.0;
    vec4 q = uShadowMat*vec4(vWorld,1.0); if(q.w <= 0.) return 1.0; vec3 p = q.xyz/q.w*0.5+0.5;   // /w: lamps use a perspective shadow (the sun's is orthographic, w = 1)
    if(p.x<0.0||p.x>1.0||p.y<0.0||p.y>1.0||p.z>1.0) return 1.0;
    float bias = 0.0004 + 0.0012*(1.0-ndl), z = p.z - bias, lit = 0.0, n = 0.0;
    if(uPcf < .5) lit = step(z, texture2D(uShadowMap, p.xy).r), n = 1.0;      // pixel styles: one hard tap
    else for(int i=-2;i<=2;i++) for(int j=-2;j<=2;j++){                      // smooth styles: bilinear PCF taps → soft, stair-free edges
      if(float(abs(i))>uPcf || float(abs(j))>uPcf) continue;
      lit += shadowTap(p.xy + vec2(float(i),float(j))*uShadowTexel*uSpread, z); n += 1.0; }
    float edge = smoothstep(0., .06, min(min(p.x, 1.-p.x), min(p.y, 1.-p.y)));   // fade out near the map border: no hard line where shadows stop
    return mix(1.0, lit/n, uShadow*edge); }
  float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
    float a = fract(sin(dot(i, vec2(127.1,311.7)))*43758.5), b = fract(sin(dot(i+vec2(1,0), vec2(127.1,311.7)))*43758.5),
          c = fract(sin(dot(i+vec2(0,1), vec2(127.1,311.7)))*43758.5), d = fract(sin(dot(i+vec2(1,1), vec2(127.1,311.7)))*43758.5);
    return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }
  float h21(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1)))*45758.5); }
  vec2 ripples(vec2 p){                       // raindrop rings on standing water: each 0.5 m cell drops a ring at its own rhythm
    vec2 g = vec2(0.); vec2 c0 = floor(p*2.);
    for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){ vec2 c = c0 + vec2(float(i), float(j)); float h = h21(c);
      vec2 ctr = (c + vec2(h21(c+3.1), h21(c+7.7)))*.5; float t = fract(uTime*(.7 + h*.6) + h*9.);
      vec2 d = p - ctr; float r = length(d), rad = t*.32, w = smoothstep(.035, 0., abs(r - rad))*(1. - t);
      g += d/max(r, 1e-3) * sin((r - rad)*70.) * w; }
    return g*.35; }
  vec3 envDir(vec3 d){ return vec3(uEnvRot.x*d.x + uEnvRot.y*d.z, d.y, -uEnvRot.y*d.x + uEnvRot.x*d.z); }   // world → HDRI frame (kit.environment rotate)
  vec3 shAmb(vec3 n){ n = envDir(n);          // diffuse light from the HDRI (irradiance / pi, pre-scaled by scripts/cc0.py)
    return max(uSH[0]*.282095 + uSH[1]*(.488603*n.y) + uSH[2]*(.488603*n.z) + uSH[3]*(.488603*n.x) + uSH[4]*(1.092548*n.x*n.y)
      + uSH[5]*(1.092548*n.y*n.z) + uSH[6]*(.315392*(3.*n.z*n.z - 1.)) + uSH[7]*(1.092548*n.x*n.z) + uSH[8]*(.546274*(n.x*n.x - n.y*n.y)), vec3(0.)); }
  vec3 perturb(vec3 N, vec2 uv){              // tangent-space (OpenGL) normal map without tangents: frame from screen derivatives
    vec3 dp1 = dFdx(vWorld), dp2 = dFdy(vWorld); vec2 du1 = dFdx(uv), du2 = dFdy(uv);
    vec3 p2 = cross(dp2, N), p1 = cross(N, dp1), T = p2*du1.x + p1*du2.x, B = p2*du1.y + p1*du2.y;
    float s = inversesqrt(max(max(dot(T,T), dot(B,B)), 1e-20)); vec3 m = texture2D(nmap, uv).xyz*2. - 1.; m.xy *= nScale;
    return normalize(mat3(T*s, B*s, N)*m); }
  vec3 triTex(sampler2D s, vec3 p, vec3 w){ return texture2D(s, p.zy).rgb*w.x + texture2D(s, p.xz).rgb*w.y + texture2D(s, p.xy).rgb*w.z; }
  void main(){ if(uReflPass > .5 && vWorld.y < .012) discard;            // reflection pass: the mirror plane and anything under it stay out
    vec2 uv=mix(vUv,vUvA/vW,uAffine)*uvMul; uv.x += scroll*uTime;
    if(equirect > .5){ vec3 d = envDir(normalize(vWorld - cameraPosition));   // HDRI backdrop: look the view direction up in the equirect image
      uv = vec2(atan(d.z, d.x)*.1591549 + .5, asin(clamp(d.y, -1., 1.))*.3183099 + .5); }
    vec3 triW = vec3(0.), triP = vWorld*uvMul.x;
    if(triK > .5){ triW = pow(abs(normalize(vN)), vec3(4.)); triW /= triW.x + triW.y + triW.z; }
    vec4 tx = useMap>0.5 ? (triK > .5 ? vec4(triTex(map, triP, triW), 1.) : texture2D(map,uv)) : vec4(1.0); if(tx.a < .5) discard; vec3 t = tx.rgb; vec3 base=color*t*vInst;   // alpha < .5 = hole (face decals)
    vec3 N = normalize(uSmoothN>0.5 ? vNS : vN);
    if(useNmap > .5){
      if(triK > .5){ vec2 a = texture2D(nmap, triP.zy).xy*2.-1., b = texture2D(nmap, triP.xz).xy*2.-1., c = texture2D(nmap, triP.xy).xy*2.-1.;
        N = normalize(N + (vec3(0., a.y, a.x)*triW.x + vec3(b.x, 0., b.y)*triW.y + vec3(c, 0.)*triW.z)*nScale); }
      else N = perturb(N, uv); }
    float rough = useRmap > .5 ? (triK > .5 ? triTex(rmap, triP, triW).g : texture2D(rmap, uv).g) : -1.;            // roughness map (grey; glTF metal-rough keeps it in g)
    if(mossK > 0.){ float mo = smoothstep(.45, .8, N.y + (vn(vWorld.xz*2.3 + vWorld.y)-.5)*.7)*mossK;
      base = mix(base, mossCol*(.7 + .6*vn(vWorld.xz*11.)), mo); if(rough >= 0.) rough = mix(rough, .95, mo); }
    if(dampK > 0.){ float dm = (1. - smoothstep(.12, .75, vWorld.y + (vn(vWorld.xz*3.1)-.5)*.35))*dampK;   // damp stone at the waterline: darker and glossier
      base *= 1. - .5*dm; if(rough >= 0.) rough = mix(rough, .2, dm); }
    if(weatherK > 0.){ float run = smoothstep(.45, .85, vn(vec2((vWorld.x + vWorld.z)*5., vWorld.y*.7)));        // rain streaks, grime, lichen
      float blot = smoothstep(.55, .8, vn(vWorld.xy*1.6 + vWorld.z)*.7 + vn(vWorld.zy*4.3)*.3), fleck = smoothstep(.74, .86, vn(vWorld.xy*9. + 4.)*.6 + vn(vWorld.zx*13.)*.4);
      base *= 1. - weatherK*(.42*run + .25*blot); base = mix(base, vec3(.23,.27,.17), fleck*weatherK*.55); if(rough >= 0.) rough = mix(rough, .95, run*weatherK); }
    // wet ground: floor-facing surfaces near street level get darker, glossier, puddled and reflective
    float floorK = smoothstep(.85, .97, N.y) * (1. - smoothstep(.06, .4, vWorld.y)), wet = uWet*floorK;
    float pm = wet > 0. ? uPuddle*smoothstep(.5, .6, vn(vWorld.xz*.42)*.65 + vn(vWorld.xz*1.3 + 3.)*.35)*floorK : 0.;
    vec2 rip = (pm > 0. && uRainI > 0.) ? ripples(vWorld.xz)*uRainI : vec2(0.);
    if(wet > 0.){ base *= mix(1., .5, wet); base *= mix(1., .45, pm); }
    vec3 Nw = normalize(N + vec3(rip.x, 0., rip.y)*1.4);
    float ndl = max(dot(N,uLight),0.0), ndlW = wrapK > 0. ? max((dot(N,uLight) + wrapK)/(1. + wrapK), 0.) : ndl;   // wrapK: soft terminator (characters)
    if(thinK > 0. && !gl_FrontFacing){ N = -N; Nw = -Nw; ndl = max(dot(N,uLight),0.0); ndlW = ndl; }   // thin sheets show the side that faces the camera
    float key = ndlW*(uLampShadow < -.5 ? shadowAt(ndl) : 1.);
    if(uCausK > 0. && vWorld.y < 0. && vWorld.x > uPond.x && vWorld.x < uPond.z && vWorld.z > uPond.y && vWorld.z < uPond.w)   // under clear water: sunlight arrives focused by the waves
      key *= mix(1., texture2D(tCaus, (vWorld.xz - uLight.xz/max(uLight.y, .3)*vWorld.y*.75)*0.2).r, min(uCausK, 1.5)*smoothstep(0., .22, -vWorld.y));
    if(uCloud > 0.){ vec2 q = vWorld.xz*.035 + uTime*vec2(.045, .018)*(1. + uWind); float n = vn(q)*.65 + vn(q*2.3 + 7.)*.35;   // cloud shadows sliding over the set
      key *= 1. - uCloud*smoothstep(.48, .72, n); }
    if(uBands>0.5) key = floor(key*uBands+0.5)/uBands;
    vec3 hemi = uEnvOn > .5 ? shAmb(N) : mix(uGround, uSky, N.y*0.5+0.5);
    vec3 light = uSunColor*key*uDiff*uKey + hemi*uAmb*uFill*ambK;      // sun (shadowed) + sky/ground bounce (ambK < 1: indoors, less sky)
    if(uGiOn > 0.){ vec4 b = bounced(vWorld, N); light = max(light + (b.rgb - hemi*uAmb*uFill)*ambK*b.a*uGiOn, 0.); }   // bounce light replaces the flat sky/ground ambient
    if(wrapK > 0.) light += uSunColor*sssCol*max(ndlW - ndl, 0.)*uDiff*uKey;   // skin: light bleeding warm into the shadow side
    if(uPLI > 0.){ vec3 dl = uPLPos - vWorld; float dd = dot(dl, dl); light += uPLColor*uPLI*max(dot(N, dl*inversesqrt(dd)), 0.)/(1. + dd*.18); }   // VFX light (explosions, fire, flashes)
    vec3 V = normalize(cameraPosition - vWorld), H = normalize(uLight + V);
    float glo = rough >= 0. ? (1. - rough)*(1. - rough) : 1., shn = rough >= 0. ? mix(160., 6., rough) : 40.;   // roughness: tighter, stronger highlights where smooth
    float specA = max(uSpec, rimK*.06*step(.01, uRim));                 // characters keep a soft sheen even in matte styles: it shows the curve
    float spec = specA>0.0 ? pow(max(dot(N,H),0.0), rimK > .5 && uSpec <= 0. ? 24. : shn)*specA*key*(rough >= 0. ? glo*(shn + 8.)/48. : 1.) : 0.0;
    // lamps: inverse-square falloff with a smooth range window, soft spot cone, glossy highlight (much sharper on wet ground)
    vec3 lampSpec = vec3(0.); float shin = mix(rough >= 0. ? shn*.5 : 18., 220., max(wet, pm)), sAmt = (max(uSpec*.4, .03) + wet*.9 + pm*1.6)*(rough >= 0. ? .4 + glo : 1.);
    for(int i=0;i<8;i++){ if(float(i) >= uLampN) break;
      vec3 dl = uLampPos[i].xyz - vWorld; float d2 = dot(dl, dl), d = sqrt(d2); vec3 L = dl/max(d, 1e-4);
      float win = pow(clamp(1. - pow(d/uLampPos[i].w, 4.), 0., 1.), 2.), att = win/(d2 + .6);
      float cone = uLampDir[i].w < -1. ? 1. : smoothstep(uLampDir[i].w, uLampDir[i].w + .14, dot(-L, uLampDir[i].xyz));
      float nl = max(dot(N, L), 0.), sh = abs(float(i) - uLampShadow) < .5 ? shadowAt(nl) : 1.;
      vec3 Li = uLampCol[i]*att*cone*sh; light += Li*nl; if(thinK > 0.) light += Li*thinCol*max(dot(-N, L), 0.)*thinK;
      lampSpec += Li*pow(max(dot(Nw, normalize(L + V)), 0.), shin)*sAmt*(shin + 8.)/36.; }
    if(thinK > 0.){ float bk = max(dot(-N, uLight), 0.), thr = pow(max(dot(-V, uLight), 0.), 5.);   // sun behind a leaf or petal: tinted light comes through, strongest looking toward the sun
      if(bk + thr > .001) light += uSunColor*thinCol*uDiff*uKey*thinK*(bk*.8 + thr*.45)*(uLampShadow < -.5 ? shadowAt(bk) : 1.); }
    float glow = (emisMask>0.5 && t.r>0.8 && t.g>0.65 && t.b<0.6) ? 1.0 : 0.0;
    vec3 c = (unlit>0.5 || glow>0.5) ? base : base*light + spec*uSunColor + lampSpec;
    if(rimK > 0. && uRim > 0. && unlit < .5){   // rim/back light on characters: a lit edge that separates round shapes from the background
      float fr = pow(1. - max(dot(N, V), 0.), 3.), back = .45 + .55*clamp(dot(-uLight, V)*.5 + .5, 0., 1.);
      if(uBands > .5) fr = smoothstep(.42, .5, fr);                     // toon / anime: a crisp painted rim
      vec3 rc = mix(hemi*uFill, uSunColor*uKey, .55)*(uDiff + uAmb*.5);
      c += rc*fr*back*uRim*rimK*smoothstep(-.5, .25, N.y)*(.45 + .55*base); }
    if(uEnvOn > .5 && uSpec > 0. && unlit < .5){   // sky sheen: the HDRI's light reflected at grazing angles, stronger on smooth surfaces
      float r = rough >= 0. ? rough : .7, F = .04 + .96*pow(1. - max(dot(N, V), 0.), 5.);
      c += shAmb(reflect(-V, N))*F*(1. - r)*(1. - r)*uSpec; }
    if(uReflOn > .5 && wet > 0. && unlit < .5){      // planar reflection: mirror in puddles, a blurred sheen (stretched toward the viewer) on wet asphalt
      vec4 rp = uReflMat*vec4(vWorld, 1.); vec2 ruv = rp.xy/rp.w + rip*.05;
      float rough = mix(.028, .003, pm); vec3 rc = vec3(0.);
      for(int k=0;k<6;k++){ float o = (float(k) - 2.5)/2.5; rc += texture2D(tRefl, ruv + vec2(o*rough*.25, o*rough)).rgb; }
      rc /= 6.;
      float F = .03 + .97*pow(1. - max(dot(Nw, V), 0.), 5.), kr = clamp(F*(.55 + .45*pm)*1.6 + pm*.35, 0., .95)*wet;
      c = mix(c, rc, kr); }
    gl_FragColor=vec4(mix(c,uFogColor,vFog*(1.0-glow*0.75)*(1.0-noFog)),1.0); }`;
  // mat(color, map, { unlit, glow, side, amb, noFog, sway, scroll, normalMap, roughMap, normalScale, uvScale, equirect,
  //                   rim (0..1 edge light), wrap (0..1 soft terminator), sss ([r,g,b] warm light in the shadow side) })
  // a map made by kit.surface / kit.pbr carries its normal + roughness maps (map.userData.pbr), so mat('#fff', TX.asphalt) picks them up
  function mat(color, map, o = {}) {
    const pb = (map && map.userData.pbr) || {}, nm = o.normalMap || pb.normal || null, rm = o.roughMap || pb.rough || null, mul = o.uvScale ?? pb.scale ?? 1;
    const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, side: o.side || THREE.FrontSide,
      uniforms: { ...U, color: { value: new THREE.Color(color) }, map: { value: map || null }, useMap: { value: map ? 1 : 0 },
        unlit: { value: o.unlit ? 1 : 0 }, ambK: { value: o.amb ?? 1 }, emisMask: { value: o.glow ? 1 : 0 }, noFog: { value: o.noFog ? 1 : 0 }, sway: { value: o.sway || 0 }, scroll: { value: o.scroll || 0 },
        nmap: { value: nm }, useNmap: { value: nm ? 1 : 0 }, rmap: { value: rm }, useRmap: { value: rm ? 1 : 0 }, nScale: { value: o.normalScale ?? pb.normalScale ?? 1 },
        uvMul: { value: Array.isArray(mul) ? new THREE.Vector2(...mul) : new THREE.Vector2(mul, mul) }, equirect: { value: o.equirect ? 1 : 0 },
        triK: { value: o.triplanar ? 1 : 0 }, dampK: { value: o.damp || 0 }, weatherK: { value: o.weather || 0 }, thinK: { value: o.thin || 0 }, thinCol: { value: new THREE.Color(o.thinColor || color) }, flutterK: { value: o.flutter || 0 }, mossK: { value: o.moss || 0 }, mossCol: { value: new THREE.Color(o.mossColor || '#4f7a2a') },
        rimK: { value: o.rim ?? 0 }, wrapK: { value: o.wrap ?? 0 }, sssCol: { value: new THREE.Vector3(...(o.sss || [0, 0, 0])) } } });
    return m;
  }

  // ---------------- tiny textures ----------------
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const allTex = [];
  function tex(w, h, draw, repeat) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
    const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
    t.colorSpace = THREE.SRGBColorSpace; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; allTex.push(t); return t;
  }
  const speckle = (base, pal, n, maxS = 3) => tex(64, 64, (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) { g.fillStyle = pal[i % pal.length]; const s = 1 + (rnd() * maxS | 0); g.fillRect(rnd() * w | 0, rnd() * h | 0, s, s); }
  }, true);
  const TX = {};
  function textures() {
    seed = 11;
    TX.sand = speckle('#c9714a', ['#a3523a', '#e0956a', '#8a4a35', '#d9b08c', '#6f6a66', '#b5603f'], 160);
    TX.snow = speckle('#e8eef5', ['#d2dcea', '#f7fafd', '#c5d2e3'], 90, 2);
    TX.grass = speckle('#4f8a3a', ['#3d7330', '#66a046', '#2f5f27', '#7bb356'], 200, 2);
    TX.dirt = speckle('#8a6a46', ['#6f5236', '#a7845a', '#5c4530', '#9c7b55'], 150);
    TX.asphalt = speckle('#5a5a60', ['#68686e', '#4c4c52', '#737379'], 220, 2);
    TX.rock = tex(32, 64, (g, w, h) => { const b = ['#c4532a', '#d9693a', '#a8401f', '#e07b45', '#b9482a', '#cf6033', '#9c3a1c', '#e48a52'];
      for (let y = 0; y < h; y += 4) { g.fillStyle = b[(y / 4) % b.length]; g.fillRect(0, y, w, 4); }
      for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(60,20,10,.35)'; g.fillRect(rnd() * w | 0, rnd() * h | 0, 1, 3); } }, true);
    TX.tiles = tex(32, 32, g => { g.fillStyle = '#d9d6cf'; g.fillRect(0, 0, 32, 32); g.fillStyle = '#b8b4ab'; g.fillRect(0, 15, 32, 1); g.fillRect(15, 0, 1, 32); g.fillRect(0, 31, 32, 1); g.fillRect(31, 0, 1, 32); }, true);
    TX.wood = tex(32, 64, g => { const c = ['#9a6a3e', '#a8764a', '#8c5e36', '#b07f52']; for (let x = 0; x < 32; x += 8) { g.fillStyle = c[x / 8]; g.fillRect(x, 0, 8, 64); g.fillStyle = '#5e3e22'; g.fillRect(x, 0, 1, 64); }
      for (let i = 0; i < 30; i++) { g.fillStyle = 'rgba(70,40,20,.3)'; g.fillRect(rnd() * 32 | 0, rnd() * 64 | 0, 1, 4); } }, true);
    TX.sidewalk = tex(32, 32, g => { g.fillStyle = '#a9a7a1'; g.fillRect(0, 0, 32, 32); g.fillStyle = '#8d8b85'; g.fillRect(0, 0, 32, 1); g.fillRect(0, 16, 32, 1); g.fillRect(0, 0, 1, 32); }, true);
    TX.windows = tex(32, 64, g => { g.fillStyle = '#b9b3a8'; g.fillRect(0, 0, 32, 64);
      for (let y = 4; y < 64; y += 8) for (let x = 3; x < 32; x += 8) { g.fillStyle = rnd() < 0.2 ? '#ffd86a' : '#4a5a6e'; g.fillRect(x, y, 5, 5); } }, true);
    TX.windows2 = tex(32, 64, g => { g.fillStyle = '#d6c6ae'; g.fillRect(0, 0, 32, 64);
      for (let y = 4; y < 64; y += 8) for (let x = 3; x < 32; x += 8) { g.fillStyle = rnd() < 0.18 ? '#ffd86a' : '#56657a'; g.fillRect(x, y, 4, 6); } }, true);
    TX.hazard = tex(16, 16, g => { g.fillStyle = '#ffcf2e'; g.fillRect(0, 0, 16, 16); g.fillStyle = '#1a1a1a'; for (let i = -16; i < 16; i += 8) for (let y = 0; y < 16; y++) g.fillRect(i + y, y, 4, 1); }, true);
    TX.screen = tex(16, 16, g => { g.fillStyle = '#1a2a3a'; g.fillRect(0, 0, 16, 16); g.fillStyle = '#ffe680'; for (let y = 3; y < 14; y += 3) g.fillRect(2, y, 4 + (rnd() * 9 | 0), 1); });
    TX.sky = tex(16, 32, g => { g.fillStyle = '#ffe08a'; g.fillRect(0, 0, 16, 32); g.fillStyle = '#dfe6ea'; g.fillRect(0, 0, 16, 1); g.fillRect(0, 0, 1, 32); g.fillRect(0, 16, 16, 1); });
  }
  textures();

  // ---------------- geometry helpers ----------------
  const outlineMat = mat('#141414'); outlineMat.side = THREE.BackSide; const outlines = [];
  function flat(geo) {   // flat normals in 'normal' (faceted look), smooth ones in 'normalS' (used by smoothN styles)
    if (geo.index) geo.computeVertexNormals();
    const g = geo.index ? geo.toNonIndexed() : geo; g.setAttribute('normalS', g.attributes.normal.clone()); g.computeVertexNormals(); return g; }
  function part(geo, m, x, y, z, parent, o = {}) {
    const g = o.smooth ? geo : flat(geo), mesh = new THREE.Mesh(g, m); mesh.position.set(x, y, z); parent.add(mesh);
    if (!o.noOutline) { const ol = new THREE.Mesh(g, outlineMat); ol.scale.setScalar(1.08); ol.visible = !!STYLES[state.style].outline; mesh.add(ol); outlines.push(ol); }
    return mesh;
  }
  function joint(x, y, z, parent) { const j = new THREE.Group(); j.position.set(x, y, z); parent.add(j); return j; }
  function box(w, h, d, m, x, y, z, parent = world) { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); parent.add(o); return o; }
  function cyl(rt, rb, h, sides, m, x, y, z, parent = world) { const o = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, sides), m); o.position.set(x, y, z); parent.add(o); return o; }
  function plane(w, d, m, x, y, z, rep = [1, 1], segs = [8, 40], parent = world) {
    const g = new THREE.PlaneGeometry(w, d, segs[0], segs[1]); const uv = g.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * rep[0], uv.getY(i) * rep[1]);
    const o = new THREE.Mesh(g, m); o.rotation.x = -Math.PI / 2; o.position.set(x, y, z); parent.add(o); return o;
  }
  function noCast(o) { o.layers.set(1); return o; }   // seen by the camera, skipped by the shadow pass
  function uvScale(geo, su, sv) { const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * su, uv.getY(i) * sv); return geo; }

  // ---------------- scenes ----------------
  // every scene: walkable lane along z at x≈0 (z -60..60); returns info.spots for props/characters
  const SCENES = {
    canyon(v) {
      const snow = v === 'snow';
      plane(40, 200, mat('#fff', snow ? TX.snow : TX.sand), 0, 0, 0, [10, 50], [10, 50]);
      const wallGeo = uvScale(new THREE.BoxGeometry(6, 22, 200, 1, 4, 30), 16, 2), wm = mat(snow ? '#e6c4b4' : '#fff', TX.rock);
      [-1, 1].forEach(s => { const w = new THREE.Mesh(wallGeo, wm); w.position.set(s * 17, 11, 0); w.rotation.z = s * 0.06; world.add(w);
        if (snow) box(6.4, 0.6, 200, mat('#f4f8fc'), s * 16.4, 22, 0); });
      const pole = mat('#6b4a2e'), cac = mat('#3f8a4a', null, { sway: .15 });
      for (let z = -100; z < 100; z += 14) { box(0.2, 7, 0.2, pole, 10, 3.5, z); box(1.6, 0.15, 0.15, pole, 10, 6.6, z); }
      if (!snow) for (let i = 0; i < 36; i++) { const x = (rnd() < .5 ? -1 : 1) * (8.5 + rnd() * 3), z = -100 + rnd() * 200, h = .6 + rnd() * 1.2;
        box(.35, h, .35, cac, x, h / 2, z); box(.25, .5, .25, cac, x + .3, h * .6, z); }
      return { fog: snow ? '#cfd8e3' : '#f0b98a', outdoor: true, light: { sunColor: '#ffe6c4', sky: '#cfe0ff', ground: '#d08a5e' } };
    },
    city(v) {
      plane(12, 200, mat('#fff', TX.asphalt), 0, 0, 0, [3, 50], [4, 50]);
      const sw = mat('#fff', TX.sidewalk);
      [-1, 1].forEach(s => { const g = uvScale(new THREE.BoxGeometry(4, 0.16, 200, 1, 1, 40), 2, 50); const o = new THREE.Mesh(g, sw); o.position.set(s * 8, 0.08, 0); world.add(o); });
      const line = mat('#f2f2f2'); for (let z = -100; z < 100; z += 6) box(0.18, 0.02, 3, line, 0, 0.01, z);
      const bm = [mat('#fff', TX.windows, { glow: true }), mat('#fff', TX.windows2, { glow: true })];
      [-1, 1].forEach(s => { for (let z = -100; z < 100;) { const w = 7 + rnd() * 4, d = 8 + rnd() * 6, h = 8 + rnd() * 24;
        const g = uvScale(new THREE.BoxGeometry(w, h, d, 2, 6, 3), Math.round(w / 3), Math.round(h / 6));
        const b = new THREE.Mesh(g, bm[rnd() < .5 ? 0 : 1]); b.position.set(s * (10 + w / 2), h / 2, z + d / 2); world.add(b); z += d + 0.6; } });
      const lampM = mat('#3a3d42'), bulb = mat('#ffe9a0', null, { unlit: true });
      for (let z = -96; z < 100; z += 16) [-1, 1].forEach(s => { box(0.14, 5, 0.14, lampM, s * 6.4, 2.5, z); box(1.2, 0.12, 0.2, lampM, s * 5.9, 5, z); box(0.5, 0.15, 0.35, bulb, s * 5.4, 4.92, z); });
      const carC = ['#c0392b', '#2e86de', '#f1c40f', '#ecf0f1', '#27ae60'], tyre = mat('#1b1b1b'), glass = mat('#9fc3dd');
      for (let i = 0; i < 14; i++) { const s = rnd() < .5 ? -1 : 1, z = -90 + i * 13 + rnd() * 4, body = mat(carC[i % carC.length]);
        const car = new THREE.Group(); car.position.set(s * 4.6, 0, z); world.add(car);
        box(1.8, 0.7, 4, body, 0, 0.6, 0, car); box(1.6, 0.6, 2.1, glass, 0, 1.2, -0.2, car);
        [[-.9, 1.3], [.9, 1.3], [-.9, -1.3], [.9, -1.3]].forEach(([x, zz]) => { const w = cyl(.33, .33, .3, 8, tyre, x, .33, zz, car); w.rotation.z = Math.PI / 2; }); }
      return { fog: '#c9d6e2', outdoor: true, light: { sun: [.45, .8, .4], sky: '#d6e4ff', ground: '#8f8f96' } };
    },
    office() {
      plane(22, 34, mat('#fff', TX.wood), 0, 0, 0, [6, 10], [8, 12]);
      const wall = mat('#e9e4da'), base = mat('#6b5a48');
      box(22, 4, 0.2, wall, 0, 2, -17); box(22, 4, 0.2, wall, 0, 2, 17); box(0.2, 4, 34, wall, -11, 2, 0);
      const win = uvScale(new THREE.BoxGeometry(0.2, 4, 34, 1, 1, 8), 1, 8); const wo = new THREE.Mesh(win, mat('#fff', TX.sky, { unlit: true })); wo.position.set(11, 2, 0); world.add(noCast(wo));
      box(0.25, 0.15, 34, base, -10.85, 0.08, 0);
      noCast(box(22, 0.2, 34, mat('#f4f1ea'), 0, 4.1, 0));
      const panel = mat('#fffbe8', null, { unlit: true }); for (let z = -14; z <= 14; z += 7) [-5, 5].forEach(x => noCast(box(2.4, 0.05, 1.2, panel, x, 3.98, z)));
      const top = mat('#d8c4a0'), leg = mat('#4a4a4a'), mon = mat('#222'), scr = mat('#fff', TX.screen, { unlit: true }), seat = mat('#2f3c5a');
      for (let z = -12; z <= 12; z += 6) [-1, 1].forEach(s => { const d = new THREE.Group(); d.position.set(s * 5, 0, z); world.add(d);
        box(2.2, 0.06, 1, top, 0, 0.76, 0, d); [[-1, -.45], [1, -.45], [-1, .45], [1, .45]].forEach(([x, zz]) => box(.06, .76, .06, leg, x, .38, zz, d));
        box(0.8, 0.5, 0.05, mon, 0, 1.08, -0.25, d); box(0.72, 0.42, 0.01, scr, 0, 1.08, -0.22, d); box(0.08, 0.2, 0.08, leg, 0, 0.86, -0.27, d);
        box(0.55, 0.08, 0.55, seat, 0, 0.48, 0.75, d); box(0.55, 0.6, 0.08, seat, 0, 0.8, 1.02, d); box(0.06, 0.45, 0.06, leg, 0, 0.24, 0.75, d); });
      const pot = mat('#b5651d'), leaf = mat('#3f8a4a', null, { sway: .25 }); [[-9.5, -15], [9.5, 15], [-9.5, 15]].forEach(([x, z]) => { cyl(.35, .28, .6, 8, pot, x, .3, z); part(new THREE.IcosahedronGeometry(.6, 0), leaf, x, 1.1, z, world, { noOutline: true }); });
      return { fog: '#d8d4cc', fogScale: 3, outdoor: false, light: { sun: [.3, 1, .35], sunColor: '#fff8ea', sky: '#ffffff', ground: '#ece2d4' } };
    },
    forest(v) {
      const snow = v === 'snow';
      plane(60, 200, mat('#fff', snow ? TX.snow : TX.grass), 0, 0, 0, [14, 50], [12, 50]);
      plane(3.2, 200, mat('#fff', snow ? TX.snow : TX.dirt), 0, 0.02, 0, [1, 60], [2, 50]);
      const bark = mat('#5a3d26', null, { sway: .35 }), greens = snow ? ['#e9f0f6', '#d5e2ec'] : ['#2f6b34', '#3f8a4a', '#24552a'], rock = mat('#7c7a75'), leafM = greens.map(c => mat(c, null, { sway: 1 }));
      for (let i = 0; i < 160; i++) { const x = (rnd() < .5 ? -1 : 1) * (3 + rnd() * 22), z = -100 + rnd() * 200, s = .7 + rnd() * .8;
        const t = new THREE.Group(); t.position.set(x, 0, z); t.scale.setScalar(s); world.add(t);
        cyl(.18, .25, 1.6, 6, bark, 0, .8, 0, t);
        for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry(1.5 - k * .35, 1.8, 6), leafM[(k + i) % greens.length]); c.position.y = 2 + k * 1; c.rotation.y = rnd() * 3; t.add(c); } }
      for (let i = 0; i < 30; i++) { const r = new THREE.Mesh(new THREE.IcosahedronGeometry(.3 + rnd() * .5, 0), rock); r.position.set((rnd() < .5 ? -1 : 1) * (2 + rnd() * 8), .2, -100 + rnd() * 200); world.add(r); }
      return { fog: snow ? '#d9e2ea' : '#a9c4a0', outdoor: true, light: { sunColor: '#fff0c8', sky: '#d2ead2', ground: '#5d7d3d' } };
    },
    // Thai shophouse street (ซอยตึกแถว): shops with Thai signs, awnings, balconies, AC units, green lanes, poles and wires
    soi(v) {
      const len = 140, W = 4;
      plane(7.2, len + 60, mat('#fff', TX.asphalt), 0, 0, 0, [2, 50], [4, 50]);
      const green = mat('#5aa37e'), line = mat('#f2f2ee'), curb = mat('#fff', TX.sidewalk);
      [-1, 1].forEach(sd => {
        box(1.3, .03, len + 60, green, sd * 4.25, .015, 0); box(.12, .035, len + 60, line, sd * 3.55, .02, 0);
        const cg = uvScale(new THREE.BoxGeometry(1.5, .14, len + 60, 1, 1, 40), 1, 40); const c = new THREE.Mesh(cg, curb); c.position.set(sd * 5.65, .07, 0); world.add(c);
      });
      const walls = ['#efe6d6', '#f4f2ee', '#dcd8d0', '#e9d9c0', '#e3e7ea'].map(c => mat(c));
      const IN = { amb: .45 }, inWalls = ['#efe6d6', '#f4f2ee', '#dcd8d0', '#e9d9c0', '#e3e7ea'].map(c => mat(c, null, IN)),   // inside the shops
        ceilM = mat('#d6cfc2', null, IN), floorIn = mat('#fff', TX.tiles, IN), sideM = mat('#d6cfc2');
      const upperTex = ['#efe6d6', '#f4f2ee', '#dcd8d0', '#e9d9c0', '#e3e7ea'].map(c => tex(32, 32, g => { g.fillStyle = c; g.fillRect(0, 0, 32, 32);
        g.fillStyle = '#3d4a58'; g.fillRect(6, 8, 20, 14); g.fillStyle = '#8a96a3'; g.fillRect(15, 8, 2, 14); g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(0, 30, 32, 2); }, true));
      const SIGNS = [['ชานมไข่มุก', '#c8202a'], ['ก๋วยเตี๋ยวเนื้อ', '#f2c014'], ['คลินิกฟัน', '#f4f4f4'], ['ร้านทอง', '#b5121b'], ['ข้าวมันไก่', '#1f7a4d'], ['ซ่อมมือถือ', '#1f5fae'],
        ['ร้านยา', '#2e9e5b'], ['กาแฟสด', '#5b3a24'], ['หอพักว่าง', '#0d8a4a'], ['ร้านตัดผม', '#e85d1a'], ['ร้านซักผ้า', '#2b7bd6'], ['โรตี', '#e7a31a']];
      const signMats = SIGNS.map(([t, bg]) => { const light = ['#f4f4f4', '#f2c014', '#e7a31a'].includes(bg);
        const tx = tex(128, 32, g => { g.fillStyle = bg; g.fillRect(0, 0, 128, 32); g.fillStyle = light ? '#1a1a1a' : '#ffffff';
          g.font = 'bold 21px "Kanit", "Loma", "Noto Sans Thai", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(t, 64, 17, 120); });
        tx.magFilter = THREE.LinearFilter; tx.userData.linear = true; return mat('#fff', tx); });
      const dark = mat('#2a2f36'), frame = mat('#9aa0a6'), shelf = mat('#cfc6b6', null, IN), shutter = mat('#a9adb2'), rail = mat('#c9ccd0'), ac = mat('#f1f1ef');
      const goods = ['#e05a4f', '#4f8fe0', '#e0c04f', '#5fc08a', '#b06fe0'].map(c => mat(c, null, IN));
      let k = 0;
      [-1, 1].forEach(sd => {
        for (let z = -len / 2; z < len / 2; z += W, k++) {
          const floors = 3 + ((k * 7) % 3), H = floors * 3.1, fx = sd * 6.4, wm = walls[k % walls.length], cz = z + W / 2;
          const up = uvScale(new THREE.BoxGeometry(8, H - 3.2, W - .06), 1, floors - 1); const um = mat('#fff', upperTex[k % 5]), u = new THREE.Mesh(up, [um, um, sideM, ceilM, um, um]); u.position.set(sd * 10.4, 3.2 + (H - 3.2) / 2, cz); world.add(u);
          const iw = inWalls[k % inWalls.length]; box(6, 3.2, .18, iw, sd * 9.4, 1.6, z + .09); box(.2, 3.2, W, iw, sd * 9.9, 1.6, cz);   // party wall, back wall
          box(3.6, .02, W, floorIn, sd * 8.15, .011, cz);                                                   // shop floor
          box(.35, 3.2, .35, wm, fx + sd * .15, 1.6, z + .2);                                                      // front column
          box(.5, .5, W - .4, shutter, fx + sd * .3, 2.95, cz);                                                    // rolled shutter
          [1, 1.7].forEach((y, j) => { box(.5, .05, W - .8, shelf, sd * 9.5, y, cz);
            for (let b = 0; b < 4; b++) box(.3, .28, .3, goods[(k + b + j) % 5], sd * 9.5, y + .17, cz - 1.2 + b * .8); });
          if ((k % 3) === 0) box(.9, .75, .9, goods[(k + 2) % 5], fx + sd * 1.2, .38, cz + 1);                    // stock box out front
          const sg = new THREE.Mesh(new THREE.BoxGeometry(.12, .85, W - .5), sd < 0 ? [signMats[k % 12], dark, dark, dark, dark, dark] : [dark, signMats[k % 12], dark, dark, dark, dark]);
          sg.position.set(fx - sd * .1, 3.65, cz); world.add(sg);
          box(1.1, .1, W, wm, fx - sd * .5, 3.15, cz);                                                             // awning slab
          for (let f = 1; f < floors; f++) { const y = 3.2 + (f - 1) * 3.1 + .92;                                  // balconies sit above the shop sign
            box(.9, .12, W - .3, wm, fx - sd * .45, y + .02, cz); box(.05, .85, W - .3, rail, fx - sd * .88, y + .5, cz);
            if (((k + f) % 3) === 0) box(.45, .38, .7, ac, fx - sd * .35, y + .3, cz + 1.1); }
        }
      });
      const pole = mat('#8d8a85'), wire = mat('#2b2b2b', null, { sway: .12 });
      const lampSpots = [];
      for (let z = -len / 2; z < len / 2; z += 12) { box(.25, 8, .25, pole, -5.6, 4, z); box(1.4, .12, .12, pole, -5.6, 7.4, z); box(.36, .14, .5, mat('#5c5a56'), -4.95, 7.3, z); if (Math.abs(z) <= 24 && z < 24) lampSpots.push([-4.95, 7.16, z]); }
      [-18, -6, 6, 18].forEach(z => { box(.08, .06, 1.1, mat('#f4f7ff', null, { unlit: 1 }), 5.75, 2.95, z);   // shop strip lights under the awnings
        lampSpots.push({ pos: [5.6, 2.85, z], dir: [-.25, -1, 0], cone: 72, intensity: 6, range: 8, color: '#dfe9ff', bulb: false }); });
      [7.3, 7.55, 6.9].forEach((y, i) => box(.03, .03, len, wire, -5.6 + (i - 1) * .45, y, 0));
      const carC = ['#c0392b', '#d9d4c7', '#e8c33a', '#2e86de', '#9aa3ad'], tyre = mat('#1b1b1b'), glass = mat('#8fb3cf');
      for (let i = 0; i < 9; i++) { const sd = i % 2 ? 1 : -1, z = -60 + i * 14 + rnd() * 3, car = new THREE.Group(); car.position.set(sd * 2.4, 0, z); world.add(car);
        box(1.8, .7, 4, mat(carC[i % 5]), 0, .6, 0, car); box(1.6, .6, 2.1, glass, 0, 1.2, -.2, car);
        [[-.9, 1.3], [.9, 1.3], [-.9, -1.3], [.9, -1.3]].forEach(([x, zz]) => { const w = cyl(.33, .33, .3, 8, tyre, x, .33, zz, car); w.rotation.z = Math.PI / 2; }); }
      for (let i = 0; i < 8; i++) { const sd = i % 2 ? 1 : -1, z = -50 + i * 13, m = new THREE.Group(); m.position.set(sd * 5.9, .14, z); world.add(m);   // motorbikes on the kerb
        [-.45, .45].forEach(zz => { const w = cyl(.28, .28, .1, 10, tyre, 0, .28, zz, m); w.rotation.z = Math.PI / 2; });
        box(.25, .35, .8, mat(carC[(i + 2) % 5]), 0, .55, 0, m); box(.3, .1, .45, mat('#222'), 0, .78, -.1, m); }
      return { fog: '#dfd3c0', outdoor: true, lamps: lampSpots, shadowLamp: 2, light: { sun: [-.55, .55, .6], sunColor: '#fff1dc', sky: '#cfdcf2', ground: '#a89c8c' } };
    },
    site() {
      plane(50, 200, mat('#fff', TX.dirt), 0, 0, 0, [12, 50], [10, 50]);
      const fence = mat('#8a9096'), steelM = mat('#c0392b'), haz = mat('#fff', TX.hazard), barrel = [mat('#e67e22'), mat('#2e86de')], cone = mat('#ff6a00');
      [-1, 1].forEach(s => { for (let z = -100; z < 100; z += 3) { box(.08, 1.8, .08, fence, s * 12, .9, z); } box(.04, 1.6, 200, mat('#9aa3ad'), s * 12, .9, 0); });
      for (let k = 0; k < 2; k++) { const fx = k ? 7 : -8, fz = k ? 10 : -18; const f = new THREE.Group(); f.position.set(fx, 0, fz); world.add(f);
        for (let y = 0; y < 3; y++) for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) { box(.25, 3, .25, steelM, i * 2.2 - 2.2, y * 3 + 1.5, j * 3, f); }
        for (let y = 1; y <= 3; y++) { [0, 3].forEach(z => box(4.8, .22, .22, steelM, 0, y * 3, z, f)); [-2.2, 0, 2.2].forEach(x => box(.22, .22, 3.2, steelM, x, y * 3, 1.5, f)); } }
      const crane = new THREE.Group(); crane.position.set(-9, 0, 25); world.add(crane); const cy = mat('#f1c40f');
      for (let y = 0; y < 20; y += 2) { [[-.6, -.6], [.6, -.6], [-.6, .6], [.6, .6]].forEach(([x, z]) => box(.12, 2, .12, cy, x, y + 1, z, crane)); box(1.3, .1, 1.3, cy, 0, y + 2, 0, crane); }
      box(16, .5, .8, cy, 4, 20.5, 0, crane); box(1.6, 1.4, 1.6, mat('#2c3e50'), 0, 21.4, 0, crane); box(.05, 8, .05, mat('#222'), 10, 16.5, 0, crane);
      for (let i = 0; i < 18; i++) { const s = rnd() < .5 ? -1 : 1; cyl(.35, .35, .9, 8, barrel[i % 2], s * (4 + rnd() * 6), .45, -90 + rnd() * 180); }
      for (let z = -60; z < 60; z += 5) [-1, 1].forEach(s => cyl(.03, .22, .6, 6, cone, s * 2.5, .3, z));
      for (let z = -40; z < 60; z += 20) box(3, .8, .3, haz, 5, .5, z);
      return { fog: '#e6d3b0', outdoor: true, light: { sunColor: '#ffe7c2', sky: '#e2e9ff', ground: '#a98a66' } };
    }
  };
  // ---------------- dress pass: the detail layer every built-in set gets (references/scenes.md "Detail pass") ----------------
  // A blockout reads as a game level: flat ground, every object the same size, nothing at the edges. The dress pass adds what a
  // location scout would see: ground breakup (stains, cracks, dirt and leaf patches, pebbles), small things at edges and corners
  // (tufts, shrubs, rocks, bins, hydrants, desk clutter), and mid-size anchors (logs, boulders, rubble, benches) — seeded, merged
  // into a few draw calls, kept off the paths where characters walk. buildScene(name, variant, { detail: 0 | 1 | 2 }); ?detail=0 to compare.
  // Custom sets call kit.dress({ ground: '#hex', area: [x0, z0, x1, z1], avoid: [[x, z, r]], kinds: [...] }) for the same layer.
  const decalTexs = {};
  function decalTex(kind) {
    if (decalTexs[kind]) return decalTexs[kind];
    const sd = seed; seed = 300 + kind.length * 17;
    const t = tex(64, 64, g => { g.clearRect(0, 0, 64, 64); g.fillStyle = '#fff'; g.strokeStyle = '#fff'; g.lineCap = 'round';
      const blob = (n, r0, r1, spread) => { for (let i = 0; i < n; i++) { const a = rnd() * 6.283, d = rnd() * spread; g.beginPath(); g.arc(32 + Math.cos(a) * d, 32 + Math.sin(a) * d, r0 + rnd() * (r1 - r0), 0, 6.283); g.fill(); } };
      if (kind === 'stain') blob(14, 3, 9, 16);
      else if (kind === 'patch') blob(26, 4, 10, 20);
      else if (kind === 'litter') for (let i = 0; i < 26; i++) { g.save(); g.translate(8 + rnd() * 48, 8 + rnd() * 48); g.rotate(rnd() * 3); g.fillRect(-3, -1.5, 5 + rnd() * 3, 3); g.restore(); }
      else if (kind === 'track') { g.fillRect(14, 0, 9, 64); g.fillRect(41, 0, 9, 64); }
      else { const crack = (x, y, a, len, w, depth) => { g.lineWidth = w; g.beginPath(); g.moveTo(x, y);
          for (let k = 0; k < 5; k++) { a += (rnd() - .5) * .9; x += Math.cos(a) * len / 5; y += Math.sin(a) * len / 5; g.lineTo(x, y); if (depth && rnd() < .35) crack(x, y, a + (rnd() - .5) * 2, len * .5, w * .7, depth - 1); }
          g.stroke(); }; crack(4, 32 + (rnd() - .5) * 20, (rnd() - .5) * .5, 60, 2.2, 2); }
    }); seed = sd; t.magFilter = THREE.NearestFilter; return (decalTexs[kind] = t);
  }
  function dress(o = {}) {
    const lvl = o.detail ?? 1; if (!lvl) return null;
    const sd = seed; seed = 911; const R = (a, b) => a + (b - a) * rnd(), side = () => (rnd() < .5 ? -1 : 1), N = n => Math.round(n * (lvl > 1 ? 1.8 : 1));
    const G = new THREE.Group(), D = new THREE.Group(); G.name = D.name = 'dress';
    const ground = new THREE.Color(o.ground || '#8a8070'), M = {};
    const tint = (k, f, lift = 0) => M['g' + k + f + lift] || (M['g' + k + f + lift] = mat(ground.clone().multiplyScalar(f).lerp(new THREE.Color('#ffffff'), lift), decalTex(k)));
    const decal = (k, x, z, w, f = .5, rot = rnd() * 6.283, len = w, y = 0) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, len), typeof f === 'number' ? tint(k, f) : f);
      m.rotation.set(-Math.PI / 2, 0, rot); m.position.set(x, y + .03 + D.children.length % 7 * .0012, z); D.add(m); return m; };
    const avoid = o.avoid || [], clear = (x, z, r = 0) => !avoid.some(([ax, az, ar]) => Math.hypot(x - ax, z - az) < ar + r);
    const ico = (r, m, x, y, z, sx = 1, sy = 1, sz = 1) => { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 0), m); b.position.set(x, y, z); b.scale.set(sx, sy, sz); b.rotation.set(rnd(), rnd() * 6, rnd()); G.add(b); return b; };
    const kinds = new Set(o.kinds || []), area = o.area || [-10, -40, 10, 40], inA = () => [R(area[0], area[2]), R(area[1], area[3])];
    const rockM = [mat('#7d7a72'), mat('#6a665f'), mat('#8f8a80')], grassM = ['#4f8a3a', '#5f9a43', '#3f7a33', '#7a9a43'].map(c => mat(c, null, { sway: .6 }));
    const tuft = (x, z, k = 1) => { const m = grassM[Math.floor(rnd() * grassM.length)]; for (let i = 0; i < 5; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.05 * k, R(.3, .6) * k, 3), m);
      const a = i * 1.26 + rnd(); c.position.set(x + Math.cos(a) * .08 * k, .14 * k, z + Math.sin(a) * .08 * k); c.rotation.set(Math.sin(a) * .35, 0, -Math.cos(a) * .35); G.add(c); } };
    const pebbles = n => { for (let i = 0; i < N(n); i++) { const [x, z] = inA(); if (clear(x, z)) ico(R(.04, .11), rockM[i % 3], x, .03, z, 1, .6, 1); } };
    // generic layers (custom sets): ground breakup, pebbles, tufts
    if (kinds.has('stains')) for (let i = 0; i < N(o.stains ?? 24); i++) { const [x, z] = inA(); if (clear(x, z, 1)) decal(i % 3 ? 'stain' : 'patch', x, z, R(.8, 2.2)); }
    if (kinds.has('cracks')) for (let i = 0; i < N(o.cracks ?? 14); i++) { const [x, z] = inA(); if (clear(x, z, 1)) decal('crack', x, z, R(1, 2.4), .45); }
    if (kinds.has('litter')) for (let i = 0; i < N(o.litter ?? 10); i++) { const [x, z] = inA(); if (clear(x, z, .6)) decal('litter', x, z, R(.6, 1.2), M.paper || (M.paper = mat('#e9e4d8', decalTex('litter')))); }
    if (kinds.has('pebbles')) pebbles(o.pebbles ?? 60);
    if (kinds.has('tufts')) for (let i = 0; i < N(o.tufts ?? 80); i++) { const [x, z] = inA(); if (clear(x, z, .3)) tuft(x, z, R(.7, 1.3)); }
    const set = o.set;
    if (set === 'forest') {
      const snow = o.variant === 'snow', leafM = mat(snow ? '#e8eef4' : '#8a6a2e', decalTex('litter'));
      for (let i = 0; i < N(320); i++) { const x = side() * R(1.7, 14), z = R(-70, 70); if (!snow) tuft(x, z, R(.8, 1.6)); }   // grass edge along the path and in the clearing
      if (!snow) for (let i = 0; i < N(220); i++) { const x = side() * R(1.55, 2.1), z = R(-70, 70); tuft(x, z, R(.6, 1.1)); }   // the path edge: grass leans in, the line is never ruler-straight
      const fern = mat(snow ? '#c9d6e0' : '#3e7a3a', null, { sway: .8 });
      for (let i = 0; i < N(90); i++) { const x = side() * R(2.2, 12), z = R(-70, 70), k = R(.6, 1.1);   // ferns: low, wide, mid-size
        for (let j = 0; j < 7; j++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.09 * k, .8 * k, 3), fern), a = j * .9 + rnd(); c.position.set(x + Math.cos(a) * .25 * k, .18 * k, z + Math.sin(a) * .25 * k);
          c.rotation.set(Math.sin(a) * 1.1, 0, -Math.cos(a) * 1.1); G.add(c); } }
      for (let i = 0; i < N(90); i++) { const z = R(-70, 70), x = side() * R(1.45, 2.3); if (clear(x, z)) ico(R(.05, .14), rockM[i % 3], x, .04, z, 1, .6, 1); }   // stones lining the path
      for (let i = 0; i < N(40); i++) decal('patch', side() * R(1.4, 9), R(-70, 70), R(1, 2.6), snow ? 1.08 : .7);      // worn dirt / snow-drift patches
      for (let i = 0; i < N(60); i++) decal('litter', R(-2.2, 2.2), R(-70, 70), R(.7, 1.4), leafM);                        // leaf litter on the path
      const fl = ['#f2d14b', '#e85d75', '#ffffff', '#b38ce8'].map(c => mat(c));
      if (!snow) for (let i = 0; i < N(70); i++) { const x = side() * R(1.9, 10), z = R(-70, 70), m = fl[i % 4]; for (let j = 0; j < 4; j++) ico(.035, m, x + R(-.25, .25), R(.12, .2), z + R(-.25, .25)); }
      const shrubM = (snow ? ['#cfdbe4', '#b8c8d4'] : ['#2f6b34', '#3a7d3c', '#2a5c2e']).map(c => mat(c, null, { sway: .5 }));
      for (let i = 0; i < N(70); i++) { const x = side() * R(2.6, 13), z = R(-70, 70), k = R(.35, .8); for (let j = 0; j < 3; j++) ico(k * R(.6, 1), shrubM[(i + j) % shrubM.length], x + R(-.4, .4) * k, k * .55, z + R(-.4, .4) * k, 1, .75, 1); }
      const bark = mat('#5a3d26'), cut = mat('#c9a46c');
      for (let i = 0; i < N(10); i++) { const x = side() * R(3, 9), z = R(-60, 60), L = R(1.6, 3), r = R(.14, .24);   // fallen logs and stumps: mid-size anchors
        const l = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.1, L, 7), bark); l.rotation.set(0, R(0, 3), Math.PI / 2); l.position.set(x, r, z); G.add(l);
        const s2 = new THREE.Mesh(new THREE.CylinderGeometry(R(.2, .3), .34, R(.3, .55), 7), bark); s2.position.set(-x * R(.7, 1.2), .2, z + R(4, 9)); G.add(s2);
        const ring = new THREE.Mesh(new THREE.CylinderGeometry(s2.geometry.parameters.radiusTop * .9, s2.geometry.parameters.radiusTop * .9, .02, 7), cut); ring.position.set(s2.position.x, s2.geometry.parameters.height / 2 + .2, s2.position.z); G.add(ring); }
    }
    if (set === 'canyon') {
      const snow = o.variant === 'snow';
      for (let i = 0; i < N(60); i++) { const x = side() * R(11.5, 14.5), z = R(-80, 80), k = R(.4, 1.6); ico(k, rockM[i % 3], x, k * .35, z, R(.9, 1.5), R(.5, .9), R(.9, 1.4)); }   // talus at the wall foot
      for (let i = 0; i < N(34); i++) { const x = side() * R(3, 10), z = R(-80, 80), k = R(.35, .9); ico(k, rockM[i % 3], x, k * .3, z, 1.3, .7, 1.1); ico(k * .45, rockM[(i + 1) % 3], x + k, k * .15, z + k * .5); }
      for (let i = 0; i < N(160); i++) { const x = side() * R(0, 11), z = R(-80, 80); ico(R(.04, .12), rockM[i % 3], x, .03, z, 1, .6, 1); }
      for (let i = 0; i < N(36); i++) decal('crack', R(-10, 10), R(-80, 80), R(1.4, 3), .55);                    // dried-mud cracks
      for (let i = 0; i < N(30); i++) decal('patch', R(-10, 10), R(-80, 80), R(1.5, 3.5), snow ? 1.06 : .82);
      const dry = mat(snow ? '#9a8a7a' : '#8a7442', null, { sway: .4 });
      if (!snow) for (let i = 0; i < N(50); i++) { const x = side() * R(4, 11), z = R(-80, 80); for (let j = 0; j < 7; j++) { const c = new THREE.Mesh(new THREE.ConeGeometry(.03, R(.35, .6), 3), dry);
        const a = j * .9; c.position.set(x + Math.cos(a) * .05, .2, z + Math.sin(a) * .05); c.rotation.set(Math.sin(a) * .7, 0, -Math.cos(a) * .7); G.add(c); } }
    }
    if (set === 'city' || set === 'soi') {
      const road = set === 'city' ? 5.6 : 3.3, cover = mat('#3b3d40'), rim = mat('#55585c'), len = set === 'city' ? 90 : 66;
      for (let i = 0; i < N(14); i++) { const z = R(-len, len), x = R(-road + .6, road - .6); const m = new THREE.Mesh(new THREE.CylinderGeometry(.34, .34, .03, 12), cover); m.position.set(x, .016, z); G.add(m);
        const r2 = new THREE.Mesh(new THREE.CylinderGeometry(.38, .38, .02, 12), rim); r2.position.set(x, .01, z); G.add(r2); }   // manholes
      for (let i = 0; i < N(60); i++) decal(i % 4 ? 'stain' : 'patch', R(-road, road), R(-len, len), R(.8, 2.4), i % 4 ? .38 : 1.25);   // oil stains, lighter patched asphalt
      for (let i = 0; i < N(30); i++) decal('crack', R(-road, road), R(-len, len), R(1.2, 2.6), .25);
      for (let i = 0; i < N(26); i++) decal('litter', side() * R(road - .4, road + .1), R(-len, len), R(.5, 1), M.paper || (M.paper = mat('#e9e4d8', decalTex('litter'))));   // gutter litter
      const grate = mat('#2a2b2d'); for (let z = -len; z < len; z += 9) [-1, 1].forEach(sd2 => { const g2 = new THREE.Mesh(new THREE.BoxGeometry(.32, .02, .7), grate); g2.position.set(sd2 * (road - .2), .012, z + R(-1, 1)); G.add(g2); });
      if (set === 'city') {
        for (let i = 0; i < N(40); i++) decal('stain', side() * R(6.4, 9.6), R(-len, len), R(.5, 1.4), M.sw || (M.sw = mat('#6f6a62', decalTex('stain'))), undefined, undefined, .16);   // pavement grime
        const cone = mat('#ff6a00'), npb = mat('#2e6fb5'), sg = mat('#9aa3ad'), sgf = mat('#2f7d4a');
        for (let z = -84; z < 88; z += 11) [-1, 1].forEach(sd2 => { const zz = z + R(-2, 2), x = sd2 * 6.75, k = Math.floor(rnd() * 3);   // kerb line: the eye reads depth from repeats
          if (k === 0) { cyl(.04, .2, .55, 6, cone, x, .44, zz, G); }
          if (k === 1) { box(.45, .9, .4, npb, x - sd2 * .05, .61, zz, G); }
          if (k === 2) { cyl(.04, .04, 2.6, 6, sg, x, 1.46, zz, G); box(.06, .5, .7, sgf, x, 2.5, zz, G); } });
        const red = mat('#c0392b'), dark = mat('#2f3a45'), wood = mat('#8a5a32'), pot = mat('#7d756a');
        for (let z = -88; z < 90; z += 16) [-1, 1].forEach(sd2 => { const x = sd2 * 9.3, zz = z + 8 + R(-1.5, 1.5);
          const k = Math.floor(rnd() * 4);
          if (k === 0) { const b = detail.prop('bin', { color: '#4a5560' }); b.position.set(x, .16, zz); G.add(b); }
          if (k === 1) { cyl(.1, .12, .55, 8, red, sd2 * 6.95, .43, zz, G); cyl(.13, .13, .06, 8, red, sd2 * 6.95, .72, zz, G); }   // hydrant at the kerb
          if (k === 2) { box(.42, .06, 1.4, wood, x, .45, zz, G); box(.06, .4, 1.4, wood, x + sd2 * .2, .7, zz, G);   // bench facing the street
            [-.6, .6].forEach(dz => box(.38, .42, .06, dark, x, .21, zz + dz, G)); }
          if (k === 3) { cyl(.38, .32, .5, 8, pot, x, .41, zz, G); ico(.42, grassM[0], x, .9, zz, 1, .8, 1); } });
      }
    }
    if (set === 'site') {
      for (let i = 0; i < N(14); i++) { const x = side() * R(3, 10), z = R(-60, 60), k = R(.6, 1.3);   // rubble piles: a heap of mixed chunks
        for (let j = 0; j < 9; j++) ico(k * R(.15, .35), rockM[j % 3], x + R(-k, k) * .6, k * R(.05, .3), z + R(-k, k) * .6, 1, .6, 1); }
      const pal = mat('#b08a56'); for (let i = 0; i < N(8); i++) { const x = side() * R(4, 10), z = R(-50, 50), g2 = new THREE.Group(); g2.position.set(x, 0, z); g2.rotation.y = R(0, 3); G.add(g2);
        for (let l = 0; l < 2 + (i % 3); l++) { [-.45, 0, .45].forEach(dx => box(.12, .1, 1.2, pal, dx, .05 + l * .16, 0, g2)); [-.5, 0, .5].forEach(dz => box(1.1, .04, .12, pal, 0, .12 + l * .16, dz, g2)); } }
      const reb = mat('#6b4f3a'); for (let i = 0; i < N(6); i++) { const x = side() * R(4, 9), z = R(-40, 40); for (let j = 0; j < 8; j++) box(.03, .03, 3, reb, x + j * .05, .05 + (j % 2) * .04, z, G); }
      for (let i = 0; i < N(20); i++) decal('track', R(-3, 3), R(-60, 60), R(1.6, 2), .6, R(-.1, .1), R(4, 8));            // tyre tracks in the dirt
      for (let i = 0; i < N(30); i++) decal(i % 2 ? 'stain' : 'patch', R(-10, 10), R(-60, 60), R(1, 2.8), .6);
      pebbles(140);
    }
    if (set === 'office') {
      const paper = mat('#f4f2ec'), kb = mat('#2b2d31'), pen = mat('#3a3f47'), wb = mat('#fafafa', null, { unlit: false }), rug = mat('#4c5a6e');
      for (let z = -12; z <= 12; z += 6) [-1, 1].forEach(sd2 => { const x = sd2 * 5, y = .79;
        box(.6, .02, .18, kb, x, y, z - .02, G);                                                                      // keyboard in front of the monitor
        for (let j = 0; j < 1 + (Math.abs(z) % 3); j++) { const pp = box(.3, .006 + j * .004, .4, paper, x + sd2 * R(.55, .8), y + j * .006, z + R(-.2, .2), G); pp.rotation.y = R(-.3, .3); }
        const mg = detail.prop('mug', {}); mg.position.set(x - sd2 * R(.5, .8), y, z + R(-.2, .25)); G.add(mg);
        cyl(.04, .04, .12, 6, pen, x - sd2 * .9, y + .06, z - .3, G);
        if (rnd() < .6) { const b = detail.prop('bin', {}); b.position.set(x + sd2 * 1.3, 0, z + .3); G.add(b); }
        if (rnd() < .5) { const bk = detail.prop('books', { n: 5 }); bk.position.set(x + sd2 * .85, y, z - .38); G.add(bk); } });
      for (let i = 0; i < 6; i++) { const ps = detail.prop('poster', { w: R(.6, .9), h: R(.8, 1.1) }); ps.position.set(-8 + i * 3.2 + R(-.4, .4), 1.9 + R(-.2, .2), -16.88); G.add(ps); }
      box(3, 1.3, .05, wb, -10.86, 1.8, -4, G).rotation.y = Math.PI / 2; box(3.1, .06, .1, mat('#9aa0a6'), -10.84, 1.13, -4, G).rotation.y = Math.PI / 2;   // whiteboard
      box(4.2, .012, 3, rug, 0, .006, -14, G); box(3.6, .014, 2.4, mat('#6a7a90'), 0, .008, -14, G);              // rug in the meeting corner
      decal('stain', 3, 9, .9, .8); decal('stain', -6, -8, .8, .8);
    }
    noCast(D); world.add(D); world.add(G); detail.merge(G); detail.merge(D); D.traverse(m => { if (m.isMesh) noCast(m); });
    seed = sd; return { group: G, decals: D };
  }
  let sceneInfo = null, sky = null;
  // sky dome: gradient + soft clouds lit from the sun side; follows the camera, never fogged, never casts
  const SKY = { day: ['#4f86d4', '#cfe2f4', '#ffffff', '#c9d4e2'], golden: ['#3a63a8', '#f3c08e', '#ffe2b8', '#9a8aa8'],
                night: ['#070b1c', '#232c4d', '#4a557a', '#1a2038'], rain: ['#06080d', '#0d1119', '#171c27', '#0a0c12'], snow: ['#8ea6c4', '#e3ebf3', '#ffffff', '#c6d0dc'] };
  function makeSky(variant, horizon) {
    const [top, hz, lit, shade] = SKY[variant] || SKY.day; seed = 23;
    const t = tex(256, 128, g => {
      const gr = g.createLinearGradient(0, 0, 0, 64); gr.addColorStop(0, top); gr.addColorStop(1, '#' + horizon.getHexString()); g.fillStyle = gr; g.fillRect(0, 0, 256, 64);
      g.fillStyle = '#' + horizon.getHexString(); g.fillRect(0, 64, 256, 64);
      if (variant === 'night') { g.fillStyle = '#ffffff'; for (let i = 0; i < 70; i++) g.fillRect(rnd() * 256 | 0, rnd() * 54 | 0, 1, 1); return; }
      for (let i = 0; i < 30; i++) { const x = rnd() * 256, y = 30 + rnd() * 30, w = 14 + rnd() * 34, h = 3 + rnd() * 5;
        g.globalAlpha = .75; g.fillStyle = shade; g.beginPath(); g.ellipse(x, y + 2, w, h, 0, 0, 7); g.fill();
        g.globalAlpha = .9; g.fillStyle = lit; g.beginPath(); g.ellipse(x - w * .15, y - 1, w * .8, h * .7, 0, 0, 7); g.fill(); }
      g.globalAlpha = 1;
    });
    t.wrapS = THREE.RepeatWrapping; t.minFilter = THREE.LinearFilter;
    sky = new THREE.Mesh(new THREE.SphereGeometry(180, 24, 12), mat('#ffffff', t, { unlit: true, noFog: true, side: THREE.BackSide, scroll: .0025 }));
    return noCast(sky);
  }
  function buildScene(name, variant = 'day', opt = {}) {
    world.traverse(o => { if (o.geometry) o.geometry.dispose(); }); world.clear(); sky = null; clearVfx(); clearRealism(); clearLamps(); wet(false);
    const rainy = variant === 'rain'; if (rainy) variant = 'night';                // 'rain' = a rainy night: night light + wet ground + rain + lamps
    // name: a built-in set, or a function (variant, kit) => sceneInfo that builds a custom set into kit.world (see references/scenes.md "Custom sets")
    seed = 7; sceneInfo = (typeof name === 'function' ? name(variant, kitApi) : SCENES[name](variant)) || {}; sceneInfo.name = typeof name === 'function' ? (name.setName || name.name || 'custom') : name; sceneInfo.variant = variant;
    const L = Object.assign({ sun: [.7, .62, .25], sunColor: '#fff4e0', sky: '#d4e2ff', ground: '#b08a6a' }, sceneInfo.light || {});
    if (variant === 'night') Object.assign(L, { sun: [-.4, .75, .3], sunColor: '#9fb2ff', sky: '#56628f', ground: '#22222e' });
    if (variant === 'snow') L.ground = '#f2f6fb';
    if (variant === 'golden') Object.assign(L, sceneInfo.outdoor ? { sun: [-.55, .38, .72], sunColor: '#ffc583', sky: '#9db6e4', ground: '#9a8270' }
                                                              : { sun: [.9, .35, .2], sunColor: '#ffc583', sky: '#c9c2d6', ground: '#a88a6e' });
    U.uLight.value.set(...L.sun).normalize(); U.uSunColor.value.set(L.sunColor); U.uSky.value.set(L.sky); U.uGround.value.set(L.ground);
    let fog = new THREE.Color(sceneInfo.fog);
    if (variant === 'night') { fog = new THREE.Color(sceneInfo.outdoor ? '#151b33' : '#2a2a35'); U.uDiff.value = 0.32; U.uAmb.value = 0.22; }
    else if (variant === 'golden') { if (sceneInfo.outdoor) fog = new THREE.Color('#e9b98c'); U.uDiff.value = 1.05; U.uAmb.value = 0.33; }
    else { U.uDiff.value = 0.72; U.uAmb.value = 0.36; }
    if (sceneInfo.outdoor) world.add(makeSky(rainy ? 'rain' : variant, fog));
    if (ambOpt.auto !== false) ambience(name, rainy ? 'rain' : variant);
    if (rainy) { fog = new THREE.Color(sceneInfo.outdoor ? '#0b0e16' : '#15161c'); U.uDiff.value = .02; U.uAmb.value = .09;   // overcast: no moon shadows; real night: lamps, windows and signs do the lighting; a faint blue fill keeps the dark side readable (film 'moonlight')
      U.uSky.value.set('#3a4566'); U.uGround.value.set('#141418'); U.uSunColor.value.set('#8aa0d8'); wet({ amount: 1, puddles: .65, ripples: 1 });
      sceneInfo.variant = 'rain'; }
    if (variant === 'night' && sceneInfo.lamps && ambOpt.lamps !== false && !rainy) { U.uDiff.value = .14; U.uAmb.value = .13; }   // lamps lit: they, not the moon, light the street
    if (variant === 'night' && sceneInfo.lamps && ambOpt.lamps !== false)                          // night sets light their own street lamps
      sceneInfo.lamps.forEach((p, i) => lamp(Array.isArray(p) ? { pos: p, dir: [0, -1, 0], cone: 58, intensity: 26, range: 15, color: i % 3 === 1 ? '#ffd9a0' : '#ffb867', beam: rainy ? 1 : .5, shadow: i === (sceneInfo.shadowLamp ?? 0) }
                                                           : { beam: false, ...p, beam: p.beam && rainy ? p.beam : false, shadow: i === (sceneInfo.shadowLamp ?? 0) }));
    FOG.copy(fog); state.fogScale = sceneInfo.fogScale || (rainy ? .42 : variant === 'night' ? 0.6 : 1); applyFog();
    const dq = new URLSearchParams(location.search).get('detail'), lvl = dq != null ? +dq : opt.detail ?? 1;   // dress pass on built-in sets
    if (typeof name !== 'function' && lvl) sceneInfo.dress = dress({ set: name, variant, detail: lvl, ground: { forest: '#6f8a4a', canyon: '#c79a6e', city: '#7d7d80', soi: '#7d7d80', site: '#9a7c5a', office: '#b89a72' }[name] });
    if (envAsset) applyEnv(); return sceneInfo;
  }
  // ---------------- real-world CC0 assets: HDRI light + sky, PBR textures, GLB models ----------------
  // scripts/build.py fills a page's ASSETS marker (const ASSETS = {"sky": "hdri:<id>", …}) with processed assets (scripts/cc0.py).
  // A missing asset (offline, failed download, page not built) is null or still a string: every call warns and keeps the kit's own look.
  // Images decode asynchronously; window.vibe.ready waits for them, so check.py and Remotion never capture a half-loaded frame.
  let assetsPending = 0, envAsset = null, envOpt = {};
  function assetOk(a, kind, fn) {
    if (a && typeof a === 'object' && a.kind === kind) return true;
    console.warn(`[vibe-assets] ${fn}: ` + (a == null ? 'asset missing (download failed or never fetched), keeping the kit look'
      : typeof a === 'string' ? `'${a}' is not embedded: build the page with scripts/build.py` : `want a '${kind}' asset, got '${a.kind}'`));
    return false;
  }
  function bytesOf(s) { const bin = atob(s.slice(s.indexOf(',') + 1)), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return u; }
  const maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  // bytes (or a data: URI) → texture filled when the image has decoded; flip = image top is v = 1 (equirect, tiling maps), glTF images are not flipped
  function imageTex(src, { mime = 'image/jpeg', srgb = false, flip = true, repeat = true, mips = true } = {}) {
    const t = new THREE.Texture(); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.wrapS = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.wrapT = repeat === 'u' ? THREE.ClampToEdgeWrapping : t.wrapS;
    t.generateMipmaps = mips; t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = mips ? maxAniso : 1;
    if (typeof src === 'string') { mime = src.slice(5, src.indexOf(';')) || mime; src = bytesOf(src); }
    assetsPending++;
    createImageBitmap(new Blob([src], { type: mime }), Object.assign({ premultiplyAlpha: 'none', colorSpaceConversion: 'none' }, flip ? { imageOrientation: 'flipY' } : {}))
      .then(img => { t.image = img; t.needsUpdate = true; })
      .catch(e => console.error('[vibe-assets] could not decode an image: ' + e))
      .finally(() => { assetsPending--; });
    return t;
  }
  // kit.environment(ASSETS.sky, { intensity, sun, ambient, rotate, background, backgroundIntensity, fog })
  //   HDRI → sun direction/colour/strength + spherical-harmonic sky light + the HDRI itself as the sky backdrop (outdoor sets) + horizon-coloured fog.
  //   Call before or after buildScene; it stays on for later buildScene calls until kit.environment(null) (then call buildScene again).
  function environment(a, o = {}) {
    if (a === null || a === false) { envAsset = null; U.uEnvOn.value = 0; return null; }
    if (!assetOk(a, 'hdri', 'kit.environment')) return null;
    envAsset = a; envOpt = o; if (sceneInfo) applyEnv(); return a;
  }
  function shAt(c, x, y, z) { const b = [.282095, .488603 * y, .488603 * z, .488603 * x, 1.092548 * x * y, 1.092548 * y * z, .315392 * (3 * z * z - 1), 1.092548 * x * z, .546274 * (x * x - y * y)];
    return [0, 1, 2].map(k => Math.max(0, b.reduce((s, v, i) => s + v * c[i * 3 + k], 0))); }
  function applyEnv() {
    const a = envAsset, o = envOpt, I = o.intensity ?? 1, amb = I * (o.ambient ?? 1), r = (o.rotate || 0) * Math.PI / 180, c = Math.cos(r), sn = Math.sin(r);
    U.uEnvOn.value = 1; U.uEnvRot.value.set(c, sn);
    const sh = a.sh.map(v => v * amb); U.uSH.value.forEach((v, i) => v.set(sh[i * 3], sh[i * 3 + 1], sh[i * 3 + 2]));
    U.uAmb.value = 1; U.uDiff.value = a.sun.strength * I * (o.sun ?? 1);
    const [dx, dy, dz] = a.sun.dir; U.uLight.value.set(c * dx - sn * dz, dy, sn * dx + c * dz).normalize(); U.uSunColor.value.setRGB(...a.sun.color);
    U.uSky.value.setRGB(...shAt(sh, 0, 1, 0)); U.uGround.value.setRGB(...shAt(sh, 0, -1, 0));          // for shaders without SH (smoke, particles)
    if (o.fog !== false) FOG.set(a.horizon);
    const bg = o.background ?? !!(sceneInfo && sceneInfo.outdoor);
    if (bg) {
      if (sky) sky.removeFromParent();
      a._back = a._back || imageTex(a.backdrop, { srgb: true, repeat: 'u', mips: false });
      sky = new THREE.Mesh(new THREE.SphereGeometry(180, 32, 16), mat('#ffffff', a._back, { unlit: true, noFog: true, side: THREE.BackSide, equirect: true }));
      sky.material.uniforms.color.value.setScalar(o.backgroundIntensity ?? 1); world.add(noCast(sky));
    }
  }
  // a tex asset → colour texture carrying its normal + roughness maps; scale = how many times the texture repeats per uv tile
  function pbrTex(a, o = {}) {
    a._maps = a._maps || { color: imageTex(a.color, { srgb: true }), normal: a.normal ? imageTex(a.normal) : null, rough: a.rough ? imageTex(a.rough) : null };
    const t = a._maps.color.clone(); t.userData = { pbr: { normal: a._maps.normal, rough: a._maps.rough, scale: o.scale ?? 1, normalScale: o.normalScale ?? 1 } };
    assetsPending++; (function wait() { if (a._maps.color.image) { t.image = a._maps.color.image; t.needsUpdate = true; assetsPending--; } else setTimeout(wait, 20); })();
    return t;
  }
  function setPbr(m, t) {
    const u = m.uniforms, p = t.userData.pbr, s = p.scale;
    u.map.value = t; u.useMap.value = 1; u.nmap.value = p.normal; u.useNmap.value = p.normal ? 1 : 0; u.rmap.value = p.rough; u.useRmap.value = p.rough ? 1 : 0;
    u.nScale.value = p.normalScale; Array.isArray(s) ? u.uvMul.value.set(...s) : u.uvMul.value.set(s, s);
  }
  // kit.surface('asphalt', ASSETS.road, { scale, normalScale }): swap one of the kit's built-in textures (kit.TX: sand snow grass dirt asphalt rock
  //   tiles wood sidewalk …) for a PBR texture in every set; materials already built switch too
  function surface(name, a, o = {}) {
    if (!assetOk(a, 'tex', 'kit.surface')) return null;
    if (!(name in TX)) console.warn(`[vibe-assets] kit.surface: '${name}' is not a kit texture (${Object.keys(TX).join(' ')})`);
    const old = TX[name], t = pbrTex(a, o); TX[name] = t;
    [world, cast].forEach(g => g.traverse(m => { const u = m.material && m.material.uniforms; if (u && u.map && old && u.map.value === old) setPbr(m.material, t); }));
    return t;
  }
  // kit.pbr(ASSETS.road, { color, scale, normalScale, amb, side }) → material for your own meshes (falls back to a plain colour)
  function pbr(a, o = {}) { return assetOk(a, 'tex', 'kit.pbr') ? mat(o.color || '#ffffff', pbrTex(a, o), o) : mat(o.fallback || o.color || '#8a8580', null, o); }
  // kit.model(ASSETS.bench, { at: [x, z], yaw, y, scale, height, ground, parent, noCast, walkable }) → group of static meshes with kit materials
  //   default scale 2.5 / 1.75: models come in metres and kit characters are 2.5 units for a 1.75 m person; feet on y = 0 unless ground: false
  // one GLB → its JSON, an accessor reader (typed arrays, normalized ints → 0..1) and kit materials for its materials
  function glbOf(a, o = {}) {
    const bin = bytesOf(a.glb), dv = new DataView(bin.buffer), jl = dv.getUint32(12, true);
    const J = JSON.parse(new TextDecoder().decode(bin.subarray(20, 20 + jl))), B = 28 + jl;
    const N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, TA = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
    const acc = (i, Out = Float32Array) => { const x = J.accessors[i], v = J.bufferViews[x.bufferView], C = TA[x.componentType], n = N[x.type], es = C.BYTES_PER_ELEMENT;
      const st = (v.byteStride || n * es) / es, s0 = B + (v.byteOffset || 0) + (x.byteOffset || 0), src = new C(bin.buffer.slice(s0, s0 + ((x.count - 1) * st + n) * es));
      const out = new Out(x.count * n), k = x.normalized ? 2 ** (8 * es - (C === Int8Array || C === Int16Array ? 1 : 0)) - 1 : 1;
      for (let j = 0; j < x.count; j++) for (let q = 0; q < n; q++) out[j * n + q] = src[j * st + q] / k;
      return { a: out, n }; };
    const texs = {}, imgTex = (ti, srgb) => { const im = J.images[J.textures[ti].source], key = ti + (srgb ? 's' : 'l');
      if (!texs[key]) { const v = J.bufferViews[im.bufferView], s0 = B + (v.byteOffset || 0); texs[key] = imageTex(bin.slice(s0, s0 + v.byteLength), { mime: im.mimeType, srgb, flip: false }); }
      return texs[key]; };
    const mats = {}, matFor = i => { if (i == null) return mats.d || (mats.d = mat(o.color || '#bbbbbb'));
      if (mats[i]) return mats[i]; const m = J.materials[i], p = m.pbrMetallicRoughness || {}, f = p.baseColorFactor || [1, 1, 1, 1];
      return (mats[i] = mat(new THREE.Color().setRGB(f[0], f[1], f[2]), p.baseColorTexture ? imgTex(p.baseColorTexture.index, true) : null,
        { side: m.doubleSided ? THREE.DoubleSide : THREE.FrontSide, normalMap: m.normalTexture ? imgTex(m.normalTexture.index, false) : null,
          normalScale: m.normalTexture && m.normalTexture.scale, roughMap: p.metallicRoughnessTexture ? imgTex(p.metallicRoughnessTexture.index, false) : null, amb: o.amb })); };
    const local = n => n.matrix ? new THREE.Matrix4().fromArray(n.matrix) : new THREE.Matrix4().compose(
      new THREE.Vector3(...(n.translation || [0, 0, 0])), new THREE.Quaternion(...(n.rotation || [0, 0, 0, 1])), new THREE.Vector3(...(n.scale || [1, 1, 1])));
    return { J, acc, matFor, local };
  }
  function model(a, o = {}) {
    const G = new THREE.Group(); (o.parent || world).add(G);
    if (!assetOk(a, 'model', 'kit.model')) return G;
    const { J, acc, matFor, local } = glbOf(a, o);
    const inner = new THREE.Group(); G.add(inner);
    const walkN = (i, pm) => { const n = J.nodes[i], W = pm.clone().multiply(local(n));
      if (n.mesh != null) J.meshes[n.mesh].primitives.forEach(pr => { if ((pr.mode ?? 4) !== 4) return;
        const g = new THREE.BufferGeometry(), P = acc(pr.attributes.POSITION); g.setAttribute('position', new THREE.BufferAttribute(P.a, 3));
        if (pr.attributes.NORMAL != null) g.setAttribute('normal', new THREE.BufferAttribute(acc(pr.attributes.NORMAL).a, 3));
        if (pr.attributes.TEXCOORD_0 != null) g.setAttribute('uv', new THREE.BufferAttribute(acc(pr.attributes.TEXCOORD_0).a, 2));
        if (pr.indices != null) g.setIndex(new THREE.BufferAttribute(acc(pr.indices, Uint32Array).a, 1));
        if (!g.attributes.normal) g.computeVertexNormals();
        const mesh = new THREE.Mesh(g, matFor(pr.material)); W.decompose(mesh.position, mesh.quaternion, mesh.scale); inner.add(o.noCast ? noCast(mesh) : mesh); });
      (n.children || []).forEach(ch => walkN(ch, W)); };
    J.scenes[J.scene || 0].nodes.forEach(i => walkN(i, new THREE.Matrix4()));
    const box = new THREE.Box3().setFromObject(inner), size = box.getSize(new THREE.Vector3());
    const S = o.height ? o.height / Math.max(size.y, 1e-6) : (o.scale ?? 2.5 / 1.75);
    inner.scale.setScalar(S); if (o.ground !== false) inner.position.y = -box.min.y * S;
    if (o.at) G.position.set(o.at[0], o.y || 0, o.at[1]); else if (o.y) G.position.y = o.y;
    if (o.yaw) G.rotation.y = o.yaw;
    G.userData.size = size.multiplyScalar(S); if (o.walkable) walkable(G);
    return G;
  }
  // ---------------- imported CC0 characters (rigged + animated GLB: Quaternius, Kenney, …) ----------------
  // kit.actor(ASSETS.hero, { anims, clips, at: [x, z], yaw, height, name, color, inPlace, blend }) → actor
  //   a 'char:' asset (scripts/cc0.py import-character …) or a 'model:' GLB with a skin; anims: more 'char:' assets whose clips
  //   drive this skeleton (matched by bone name, e.g. Quaternius' Universal Animation Library on its Universal Base Characters)
  //   clips: { idle: 'Idle_Loop', walk: 'Walk_Loop', talk: … } maps the kit's keys to clip names; unmapped keys are guessed by name
  //   actor.act(T, [[0, 'idle'], [1.5, 'walk'], [4, 'talk']]) poses it at T (stateless, crossfades `blend` s, loops clips)
  //   actor.pose(T, 'walk', t0) plays one clip from t0 · actor.root: move / turn it like a rig's root · actor.clips: clip names
  //   name: shots can frame it (on: 'Mali') and voices / captions with that name play its talk clip (or nod its head)
  //   Skinning runs on the CPU into ordinary meshes, so every style, shadow and outline works; models face +z.
  const actors = [];
  const cleanName = s => String(s || '').toLowerCase().replace(/^.*[:|]/, '').replace(/[^a-z0-9]+/g, '');
  const CLIP_KEYS = { idle: /idle|stand|breath/, walk: /walk/, run: /run|jog|sprint/, talk: /talk|convers|speak|chat|explain/, wave: /wave|greet|hello/,
    sit: /sit/, jump: /jump/, point: /point/, yes: /yes|nod/, no: /^no($|[^a-z])|headshake|shake/, dance: /dance/, die: /death|die/ };
  const CLIP_AVOID = /start|end|stop|turn|left|right|back|strafe|carry|gun|pistol|rifle|sword|crouch|injur|aim|shoot|push|pull/;
  function guessClip(key, names) {
    const re = CLIP_KEYS[key]; if (!re) return null;
    const hits = names.filter(n => re.test(n.toLowerCase().replace(/^.*\|/, '')));
    const score = n => (CLIP_AVOID.test(n.toLowerCase()) ? 100 : 0) + (/loop/i.test(n) ? -5 : 0) + n.length * .1;
    return hits.sort((x, y) => score(x) - score(y))[0] || null;
  }
  function readClips(g, nodeName) {     // glTF animations → { name, dur, tracks: [{ bone (clean name), path, t, v, step }] }
    const { J, acc } = g;
    return (J.animations || []).map((A, ai) => {
      let dur = 0; const tracks = [];
      A.channels.forEach(c => { const tn = c.target.node; if (tn == null || c.target.path === 'weights') return;
        const sm = A.samplers[c.sampler], t = acc(sm.input).a, o = acc(sm.output), w = c.target.path === 'rotation' ? 4 : 3;
        let v = o.a; if (sm.interpolation === 'CUBICSPLINE') { v = new Float32Array(t.length * w); for (let i = 0; i < t.length; i++) for (let q = 0; q < w; q++) v[i * w + q] = o.a[(i * 3 + 1) * w + q]; }
        dur = Math.max(dur, t[t.length - 1] || 0);
        tracks.push({ bone: nodeName(tn), path: c.target.path, t, v, w, step: sm.interpolation === 'STEP' }); });
      return { name: A.name || 'clip' + ai, dur: dur || 1, tracks };
    });
  }
  const _q1 = new THREE.Quaternion(), _q2 = new THREE.Quaternion();
  function sampleTrack(tr, time, out) {          // out: Vector3 or Quaternion
    const t = tr.t, n = t.length, w = tr.w, v = tr.v; let i = 0;
    if (time <= t[0] || n === 1) i = -1; else if (time >= t[n - 1]) i = n - 1; else { let lo = 0, hi = n - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (t[m] <= time) lo = m; else hi = m; } i = lo; }
    if (i < 0 || i >= n - 1 || tr.step) { const k = Math.max(0, i) * w; return w === 4 ? out.set(v[k], v[k + 1], v[k + 2], v[k + 3]) : out.set(v[k], v[k + 1], v[k + 2]); }
    const f = (time - t[i]) / (t[i + 1] - t[i]), a = i * w, b = a + w;
    if (w === 4) { _q1.set(v[a], v[a + 1], v[a + 2], v[a + 3]); _q2.set(v[b], v[b + 1], v[b + 2], v[b + 3]); return out.copy(_q1).slerp(_q2, f); }
    return out.set(v[a] + (v[b] - v[a]) * f, v[a + 1] + (v[b + 1] - v[a + 1]) * f, v[a + 2] + (v[b + 2] - v[a + 2]) * f);
  }
  function actor(a, o = {}) {
    const root = new THREE.Group(), inner = new THREE.Group(), skel = new THREE.Group(); root.add(inner); inner.add(skel); (o.parent || cast).add(root);
    const A = { root, name: o.name, opts: { height: o.height || 2.5, scale: 1 }, clips: [], talking: false, voiceLevel: null, headPivot: null, hips: null, ok: false };
    if (o.at) root.position.set(o.at[0], o.y || 0, o.at[1]); if (o.yaw) root.rotation.y = o.yaw;
    A.act = A.pose = () => A; actors.push(A);
    if (!a || typeof a !== 'object' || (a.kind !== 'char' && a.kind !== 'model')) { assetOk(a, 'char', 'kit.actor'); return A; }
    const g = glbOf(a, o), { J, acc, matFor, local } = g;
    // nodes → Object3Ds in skel space (the GLB's scene root)
    const objs = J.nodes.map((n, i) => { const b = new THREE.Object3D(); b.name = n.name || 'node' + i; local(n).decompose(b.position, b.quaternion, b.scale); return b; });
    J.nodes.forEach((n, i) => (n.children || []).forEach(c => objs[i].add(objs[c])));
    J.scenes[J.scene || 0].nodes.forEach(i => skel.add(objs[i]));
    const rest = objs.map(b => [b.position.clone(), b.quaternion.clone(), b.scale.clone()]);
    const byName = new Map(); objs.forEach((b, i) => { const k = cleanName(b.name); if (!byName.has(k)) byName.set(k, i); });
    // skinned primitives: rest positions/normals + 4 joints/weights each; rigid meshes ride their node
    const skins = []; let nSkin = 0;
    J.nodes.forEach((n, ni) => { if (n.mesh == null) return;
      J.meshes[n.mesh].primitives.forEach(pr => { if ((pr.mode ?? 4) !== 4) return;
        const geo = new THREE.BufferGeometry(), P = acc(pr.attributes.POSITION).a, Nn = pr.attributes.NORMAL != null ? acc(pr.attributes.NORMAL).a : null;
        geo.setAttribute('position', new THREE.BufferAttribute(P.slice(), 3));
        if (pr.attributes.TEXCOORD_0 != null) geo.setAttribute('uv', new THREE.BufferAttribute(acc(pr.attributes.TEXCOORD_0).a, 2));
        if (pr.indices != null) geo.setIndex(new THREE.BufferAttribute(acc(pr.indices, Uint32Array).a, 1));
        if (Nn) geo.setAttribute('normal', new THREE.BufferAttribute(Nn.slice(), 3)); else geo.computeVertexNormals();
        const mesh = new THREE.Mesh(geo, matFor(pr.material)); mesh.frustumCulled = false;
        if (n.skin != null && pr.attributes.JOINTS_0 != null && pr.attributes.WEIGHTS_0 != null) {
          const sk = J.skins[n.skin], ibm = sk.inverseBindMatrices != null ? acc(sk.inverseBindMatrices).a : null;
          const joints = sk.joints.map((j, k) => ({ obj: objs[j], ibm: ibm ? new THREE.Matrix4().fromArray(ibm, k * 16) : new THREE.Matrix4() }));
          skins.push({ geo, P, N: Nn || geo.attributes.normal.array.slice(), J: acc(pr.attributes.JOINTS_0, Uint16Array).a, W: acc(pr.attributes.WEIGHTS_0).a, joints, mats: joints.map(() => new Float32Array(16)) });
          skel.add(mesh); nSkin++;
        } else objs[ni].add(mesh);
      }); });
    const _m = new THREE.Matrix4(), _inv = new THREE.Matrix4();
    function skinNow() {
      skel.updateMatrixWorld(true); _inv.copy(skel.matrixWorld).invert();
      for (const S of skins) {
        S.joints.forEach((jt, k) => { _m.multiplyMatrices(_inv, jt.obj.matrixWorld).multiply(jt.ibm); S.mats[k].set(_m.elements); });
        const pos = S.geo.attributes.position.array, nor = S.geo.attributes.normal.array, P = S.P, Nn = S.N, Jx = S.J, Wx = S.W, M = S.mats;
        for (let v = 0, n = P.length / 3; v < n; v++) {
          const x = P[v * 3], y = P[v * 3 + 1], z = P[v * 3 + 2], nx = Nn[v * 3], ny = Nn[v * 3 + 1], nz = Nn[v * 3 + 2];
          let px = 0, py = 0, pz = 0, qx = 0, qy = 0, qz = 0, ws = 0;
          for (let q = 0; q < 4; q++) { const w = Wx[v * 4 + q]; if (!w) continue; const e = M[Jx[v * 4 + q]]; if (!e) continue; ws += w;
            px += w * (e[0] * x + e[4] * y + e[8] * z + e[12]); py += w * (e[1] * x + e[5] * y + e[9] * z + e[13]); pz += w * (e[2] * x + e[6] * y + e[10] * z + e[14]);
            qx += w * (e[0] * nx + e[4] * ny + e[8] * nz); qy += w * (e[1] * nx + e[5] * ny + e[9] * nz); qz += w * (e[2] * nx + e[6] * ny + e[10] * nz); }
          if (ws < 1e-6) { px = x; py = y; pz = z; qx = nx; qy = ny; qz = nz; } else if (Math.abs(ws - 1) > 1e-3) { px /= ws; py /= ws; pz /= ws; }
          const l = Math.hypot(qx, qy, qz) || 1; pos[v * 3] = px; pos[v * 3 + 1] = py; pos[v * 3 + 2] = pz; nor[v * 3] = qx / l; nor[v * 3 + 1] = qy / l; nor[v * 3 + 2] = qz / l;
        }
        S.geo.attributes.position.needsUpdate = true; S.geo.attributes.normal.needsUpdate = true;
      }
    }
    if (!nSkin) console.warn(`[vibe-assets] kit.actor: '${a.id}' has no skinned mesh: it will not move (use kit.model for props)`);
    // clips: this file's own plus every anims file, retargeted by bone name
    const lib = [];
    readClips(g, i => cleanName(J.nodes[i].name)).forEach(c => lib.push(c));
    [].concat(o.anims || []).forEach(x => { if (!x || typeof x !== 'object' || !x.glb) { assetOk(x, 'char', 'kit.actor anims'); return; }
      const gx = glbOf(x); readClips(gx, i => cleanName(gx.J.nodes[i].name)).forEach(c => { if (!lib.some(d => d.name === c.name)) lib.push(c); }); });
    lib.forEach(c => { c.tracks = c.tracks.filter(tr => byName.has(tr.bone)); c.tracks.forEach(tr => tr.node = byName.get(tr.bone)); });
    A.clips = lib.filter(c => c.tracks.length).map(c => c.name);
    if (lib.length && !A.clips.length) console.warn(`[vibe-assets] kit.actor: no clip of '${a.id}' matches its bones (bone names differ from the animation file)`);
    // head and hips for shots, faces and the talk nod
    const find = re => { let best = -1; objs.forEach((b, i) => { const k = cleanName(b.name); if (re.test(k) && !/end|top|tip|nub/.test(k) && (best < 0 || k.length < cleanName(objs[best].name).length)) best = i; }); return best; };
    const hi = find(/head/), pi = find(/hips|pelvis|hip/);
    // the top-most bone that clips move: inPlace keeps its rest x/z so walks do not slide the model away from root
    const moverIdx = (() => { const moved = new Set(); lib.forEach(c => c.tracks.forEach(tr => tr.path === 'translation' && moved.add(tr.node)));
      let top = -1, depth = 1e9; moved.forEach(i => { let d = 0, b = objs[i]; while (b.parent && b.parent !== skel) { d++; b = b.parent; } if (d < depth) { depth = d; top = i; } }); return top; })();
    // rest pose → size: scale to `height` (kit characters are 2.5 units), feet on y = 0
    skinNow(); const box = new THREE.Box3();
    skins.forEach(S => { S.geo.computeBoundingBox(); box.union(S.geo.boundingBox); });
    objs.forEach(b => b.children.forEach(m => { if (m.isMesh) { m.updateMatrixWorld(true); box.union(new THREE.Box3().setFromObject(m).applyMatrix4(_inv)); } }));
    const size = box.isEmpty() ? new THREE.Vector3(1, 1.75, 1) : box.getSize(new THREE.Vector3());
    const SC = (o.height || 2.5) / Math.max(size.y, 1e-6); inner.scale.setScalar(SC); inner.position.y = -(box.isEmpty() ? 0 : box.min.y) * SC;
    if (hi >= 0) { A.headPivot = objs[hi];                                                 // an invisible head-sized box for shot framing
      const hs = .13 * (o.height || 2.5), hb = new THREE.Mesh(new THREE.BoxGeometry(hs * .8, hs, hs * .9), new THREE.MeshBasicMaterial({ visible: false }));
      root.updateMatrixWorld(true); const s = new THREE.Vector3(); A.headPivot.matrixWorld.decompose(new THREE.Vector3(), new THREE.Quaternion(), s);
      hb.scale.set(1 / s.x, 1 / s.y, 1 / s.z); hb.position.y = hs * .5 / Math.max(s.y, 1e-9); hb.name = 'head-proxy'; noCast(hb); A.headPivot.add(hb); }
    if (pi >= 0) A.hips = objs[pi];
    const keyMap = {}, names = A.clips;
    const clipOf = k => { if (k == null) return null; if (keyMap[k] !== undefined) return keyMap[k];
      const want = (o.clips && o.clips[k]) || (names.includes(k) ? k : guessClip(k, names));
      const c = want ? lib.find(c => c.name === want && c.tracks.length) : null;
      if (!c && k !== 'talk') console.warn(`[vibe-assets] kit.actor ${a.id}: no clip for '${k}'` + (want ? ` ('${want}' not found)` : '') + ` (has: ${names.join(', ') || 'none'})`);
      return (keyMap[k] = c || null); };
    const P1 = objs.map(() => [new THREE.Vector3(), new THREE.Quaternion(), new THREE.Vector3()]), _v = new THREE.Vector3(), _q = new THREE.Quaternion();
    function applyClip(c, t, wt) {                 // wt = 1: set; else blend toward this clip
      if (!c) return; const tt = ((t % c.dur) + c.dur) % c.dur;
      c.tracks.forEach(tr => { const b = objs[tr.node];
        if (tr.path === 'rotation') { sampleTrack(tr, tt, _q); wt >= 1 ? b.quaternion.copy(_q) : b.quaternion.slerp(_q, wt); }
        else { sampleTrack(tr, tt, _v); if (tr.path === 'translation' && tr.node === moverIdx && o.inPlace !== false) { _v.x = rest[tr.node][0].x; _v.z = rest[tr.node][0].z; }
          const dst = tr.path === 'translation' ? b.position : b.scale; wt >= 1 ? dst.copy(_v) : dst.lerp(_v, wt); } }); }
    function restPose() { objs.forEach((b, i) => { b.position.copy(rest[i][0]); b.quaternion.copy(rest[i][1]); b.scale.copy(rest[i][2]); }); }
    const blend = o.blend ?? .25;
    A.act = (T, steps) => {
      const pf = STYLES[state.style] && STYLES[state.style].poseFps; if (pf) T = Math.floor(T * pf + 1e-6) / pf;   // PS1-style stepped posing like kit rigs
      const list = (steps || [[0, 'idle']]).map(s => typeof s === 'string' ? [0, s] : s).slice().sort((x, y) => x[0] - y[0]);
      let i = -1; list.forEach((s, k) => { if (s[0] <= T) i = k; }); if (i < 0) i = 0;
      const cur = list[i], prev = list[i - 1], talkNow = A.talking && (cur[1] === 'idle' || cur[1] == null) && clipOf('talk');
      restPose();
      const curClip = talkNow ? clipOf('talk') : clipOf(cur[1]), tc = T - cur[0] + ((cur[2] && cur[2].offset) || 0);
      const f = prev && blend > 0 ? Math.min(1, Math.max(0, (T - cur[0]) / blend)) : 1;
      if (f < 1) { applyClip(clipOf(prev[1]), T - prev[0] + ((prev[2] && prev[2].offset) || 0), 1); applyClip(curClip, tc, f); } else applyClip(curClip, tc, 1);
      if (A.talking && !talkNow && A.headPivot && cur[1] === 'idle') {                 // no talk clip: a small nod while the voice plays
        const lv = A.voiceLevel == null ? .6 : Math.min(1, A.voiceLevel * 3); A.headPivot.rotateX(Math.sin(T * 9) * .06 * lv); A.headPivot.rotateY(Math.sin(T * 3.7) * .04 * lv); }
      skinNow(); return A; };
    A.pose = (T, key, t0 = 0) => A.act(T, [[t0, key]]);
    A.steps = o.act || null; A.ok = true;
    A.act(0, A.steps);
    return A;
  }
  function updateActors(time) { actors.forEach(A => { if (A.ok && A.steps && A.root.parent) A.act(time, A.steps); }); }
  // ---------------- environment life: wind, cloud shadows, birds, motes, leaves, fireflies, ground wisps ----------------
  // auto per set + variant in buildScene; kit.ambience(false) before buildScene turns it off; kit.ambience({ wind, clouds, birds, motes, leaves, fireflies, wisps, snow, rain })
  const ambOpt = { auto: true }, env = { wind: 0, birds: null, objs: [] };
  const AMB = {   // what each set gets by default (variant adjusts below)
    canyon: { wind: 1.2, clouds: .4, birds: 3, wisps: 1, motes: .5 }, city: { wind: .6, clouds: .35, birds: 6, motes: .4 },
    office: { wind: 0, clouds: 0, motes: .8 }, forest: { wind: 1, clouds: .45, birds: 5, leaves: 1, motes: .6 },
    soi: { wind: .5, clouds: .35, birds: 7, motes: .5 }, site: { wind: 1, clouds: .4, birds: 3, wisps: .8, motes: .4 } };
  function ambience(a, variant) {
    if (a === false) { ambOpt.auto = false; return; }
    if (a && typeof a === 'object') { Object.assign(ambOpt, a); a = sceneInfo && sceneInfo.name; variant = sceneInfo && sceneInfo.variant; }
    const rainy = variant === 'rain', base = { ...(AMB[a] || {}) }, night = variant === 'night' || rainy, snow = variant === 'snow', golden = variant === 'golden';
    if (rainy) base.rain = base.rain || 1;
    if (night) { base.clouds = 0; base.birds = 0; base.motes = 0; if (a === 'forest') base.fireflies = 1; base.leaves = (base.leaves || 0) * .4; }
    if (snow) { base.snow = 1; base.leaves = 0; base.birds = 0; base.wisps = base.wisps ? 1 : .6; base.wispColor = '#f4f8fc'; base.motes = 0; }
    if (golden) { base.clouds = (base.clouds || 0) * .7; base.motes = (base.motes || 0) * 1.6; }
    const o = { ...base, ...Object.fromEntries(Object.entries(ambOpt).filter(([k]) => k !== 'auto')) };
    env.wind = o.wind ?? 0; U.uCloud.value = STYLES[state.style] && STYLES[state.style].lowRes ? (o.clouds || 0) * .6 : (o.clouds || 0);
    env.objs.forEach(x => x.removeFromParent()); env.objs = [];                      // re-applying replaces the previous ambience
    const add = (n, k, extra = {}) => { if (k > 0) env.objs.push(VFX[n]({ t: 0, dur: 1, s: 1, k, at: [0, 0, 0], ...extra }).obj); };
    add('motes', o.motes, golden ? { color: '#ffe0a8' } : {}); add('leaves', o.leaves); add('fireflies', o.fireflies); add('wisps', o.wisps, o.wispColor ? { color: o.wispColor } : {});
    if (o.snow) add('snowfall', o.snow); if (o.rain) add('rain', o.rain);
    if (env.birds) env.birds.removeFromParent(); env.birds = o.birds ? makeBirds(o.birds) : null;
  }
  // a small flock gliding and flapping in wide circles high around the camera (stateless: angle = f(time))
  function makeBirds(n) {
    const g = new THREE.Group(), bm = new THREE.MeshBasicMaterial({ color: '#2b2a2e', side: THREE.DoubleSide }); g.userData.list = [];
    const wingG = new THREE.BufferGeometry(); wingG.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -.12, 0, 0, .12, .55, .05, 0], 3));
    for (let i = 0; i < n; i++) { const b = new THREE.Group(), body = new THREE.Mesh(new THREE.BoxGeometry(.1, .08, .38), bm); b.add(body);
      const L = new THREE.Mesh(wingG, bm), R = new THREE.Mesh(wingG, bm); R.scale.x = -1; b.add(L, R); g.add(b);
      g.userData.list.push({ b, L, R, ph: rnd() * 6.28, r: 24 + rnd() * 14, h: 8 + rnd() * 5, sp: .05 + rnd() * .03, off: rnd() * .5 }); }
    g.traverse(m => noCast(m)); world.add(g); return g;
  }
  const _bp = new THREE.Vector3();
  function updateEnv(time) {
    U.uTime.value = time;
    U.uWind.value = env.wind * (.75 + .25 * Math.sin(time * .37) + .7 * Math.max(0, Math.sin(time * .21 + 1)) ** 6);   // steady breeze + occasional gusts
    if (!env.birds) return;
    env.birds.userData.list.forEach(B => { const a = time * B.sp + B.ph, cx = camera.position.x, cz = camera.position.z;
      B.b.position.set(cx + Math.cos(a) * B.r, B.h + Math.sin(time * .7 + B.ph) * 1.2, cz + Math.sin(a) * B.r);
      _bp.set(cx + Math.cos(a + .01) * B.r, B.b.position.y, cz + Math.sin(a + .01) * B.r); B.b.lookAt(_bp);
      const glide = Math.sin(time * .9 + B.ph) > .4, f = glide ? .15 : Math.sin(time * 13 + B.ph * 3) * .8;   // flap bursts, then glide
      B.L.rotation.z = f; B.R.rotation.z = -f; B.b.rotation.z += Math.sin(a) * .15; });
  }
  function applyFog() { const st = STYLES[state.style]; U.uFogNear.value = st.fog[0] * state.fogScale; U.uFogFar.value = st.fog[1] * state.fogScale; }

  // ---------------- faces: layered brows + eyes + mouth on a 16x16 grid ----------------
  // An expression picks one of each layer; blinking, eye direction and talking override layers per frame.
  const EXPR = {
    deadpan: { brow: 'flat', eyes: 'half', mouth: 'line' },
    panic:   { brow: 'sad', eyes: 'wide', mouth: 'gasp', flush: true },
    sideEye: { brow: 'oneup', eyes: 'half', mouth: 'side', look: -1 },
    idle:    { brow: 'flat',  eyes: 'open', mouth: 'line' },
    smug:    { brow: 'smug',  eyes: 'half', mouth: 'smirk' },
    happy:   { brow: 'flat',  eyes: 'arc',  mouth: 'smile' },
    laugh:   { brow: 'flat',  eyes: 'arc',  mouth: 'laugh' },
    shocked: { brow: 'high',  eyes: 'wide', mouth: 'gasp' },
    angry:   { brow: 'angry', eyes: 'open', mouth: 'teeth', flush: true },
    sad:     { brow: 'sad',   eyes: 'open', mouth: 'frown' },
    think:   { brow: 'oneup', eyes: 'open', mouth: 'side', look: 1 },
    wink:    { brow: 'flat',  eyes: 'wink', mouth: 'smile' }
  };
  const FACES = Object.keys(EXPR);
  const MOUTHS = ['closed', 'small', 'open', 'wide', 'oo'];           // talking shapes (visemes)
  function drawFace(g, kind, o = {}) {
    const e = EXPR[kind] || EXPR.idle, look = o.look ?? e.look ?? 0, blink = o.blink && e.eyes !== 'arc';
    const px = (c, x, y, w = 1, h = 1) => { g.fillStyle = c; g.fillRect(x, y, w, h); }, B = '#2a1a10', K = '#1a1a1a', M = '#7a3b30', D = '#5a1a14', W = '#fff', T = '#c0392b';
    px('rgba(0,0,0,.18)', 7, 6, 2, 4);                                  // nose shade
    ({ flat: () => { px(B, 3, 3, 4); px(B, 10, 3, 4); }, smug: () => { px(B, 3, 4, 4); px(B, 10, 3, 4); }, high: () => { px(B, 3, 2, 4); px(B, 10, 2, 4); },
       angry: () => { px(B, 3, 4, 2); px(B, 5, 5, 2); px(B, 11, 4, 2); px(B, 9, 5, 2); }, sad: () => { px(B, 4, 4, 2); px(B, 3, 5); px(B, 10, 4, 2); px(B, 12, 5); },
       oneup: () => { px(B, 3, 4, 4); px(B, 10, 2, 4); } })[e.brow]();
    const arc = x => { px(K, x, 6); px(K, x + 1, 5, 2); px(K, x + 3, 6); };
    const openEye = (x, y, h) => { px(W, x, y, 3, h); px(K, x + 1 + look, y + (h > 1 ? 1 : 0)); };
    if (blink) { px(K, 3, 6, 3); px(K, 10, 6, 3); }
    else ({ open: () => { openEye(3, 5, 1); openEye(10, 5, 1); }, wide: () => { openEye(3, 4, 3); openEye(10, 4, 3); }, half: () => { px(K, 3, 6, 3); px(K, 10, 6, 3); px(K, 4 + Math.max(0, look), 5); px(K, 11 + Math.max(0, look), 5); },
       arc: () => { arc(3); arc(10); }, wink: () => { openEye(3, 5, 1); arc(10); } })[e.eyes]();
    const m = o.mouth || e.mouth;
    ({ line: () => px(M, 6, 13, 4), smirk: () => { px(M, 5, 13, 6); px(M, 11, 12); }, smile: () => { px(M, 5, 12); px(M, 6, 13, 4); px(M, 10, 12); },
       laugh: () => { px(D, 5, 12, 6, 3); px(W, 5, 12, 6); }, gasp: () => { px(D, 6, 12, 4, 4); px(T, 7, 14, 2, 2); }, teeth: () => { px(D, 5, 13, 6, 2); px(W, 5, 13, 6); },
       frown: () => { px(M, 6, 13, 4); px(M, 5, 14); px(M, 10, 14); }, side: () => px(M, 7, 13, 4),
       closed: () => px(M, 6, 13, 4), small: () => px(D, 6, 12, 4, 2), open: () => { px(D, 5, 12, 6, 3); px(T, 6, 14, 4); },
       wide: () => { px(D, 4, 12, 8, 3); px(W, 4, 12, 8); px(T, 6, 14, 4); }, oo: () => { px(D, 7, 11, 2, 4); px(D, 6, 12, 4, 2); } })[m]();
  }
  // wrap: 64x32 around a sphere (u=0.25 faces +z → front block x 8..24); flat: 16x16 on a box side or disc.
  // Textures are made on first use and cached per (expression, mouth, blink, look).
  function faceSet(o, wrap) {
    const cache = new Map();
    return key => {
      if (cache.has(key)) return cache.get(key);
      const [kind, mouth, blink, look] = key.split('|'), skin = (EXPR[kind] || {}).flush ? o.angrySkin || '#d9826e' : o.skin;
      const fo = { mouth: mouth || undefined, blink: blink === '1', look: look === '' ? undefined : +look };
      const t = wrap ? tex(64, 32, g => { g.fillStyle = skin; g.fillRect(0, 0, 64, 32);
          if (o.hair) { g.fillStyle = o.hair; g.fillRect(0, 0, 64, 9); g.fillRect(34, 0, 28, 20); }
          g.fillStyle = 'rgba(0,0,0,.15)'; g.fillRect(4, 9, 3, 12); g.fillRect(25, 9, 3, 12);
          g.translate(8, 9); drawFace(g, kind, fo); if (o.moustache) { g.fillStyle = o.hair || '#333'; g.fillRect(4, 10, 8, 2); } })
        : tex(16, 16, g => { if (!o.faceDecal) { g.fillStyle = skin; g.fillRect(0, 0, 16, 16); } if (o.hair && !o.noHairBand) { g.fillStyle = o.hair; g.fillRect(0, 0, 16, 2); }
          drawFace(g, kind, fo); if (o.moustache) { g.fillStyle = o.hair || '#333'; g.fillRect(4, 10, 8, 2); } });
      t.userData.crisp = true; cache.set(key, t); return t;   // faces stay pixel-sharp in every style
    };
  }
  // per-frame face: blink every ~3.3 s, mouth cycles through visemes ~10x/s while talking
  const hash = n => { n = Math.sin(n * 127.1) * 43758.5453; return n - Math.floor(n); };
  function updateFace(R, T) {
    const blink = ((T + R.id * 1.37) % 3.3) < .12;
    let mouth = '';
    if (R.voiceLevel != null) { const v = R.voiceLevel; mouth = v < .08 ? 'closed' : v < .25 ? 'small' : v < .5 ? 'open' : 'wide'; if (v >= .08 && hash(Math.floor(T * 12) + R.id) > .85) mouth = 'oo'; }
    else if (R.talking) { const k = Math.floor(T * 10), hv = hash(k + R.id * 17); mouth = (k % 5 === 4) ? 'closed' : MOUTHS[1 + Math.floor(hv * 4)]; }
    const key = `${R.expr}|${mouth}|${blink ? 1 : 0}|${R.lookDir ?? ''}`;
    if (key !== R._faceKey) { R._faceKey = key; R.faceMat.uniforms.map.value = R.faces(key); }
  }

  function topTex(kind, color) {
    return tex(16, 16, g => { g.fillStyle = color; g.fillRect(0, 0, 16, 16);
      if (kind === 'vest') { g.fillStyle = '#f4f4f0'; g.fillRect(0, 6, 16, 2); g.fillRect(0, 11, 16, 2); }
      if (kind === 'shirt') { g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(7, 0, 1, 16); g.fillRect(3, 5, 3, 3); g.fillRect(10, 5, 3, 3); }
      if (kind === 'suit') { g.fillStyle = '#f2f2f2'; g.beginPath(); g.moveTo(5, 0); g.lineTo(8, 8); g.lineTo(11, 0); g.fill(); g.fillStyle = '#b02a2a'; g.fillRect(7, 1, 2, 8); }
      if (kind === 'hoodie') { g.fillStyle = 'rgba(0,0,0,.2)'; g.fillRect(4, 10, 8, 4); g.fillStyle = '#eee'; g.fillRect(6, 0, 1, 5); g.fillRect(9, 0, 1, 5); }
    });
  }

  // ---------------- characters ----------------
  // every rig exposes: root, hips, torso, headPivot, L/R.arm.{sh,el}, L/R.leg.{hp,kn}, hipY, sitY, faceMat, faces
  const RIGS = ['human', 'chibi', 'block', 'paper', 'psx'];
  const billboards = [], rigs = [];
  // soft contact shadow under every character (keeps feet grounded, crisp in every style)
  const blobTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
    const gr = g.createRadialGradient(32, 32, 4, 32, 32, 31); gr.addColorStop(0, 'rgba(0,0,0,.55)'); gr.addColorStop(.6, 'rgba(0,0,0,.28)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();
  const blobMat = new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
  // ---------------- mesh rigs from skinned GLB base meshes (rig: 'psx') ----------------
  // assets/models/*.glb are inlined by scripts/build.py into MODELS. The model is re-posed to the kit's rest pose (limbs down) and
  // skinned to the kit's own joints with the GLB's weights, so it bends smoothly at shoulders, elbows, hips and knees and every pose works.
  const MODELS = /*@MODELS*/{};
  const meshCache = {};
  function meshModel(name) {
    if (meshCache[name]) return meshCache[name];
    if (!MODELS[name]) throw new Error(`model '${name}' is not in this page: build it with scripts/build.py (models: ${Object.keys(MODELS).join(', ') || 'none'})`);
    const bin = Uint8Array.from(atob(MODELS[name]), c => c.charCodeAt(0)), jl = new DataView(bin.buffer).getUint32(12, true);
    const G = JSON.parse(new TextDecoder().decode(bin.subarray(20, 20 + jl))), B = 28 + jl;
    const N = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, TA = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
    const acc = i => { const a = G.accessors[i], v = G.bufferViews[a.bufferView], C = TA[a.componentType], n = N[a.type], es = C.BYTES_PER_ELEMENT;
      const st = (v.byteStride || n * es) / es, s0 = B + (v.byteOffset || 0) + (a.byteOffset || 0);
      const src = new C(bin.buffer.slice(s0, s0 + ((a.count - 1) * st + n) * es)), out = new Float32Array(a.count * n), k = a.normalized ? 2 ** (8 * es) - 1 : 1;
      for (let i = 0; i < a.count; i++) for (let c = 0; c < n; c++) out[i * n + c] = src[i * st + c] / k;
      return out; };
    const W = [], local = n => n.matrix ? new THREE.Matrix4().fromArray(n.matrix) : new THREE.Matrix4().compose(
      new THREE.Vector3(...(n.translation || [0, 0, 0])), new THREE.Quaternion(...(n.rotation || [0, 0, 0, 1])), new THREE.Vector3(...(n.scale || [1, 1, 1])));
    const walk = (i, pm) => { W[i] = pm.clone().multiply(local(G.nodes[i])); (G.nodes[i].children || []).forEach(c => walk(c, W[i])); };
    G.scenes[G.scene || 0].nodes.forEach(i => walk(i, new THREE.Matrix4()));
    const sn = G.nodes.find(n => n.mesh != null && n.skin != null), skin = G.skins[sn.skin], ibm = acc(skin.inverseBindMatrices);
    const JM = skin.joints.map((j, k) => W[j].clone().multiply(new THREE.Matrix4().fromArray(ibm, k * 16)));
    // bone name → kit joint: '<side>.sh' etc. Side is decided by where the bone sits (kit L = −x), not by its name
    const bone = skin.joints.map(j => { const b = (G.nodes[j].name || '').replace(/_\d+$/, ''), p = new THREE.Vector3().setFromMatrixPosition(W[j]);
      return { base: b.replace(/_[lr]$/, ''), p }; });
    const P = [], Wt = [], Jn = [], I = [], v = new THREE.Vector3(), t = new THREE.Vector3();
    sn.mesh != null && G.meshes[sn.mesh].primitives.forEach(pr => {
      const pos = acc(pr.attributes.POSITION), jo = acc(pr.attributes.JOINTS_0), we = acc(pr.attributes.WEIGHTS_0), off = P.length / 3;
      for (let i = 0; i < pos.length / 3; i++) { t.set(0, 0, 0);
        for (let k = 0; k < 4; k++) { const w = we[i * 4 + k]; if (w > 0) t.addScaledVector(v.fromArray(pos, i * 3).applyMatrix4(JM[jo[i * 4 + k]]), w); }
        P.push(t.x, t.y, t.z); for (let k = 0; k < 4; k++) { Jn.push(jo[i * 4 + k]); Wt.push(we[i * 4 + k]); } }
      const ix = pr.indices != null ? acc(pr.indices) : Float32Array.from({ length: pos.length / 3 }, (_, i) => i);
      ix.forEach(i => I.push(i + off)); });
    // stand it up: feet on y = 0, 1.8 units tall, pelvis over the origin, facing +z (toes point forward)
    let y0 = Infinity, y1 = -Infinity; for (let i = 1; i < P.length; i += 3) { y0 = Math.min(y0, P[i]); y1 = Math.max(y1, P[i]); }
    const S = 1.8 / (y1 - y0), pel = bone.find(b => b.base === 'pelvis').p.clone(), toFeet = new THREE.Vector3();
    const fix = q => q.set((q.x - pel.x) * S, (q.y - y0) * S, (q.z - pel.z) * S);
    for (let i = 0; i < P.length; i += 3) { fix(v.fromArray(P, i)).toArray(P, i); }
    bone.forEach(b => fix(b.p));
    bone.forEach((b, k) => { if (b.base !== 'foot') return; for (let i = 0; i < P.length / 3; i++) if (Jn[i * 4] === k && Wt[i * 4] > .5) toFeet.add(v.fromArray(P, i * 3).sub(b.p)); });
    if (toFeet.z < 0) { for (let i = 0; i < P.length; i += 3) { P[i] = -P[i]; P[i + 2] = -P[i + 2]; } bone.forEach(b => { b.p.x = -b.p.x; b.p.z = -b.p.z; }); }
    const KEY = { pelvis: 'hips', spine_01: 'torso', spine_02: 'torso', neck: 'torso', clavicle: 'torso', head: 'head',
      upper_arm: 'sh', lower_arm: 'el', hand: 'el', thigh: 'hp', calf: 'kn', foot: 'ank' };
    bone.forEach(b => { const k = KEY[b.base] || 'torso'; b.key = ['sh', 'el', 'hp', 'kn', 'ank'].includes(k) ? (b.p.x < 0 ? 'L.' : 'R.') + k : k; });
    const at = (base, side) => bone.find(b => b.base === base && (!side || b.key[0] === side)).p;
    // T-pose → kit rest pose (limbs hanging straight down): turn each limb about its root, blended by how much each vertex follows that limb
    const down = new THREE.Vector3(0, -1, 0), q = new THREE.Quaternion(), I4 = new THREE.Quaternion();
    for (const [side, root, tip, keys] of [['L', 'upper_arm', 'hand', ['sh', 'el']], ['R', 'upper_arm', 'hand', ['sh', 'el']], ['L', 'thigh', 'foot', ['hp', 'kn', 'ank']], ['R', 'thigh', 'foot', ['hp', 'kn', 'ank']]]) {
      const o0 = at(root, side).clone(), rot = new THREE.Quaternion().setFromUnitVectors(at(tip, side).clone().sub(o0).normalize(), down), ks = keys.map(k => side + '.' + k);
      for (let i = 0; i < P.length / 3; i++) { let w = 0; for (let k = 0; k < 4; k++) if (ks.includes(bone[Jn[i * 4 + k]].key)) w += Wt[i * 4 + k];
        if (w > 0) v.fromArray(P, i * 3).sub(o0).applyQuaternion(q.slerpQuaternions(I4, rot, Math.min(1, w))).add(o0).toArray(P, i * 3); }
      bone.forEach(b => { if (ks.includes(b.key)) b.p.sub(o0).applyQuaternion(rot).add(o0); });
    }
    // every triangle goes to the bone that pulls hardest on its three corners
    const tris = []; for (let i = 0; i < I.length; i += 3) { const sum = new Map();
      for (let c = 0; c < 3; c++) for (let k = 0; k < 4; k++) { const j = Jn[I[i + c] * 4 + k]; sum.set(j, (sum.get(j) || 0) + Wt[I[i + c] * 4 + k]); }
      let best = 0, bw = -1; sum.forEach((w, j) => { if (w > bw) { bw = w; best = j; } }); tris.push({ i, bone: bone[best] }); }
    const J = { hips: at('pelvis'), torso: at('spine_01'), head: at('head') };
    for (const s of ['L', 'R']) J[s + '.wrist'] = at('hand', s);
    for (const s of ['L', 'R']) {   // palm = centre of the hand's own triangles, so a held prop lands in the fist, not at the wrist beside it
      const c = new THREE.Vector3(), w = new THREE.Vector3(); let n = 0;
      for (const t of tris) if (t.bone.base === 'hand' && t.bone.key[0] === s) for (let k = 0; k < 3; k++) { c.add(w.fromArray(P, I[t.i + k] * 3)); n++; }
      J[s + '.palm'] = n ? c.divideScalar(n) : J[s + '.wrist'].clone(); }
    for (const s of ['L', 'R']) Object.assign(J, { [s + '.sh']: at('upper_arm', s), [s + '.el']: at('lower_arm', s), [s + '.hp']: at('thigh', s), [s + '.kn']: at('calf', s), [s + '.ank']: at('foot', s) });
    return (meshCache[name] = { P, I, tris, J, Jn, Wt, bone });
  }

  function makeCharacter(o = {}) {
    o = Object.assign({ rig: 'human', skin: '#dca47c', hair: '#3a2618', top: 'vest', topColor: '#1fa89a', sleeve: '#f2efe8', pants: '#3b4552', shoes: '#4a3020', hat: 'hard', hatColor: '#ffcf2e', scale: 1 }, o.rig === 'psx' ? { hat: 'none', noHairBand: true, faceDecal: true } : {}, o);
    const R = { opts: o, root: new THREE.Group() }; cast.add(R.root);
    const flatRig = o.rig === 'paper', P = flatRig ? { unlit: true } : { rim: 1, wrap: .3 }, PS = flatRig ? P : { rim: 1, wrap: .5, sss: [.32, .12, .06] };
    const skin = mat(o.skin, null, PS), shirt = mat(o.sleeve, null, P), pants = mat(o.pants, null, P), shoe = mat(o.shoes, null, P), hatM = mat(o.hatColor, null, P),
      top = mat('#ffffff', topTex(o.top, o.topColor), P), black = mat('#141414', null, P);
    R.faces = faceSet(o, o.rig === 'human' || o.rig === 'chibi'); R.faceMat = mat('#ffffff', R.faces('idle|||'), PS);
    R.id = rigs.length; R.name = o.name; R.expr = 'idle'; R.talking = false; R.lookDir = undefined; rigs.push(R);
    const M = o.rig === 'psx' ? meshModel('psx-' + (o.body || 'male')) : null;
    const D = M ? { hipY: M.J.hips.y, sitY: M.J.hips.y * .52 } : { human: { hipY: .96, sitY: .5 }, chibi: { hipY: .56, sitY: .3 }, block: { hipY: .72, sitY: .38 }, paper: { hipY: .7, sitY: .36 } }[o.rig];
    Object.assign(R, D);
    R.hips = joint(0, R.hipY, 0, R.root);
    const round = o.rig === 'chibi';   // chibi: smooth, rounded parts (capsule limbs) so it reads as a 3D toy, not stacked facets
    const limbs = (sh, len1, len2, r, m1, m2, hand, flatL) => {
      if (round) part(new THREE.CapsuleGeometry(r, len1, 6, 16), m1, 0, -len1 / 2, 0, sh, { smooth: true });
      else if (flatL) { part(new THREE.BoxGeometry(r * 2, len1, .01), m1, 0, -len1 / 2, 0, sh, { noOutline: true }); }
      else if (o.rig === 'block') part(new THREE.BoxGeometry(r * 2, len1, r * 2), m1, 0, -len1 / 2, 0, sh);
      else part(new THREE.CylinderGeometry(r, r * .85, len1, 6), m1, 0, -len1 / 2, 0, sh);
      const el = joint(0, -len1, 0, sh);
      if (hand) el.userData.grip = new THREE.Vector3(0, -len2 - (o.rig === 'chibi' ? 0 : .05), 0);
      if (round) part(new THREE.CapsuleGeometry(r * .85, len2, 6, 16), m2, 0, -len2 / 2, 0, el, { smooth: true });
      else if (flatL) part(new THREE.BoxGeometry(r * 2, len2, .01), m2, 0, -len2 / 2, 0, el, { noOutline: true });
      else if (o.rig === 'block') part(new THREE.BoxGeometry(r * 1.9, len2, r * 1.9), m2, 0, -len2 / 2, 0, el);
      else part(new THREE.CylinderGeometry(r * .8, r * .7, len2, 6), m2, 0, -len2 / 2, 0, el);
      if (hand) hand(el, len2);
      return el;
    };
    const mkArm = (side, x, y, l1, l2, r, sleeve, fore, hand, flatL) => { const sh = joint(side * x, y, 0, R.torso); const el = limbs(sh, l1, l2, r, sleeve, fore, hand, flatL); return { sh, el }; };
    const mkLeg = (side, x, l1, l2, r, m, foot, flatL) => {
      const hp = joint(side * x, -.04, 0, R.hips); const kn = limbs(hp, l1, l2, r, m, m, foot, flatL);
      const ank = joint(0, -l2, 0, kn);                                  // ankle: the foot pivots here (flat on the ground while the shin rolls over it)
      kn.children.filter(c => c.isMesh && c.position.y <= -l2 + 1e-3).forEach(f => { kn.remove(f); f.position.y += l2; ank.add(f); });
      return { hp, kn, ank, l1, l2, side }; };
    const addHat = (y, r, sx = 1) => {
      const q = round ? 4 : 1, sm = { smooth: round };   // chibi: 4× the segments, smooth normals
      if (o.hat === 'hard') { part(new THREE.SphereGeometry(r, 8 * q, 3 * q, 0, Math.PI * 2, 0, Math.PI / 2).scale(1, .95, 1.1), hatM, 0, y, 0, R.headPivot, sm); part(new THREE.CylinderGeometry(r * 1.2, r * 1.2, r * .16, 8 * q).scale(1, 1, 1.15), hatM, 0, y + .005, r * .2, R.headPivot, sm); }
      if (o.hat === 'cowboy') { part(new THREE.CylinderGeometry(r * .72, r * .88, r, 8 * q), hatM, 0, y + r * .55, 0, R.headPivot, sm); part(new THREE.CylinderGeometry(r * 1.75, r * 1.75, r * .16, 10 * q), hatM, 0, y + .02, 0, R.headPivot, sm); }
      if (o.hat === 'cap') { part(new THREE.SphereGeometry(r * 1.02, 8 * q, 3 * q, 0, Math.PI * 2, 0, Math.PI / 2), hatM, 0, y - r * .1, 0, R.headPivot, sm); part(new THREE.BoxGeometry(r * 1.2, r * .1, r), hatM, 0, y - r * .05, r * 1.1, R.headPivot); }
    };

    if (o.rig === 'human') {
      part(new THREE.CylinderGeometry(.17, .15, .2, 8).scale(1, 1, .65), pants, 0, 0, 0, R.hips);
      R.torso = joint(0, .1, 0, R.hips);
      const belly = o.belly ? [.21, .21, .85] : [.23, .165, .62];
      part(new THREE.CylinderGeometry(belly[0], belly[1], .52, 8).scale(1, 1, belly[2]), top, 0, .27, 0, R.torso);
      part(new THREE.CylinderGeometry(.05, .055, .09, 6), skin, 0, .57, 0, R.torso);
      R.headPivot = joint(0, .6, 0, R.torso);
      part(new THREE.SphereGeometry(.11, 8, 6).scale(.92, 1.18, 1.02), R.faceMat, 0, .12, .01, R.headPivot);
      addHat(.17, .125);
      const hand = (el, l) => part(new THREE.BoxGeometry(.07, .1, .04), skin, 0, -l - .05, 0, el);
      R.L = { arm: mkArm(-1, .25, .5, .29, .26, .055, shirt, skin, hand) }; R.R = { arm: mkArm(1, .25, .5, .29, .26, .055, shirt, skin, hand) };
      [R.L.arm, R.R.arm].forEach(a => part(new THREE.SphereGeometry(.065, 6, 4), shirt, 0, 0, 0, a.sh));
      const foot = (el, l) => part(new THREE.BoxGeometry(.1, .08, .24), shoe, 0, -l - .03, .04, el);
      R.L.leg = mkLeg(-1, .095, .44, .43, .08, pants, foot); R.R.leg = mkLeg(1, .095, .44, .43, .08, pants, foot);
    }
    if (o.rig === 'chibi') {
      R.torso = joint(0, 0, 0, R.hips);
      part(new THREE.SphereGeometry(.3, 32, 24).scale(1, 1.15, .85), top, 0, .26, 0, R.torso, { smooth: true });
      R.headPivot = joint(0, .58, 0, R.torso);
      part(new THREE.SphereGeometry(.34, 40, 30), R.faceMat, 0, .3, 0, R.headPivot, { smooth: true });
      addHat(.42, .36);
      const hand = (el, l) => part(new THREE.SphereGeometry(.06, 16, 12), skin, 0, -l, 0, el, { smooth: true });
      R.L = { arm: mkArm(-1, .3, .42, .17, .15, .045, shirt, skin, hand) }; R.R = { arm: mkArm(1, .3, .42, .17, .15, .045, shirt, skin, hand) };
      const foot = (el, l) => part(new THREE.SphereGeometry(.1, 20, 14).scale(1, .6, 1.4), shoe, 0, -l, .04, el, { smooth: true });
      R.L.leg = mkLeg(-1, .12, .26, .24, .06, pants, foot); R.R.leg = mkLeg(1, .12, .26, .24, .06, pants, foot);
    }
    if (o.rig === 'block') {
      R.torso = joint(0, 0, 0, R.hips);
      part(new THREE.BoxGeometry(.5, .62, .3), top, 0, .3, 0, R.torso);
      R.headPivot = joint(0, .62, 0, R.torso);
      part(new THREE.BoxGeometry(.44, .44, .4), [skin, skin, skin, skin, R.faceMat, skin], 0, .23, 0, R.headPivot);
      if (o.hat !== 'none') { part(new THREE.BoxGeometry(.5, .14, .46), hatM, 0, .5, 0, R.headPivot); if (o.hat !== 'cowboy') part(new THREE.BoxGeometry(.54, .04, .58), hatM, 0, .44, .06, R.headPivot); else part(new THREE.BoxGeometry(.8, .04, .7), hatM, 0, .44, 0, R.headPivot); }
      const hand = (el, l) => part(new THREE.BoxGeometry(.13, .1, .13), skin, 0, -l - .05, 0, el);
      R.L = { arm: mkArm(-1, .33, .55, .3, .26, .07, shirt, shirt, hand) }; R.R = { arm: mkArm(1, .33, .55, .3, .26, .07, shirt, shirt, hand) };
      const foot = (el, l) => part(new THREE.BoxGeometry(.18, .08, .26), shoe, 0, -l - .03, .04, el);
      R.L.leg = mkLeg(-1, .13, .36, .33, .085, pants, foot); R.R.leg = mkLeg(1, .13, .36, .33, .085, pants, foot);
    }
    if (M) {   // 'psx': low-poly GLB base mesh cut into rigid pieces, coloured by body part (no texture needed)
      const J = M.J, jp = {}, put = (k, parentKey, parent) => { const p = J[k].clone().sub(J[parentKey]); return (jp[k] = joint(p.x, p.y, p.z, parent)); };
      jp.hips = R.hips; R.torso = put('torso', 'hips', R.hips); R.headPivot = put('head', 'torso', R.torso);
      R.L = {}; R.R = {};
      for (const s of ['L', 'R']) {
        R[s].arm = { sh: put(s + '.sh', 'torso', R.torso) }; R[s].arm.el = put(s + '.el', s + '.sh', R[s].arm.sh);
        R[s].arm.el.userData.grip = J[s + '.palm'].clone().sub(J[s + '.el']);
        const hp = put(s + '.hp', 'hips', R.hips), kn = put(s + '.kn', s + '.hp', hp), ank = put(s + '.ank', s + '.kn', kn);
        R[s].leg = { hp, kn, ank, l1: J[s + '.kn'].distanceTo(J[s + '.hp']), l2: J[s + '.ank'].distanceTo(J[s + '.kn']), side: s === 'L' ? -1 : 1 };
      }
      // head box (head-local) decides hair vs face; triangles are grouped by material into one skinned mesh
      const hb = new THREE.Box3(), v = new THREE.Vector3(), tops = mat(o.topColor, null, P), hairM = o.hair ? mat(o.hair, null, P) : skin;
      M.tris.forEach(t => { if (t.bone.key === 'head') for (let c = 0; c < 3; c++) hb.expandByPoint(v.fromArray(M.P, M.I[t.i + c] * 3).sub(J.head)); });
      const hs = hb.getSize(new THREE.Vector3()), REG = { pelvis: pants, thigh: pants, calf: pants, foot: shoe, spine_01: tops, spine_02: tops, clavicle: tops, upper_arm: shirt, neck: skin, lower_arm: skin, hand: skin };
      const mats = [], byMat = new Map();
      M.tris.forEach(t => { const k = t.bone.key, c = new THREE.Vector3();
        for (let n = 0; n < 3; n++) c.add(v.fromArray(M.P, M.I[t.i + n] * 3)); c.divideScalar(3).sub(J[k]);
        let m = REG[t.bone.base] || tops;
        if (k === 'head') { const fy = (c.y - hb.min.y) / hs.y, fz = (c.z - hb.min.z) / hs.z; m = fy > .74 || (fz < .4 && fy > .3) ? hairM : skin; }
        if (!byMat.has(m)) { byMat.set(m, []); mats.push(m); } byMat.get(m).push(t.i); });
      // bones = the kit joints; each GLB bone's weight goes to the kit joint it maps to (best 4 per vertex, renormalised)
      const KEYS = ['hips', 'torso', 'head', 'L.sh', 'L.el', 'L.hp', 'L.kn', 'L.ank', 'R.sh', 'R.el', 'R.hp', 'R.kn', 'R.ank'];
      const bones = KEYS.map(k => k === 'head' ? R.headPivot : jp[k] || R[k]), nV = M.P.length / 3, si = new Uint16Array(nV * 4), sw = new Float32Array(nV * 4);
      for (let i = 0; i < nV; i++) { const acc = new Map();
        for (let k = 0; k < 4; k++) { const w = M.Wt[i * 4 + k]; if (w > 0) { const b = KEYS.indexOf(M.bone[M.Jn[i * 4 + k]].key); acc.set(b, (acc.get(b) || 0) + w); } }
        const top = [...acc].sort((x, y) => y[1] - x[1]).slice(0, 4), tot = top.reduce((q, x) => q + x[1], 0) || 1;
        top.forEach(([b, w], k) => { si[i * 4 + k] = b; sw[i * 4 + k] = w / tot; }); }
      const idx = []; let geo = new THREE.BufferGeometry();
      mats.forEach((m, mi) => { const l = byMat.get(m); geo.addGroup(idx.length, l.length * 3, mi); l.forEach(i => idx.push(M.I[i], M.I[i + 1], M.I[i + 2])); });
      geo.setAttribute('position', new THREE.Float32BufferAttribute(M.P, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(nV * 2), 2));
      geo.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); geo.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); geo.setIndex(idx);
      geo = flat(geo);   // faceted 'normal' + smooth 'normalS', like every kit part
      const body = new THREE.SkinnedMesh(geo, mats); body.frustumCulled = false; R.root.add(body);
      R.root.updateMatrixWorld(true); body.bind(new THREE.Skeleton(bones));   // bound in the rest pose: all joints unrotated
      R.body = body;
      // face: the kit's 16×16 face drawn as a decal (transparent background, only brows, eyes and mouth) just in front of the
      // cheeks at eye height, so the model's own head shows through and expressions, blinks and lip-sync all work
      // the card sits just in front of the head surface where the eyes and mouth land (found by casting rays from the front)
      const cx = hb.getCenter(new THREE.Vector3()).x, cy = hb.min.y + hs.y * .5, fw = hs.x * .74, ray = new THREE.Ray(), a = new THREE.Vector3(), b = new THREE.Vector3(), c3 = new THREE.Vector3(), hit = new THREE.Vector3();
      let fz = -Infinity;
      for (const [u, w] of [[4.5, 7], [11.5, 7], [8, 12]]) {          // eye and mouth texels of the 16×16 face
        ray.set(new THREE.Vector3(cx + (u / 16 - .5) * fw, cy + (.5 - w / 16) * fw, hb.max.z + 1), new THREE.Vector3(0, 0, -1));
        M.tris.forEach(t => { if (t.bone.key !== 'head') return; const g = n => v.fromArray(M.P, M.I[t.i + n] * 3).sub(J.head);
          a.copy(g(0)); b.copy(g(1)); c3.copy(g(2)); if (ray.intersectTriangle(a, b, c3, false, hit)) fz = Math.max(fz, hit.z); });
      }
      part(new THREE.PlaneGeometry(fw, fw), R.faceMat, cx, cy, (isFinite(fz) ? fz : hb.max.z) + hs.z * .03, R.headPivot, { noOutline: true });
      addHat(hb.min.y + hs.y * .78, hs.x * .56);
    }
    if (o.rig === 'paper') {   // flat cut-out puppet that always faces the camera (the "2D in 3D" Shorts look)
      const NO = { noOutline: true };
      R.torso = joint(0, 0, 0, R.hips);
      part(new THREE.CircleGeometry(.36, 16).scale(1, 1.22, 1), black, 0, .34, -.006, R.torso, NO);
      part(new THREE.CircleGeometry(.32, 16).scale(1, 1.22, 1), top, 0, .34, 0, R.torso, NO);
      R.headPivot = joint(0, .74, 0, R.torso);
      part(new THREE.CircleGeometry(.4, 18), black, 0, .3, .004, R.headPivot, NO);
      part(new THREE.CircleGeometry(.36, 18), R.faceMat, 0, .3, .01, R.headPivot, NO);
      if (o.hat === 'hard' || o.hat === 'cap') { part(new THREE.CircleGeometry(.36, 14, 0, Math.PI), hatM, 0, .46, .02, R.headPivot, NO); part(new THREE.PlaneGeometry(.9, .07), hatM, .05, .46, .021, R.headPivot, NO); }
      if (o.hat === 'cowboy') { part(new THREE.PlaneGeometry(.42, .3), hatM, 0, .7, .02, R.headPivot, NO); part(new THREE.PlaneGeometry(1.05, .07), hatM, 0, .55, .021, R.headPivot, NO); }
      const hand = (el, l) => part(new THREE.CircleGeometry(.05, 8), black, 0, -l, .002, el, NO);
      R.L = { arm: mkArm(-1, .3, .58, .26, .24, .022, black, black, hand, true) }; R.R = { arm: mkArm(1, .3, .58, .26, .24, .022, black, black, hand, true) };
      const foot = (el, l) => part(new THREE.CircleGeometry(.08, 8).scale(1.6, .7, 1), black, .04, -l, .002, el, NO);
      R.L.leg = mkLeg(-1, .1, .36, .32, .022, black, foot, true); R.R.leg = mkLeg(1, .1, .36, .32, .022, black, foot, true);
      R.flat = true; billboards.push(R);
    }
    R.face = kind => { R.expr = EXPR[kind] ? kind : 'idle'; return R; };          // expression; blink/talk are layered on in render()
    R.talk = on => { R.talking = !!on; return R; };
    R.look = dx => { R.lookDir = dx == null ? undefined : Math.max(-1, Math.min(1, Math.round(dx))); return R; };
    R.pose = (name, t = 0) => pose(R, name, t); R.act = (T, beats, o) => act(R, T, beats, o); R.carry = (prop, o) => carry(R, prop, o);
    R.react = (name, elapsed, opts) => react(R, name, elapsed, opts);
    R.reach = (side, target, pole) => reach(R, side, target, pole);
    R.handPosition = side => {
      const el = R[side].arm.el;
      return el.localToWorld(el.userData.grip.clone());
    };
    R.hold = (prop, grips) => {
      const result = {};
      for (const side of ['L', 'R']) {
        if (grips[side]) result[side] = R.reach(side, prop.localToWorld(new THREE.Vector3(...grips[side])));
      }
      return result;
    };
    R.at = (x, z, yaw = 0) => { R.root.position.set(x, 0, z); R.yaw = yaw; R.root.rotation.y = yaw; return R; };
    // normalise height so every rig fits the same camera framing (o.height in world units, hat included)
    R.pose('idle', 0); R.root.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(R.root), hgt = bb.max.y - bb.min.y;
    R.root.scale.multiplyScalar((o.height || 2.5) * o.scale / (hgt / R.root.scale.x) / R.root.scale.x);
    R.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), blobMat); R.blob.rotation.x = -Math.PI / 2; R.blob.renderOrder = 1; cast.add(noCast(R.blob));
    const bs = (o.height || 2.5) * o.scale * (o.rig === 'paper' ? .34 : .3); R.blob.scale.set(bs * 1.3, bs, 1);
    if (o.rig === 'paper') R.root.traverse(m => { if (m.isMesh) m.layers.set(1); });   // flat cut-outs cast no streaky sun shadow, only the contact blob
    R.yaw = 0; return R;
  }

  // Two-link arm IK in torso space. Preserve segment lengths outside the reach envelope.
  function reach(r, side, target, pole) {
    if (!['L', 'R'].includes(side)) throw new Error('reach side must be L or R');
    const {sh, el} = r[side].arm;
    const vector = v => v.isVector3 ? v.clone() : new THREE.Vector3(...v);
    const axis = sh.parent.worldToLocal(vector(target)).sub(sh.position);
    const a = el.position.length(), b = el.userData.grip.length(), distance = axis.length();
    const d = THREE.MathUtils.clamp(distance, Math.abs(a - b) + 1e-6, a + b - 1e-6);
    if (distance < 1e-8) axis.set(0, 0, 1); else axis.divideScalar(distance);
    const bend = vector(pole || [side === 'L' ? -.6 : .6, -1, -.25]);
    bend.addScaledVector(axis, -axis.dot(bend));
    if (bend.lengthSq() < 1e-8) bend.crossVectors(axis, new THREE.Vector3(0, 1, 0));
    if (bend.lengthSq() < 1e-8) bend.set(1, 0, 0);
    const x = (a * a - b * b + d * d) / (2 * d);
    const elbow = bend.setLength(Math.sqrt(Math.max(0, a * a - x * x))).addScaledVector(axis, x);
    const forearm = axis.multiplyScalar(d).sub(elbow);
    sh.quaternion.setFromUnitVectors(el.position.clone().normalize(), elbow.normalize());
    forearm.applyQuaternion(sh.quaternion.clone().invert());
    el.quaternion.setFromUnitVectors(el.userData.grip.clone().normalize(), forearm.normalize());
    return Math.abs(d - distance) < 1e-5;
  }

  const reactions = { panic: 'panic', deadpan: 'deadpan', doubleTake: 'shocked',
    sideEye: 'sideEye', facepalm: 'sad', shrug: 'think', flinch: 'shocked' };
  function react(r, name, elapsed, {side = 1, strength = 1, seated = false} = {}) {
    if (!Object.hasOwn(reactions, name)) throw new Error('Unknown reaction ' + name);
    // Reset the base every frame so seeking backwards gives the same silhouette.
    const t = Math.max(0, elapsed), k = THREE.MathUtils.clamp(strength, 0, 1.5);
    r.talking = false;
    pose(r, seated ? 'sit' : 'idle', t);
    r.face(elapsed < 0 ? 'idle' : reactions[name]).look(null);
    if (elapsed < 0) return r;
    const turn = Math.sign(side) || 1;
    const pop = k * (sstep(0, .17, t) + .19 * Math.sin(18 * t) * Math.exp(-4 * t));
    const head = r.headPivot.rotation;
    const arms = [r.L.arm, r.R.arm];
    const jitter = state.calm ? 0 : Math.sin(t * 27) * Math.exp(-1.6 * t);
    switch (name) {
      case 'doubleTake':
        head.y = turn * k * (.82 * sstep(.06, .21, t) - .73 * sstep(.3, .48, t) + .91 * sstep(.53, .67, t));
        r.torso.rotation.y = head.y * .26;
        r.look(turn); break;
      case 'sideEye': head.y = turn * .23 * sstep(.22, .5, t); head.z = -.1 * pop; r.look(turn); break;
      case 'deadpan': head.y = 0; head.x = .14 * pop; break;
      case 'panic':
      case 'flinch': {
        const m = name === 'flinch' ? pop * (1 - sstep(.19, .65, t)) : pop;
        head.x = -.25 * m; head.z = jitter * .09 * m;
        r.torso.rotation.x = -.16 * m;
        arms.forEach(({sh, el}, i) => {
          sh.rotation.z = (i ? 1 : -1) * (.07 + .63 * m);
          sh.rotation.x -= (.9 + .19 * jitter) * m; el.rotation.x -= 1.36 * m;
        });
        break;
      }
      case 'shrug':
        head.z = .23 * pop;
        arms.forEach(({sh, el}, i) => {
          sh.rotation.z = (i ? 1 : -1) * (.07 + .58 * pop);
          el.rotation.z = (i ? 1 : -1) * 1.52 * pop; el.rotation.x = -.55 * pop;
        }); break;
      case 'facepalm': {
        head.x = .38 * pop;
        const hand = turn > 0 ? 'R' : 'L';
        const palm = r.handPosition(hand);
        const box = faceBox(r) || headBox(r);
        if (box && !box.isEmpty()) {
          const goal = box.getCenter(new THREE.Vector3());
          goal.y += .06 * (box.max.y - box.min.y);
          goal.addScaledVector(r.root.getWorldDirection(new THREE.Vector3()), .07);
          r.reach(hand, palm.lerp(goal, sstep(.04, .36, t)));
        }
        break;
      }
    }
    return r;
  }

  // ---------------- poses ----------------
  // rotation.x on a joint: negative swings the child forward, positive backward (knee bend).
  const POSES = ['idle', 'walk', 'run', 'point', 'wave', 'laugh', 'shocked', 'smug', 'angry', 'sad', 'sit', 'type', 'cheer', 'fall'];
  const events = []; let logEvents = false, nowT = 0;
  function logPoseEvents(r, name, t) {
    if (!logEvents) return;
    if (name === 'walk' || name === 'run') { const step = Math.floor(t * (name === 'run' ? 10 : 6) / Math.PI);
      if (r._gait === name && r._step !== step) events.push({ t: nowT, type: 'step', who: r.name || null, gait: name });
      r._step = step; }
    if (name === 'fall') { if (!r._fell && t >= .55) { events.push({ t: nowT, type: 'impact', who: r.name || null }); r._fell = true; } } else r._fell = false;
    r._gait = name;
  }
  function pose(r, name, t) {
    r.poseName = name; logPoseEvents(r, name, t);
    const pf = STYLES[state.style].poseFps; t = pf ? Math.floor(t * pf) / pf : t;
    const J = [r.hips, r.torso, r.headPivot, r.L.arm.sh, r.L.arm.el, r.R.arm.sh, r.R.arm.el, r.L.leg.hp, r.L.leg.kn, r.R.leg.hp, r.R.leg.kn];
    J.forEach(j => j.rotation.set(0, 0, 0)); r.hips.position.y = r.hipY; [r.L.leg, r.R.leg].forEach(l => l.ank && l.ank.rotation.set(0, 0, 0));
    const A = r.L.arm, B = r.R.arm, LL = r.L.leg, RL = r.R.leg, h = r.hipY;
    A.sh.rotation.z = -.07; B.sh.rotation.z = .07; A.el.rotation.x = B.el.rotation.x = -.15;
    const s = Math.sin, c = Math.cos;
    switch (name) {
      case 'idle': {   // contrapposto: weight on one leg (hip drops on the other side, that knee relaxes), torso counters, slow breath
        const br = s(t * 1.6); r.hips.rotation.z = .035; r.hips.position.y = h * .993; LL.kn.rotation.x = .17; LL.hp.rotation.x = -.07; RL.hp.rotation.z = .02;
        r.torso.rotation.z = -.045; r.torso.rotation.x = .015 + br * .012; A.sh.rotation.z = -.07 - br * .012; B.sh.rotation.z = .07 + br * .012;
        r.headPivot.rotation.y = s(t * .8) * .15; r.headPivot.rotation.z = .03; break; }
      case 'walk': { const w = t * 6, S = s(w), C = c(w);
        LL.hp.rotation.x = -S * .45; RL.hp.rotation.x = S * .45; LL.kn.rotation.x = .08 + Math.max(0, C) * .85; RL.kn.rotation.x = .08 + Math.max(0, -C) * .85;
        A.sh.rotation.x = S * .4; B.sh.rotation.x = -S * .4; A.el.rotation.x = -(.25 + Math.max(0, S) * .35); B.el.rotation.x = -(.25 + Math.max(0, -S) * .35);
        r.hips.position.y = h - Math.abs(S) * h * .026; r.torso.rotation.y = S * .12; r.hips.rotation.y = -S * .06; break; }
      case 'run': { const w = t * 10, S = s(w), C = c(w);
        LL.hp.rotation.x = -S * .9; RL.hp.rotation.x = S * .9; LL.kn.rotation.x = .2 + Math.max(0, C) * 1.4; RL.kn.rotation.x = .2 + Math.max(0, -C) * 1.4;
        A.sh.rotation.x = S * .8; B.sh.rotation.x = -S * .8; A.el.rotation.x = B.el.rotation.x = -1.3;
        r.torso.rotation.x = .25; r.hips.position.y = h + Math.abs(S) * h * .06; r.torso.rotation.y = S * .15; break; }
      case 'point': B.sh.rotation.x = -1.5; B.sh.rotation.z = .1; B.el.rotation.x = 0; r.headPivot.rotation.y = -.15; r.torso.rotation.y = -.15; break;
      case 'wave': B.sh.rotation.z = 2.6; B.el.rotation.x = 0; B.el.rotation.z = s(t * 10) * .45; r.headPivot.rotation.z = .08; break;
      case 'laugh': r.torso.rotation.x = -.15 + s(t * 18) * .06; r.headPivot.rotation.x = -.35;
        A.sh.rotation.x = B.sh.rotation.x = -.45; A.el.rotation.x = B.el.rotation.x = -1.5; A.sh.rotation.z = -.25; B.sh.rotation.z = .25; break;
      case 'shocked': A.sh.rotation.x = B.sh.rotation.x = -2.5; A.sh.rotation.z = -.45; B.sh.rotation.z = .45; A.el.rotation.x = B.el.rotation.x = -.5;
        r.torso.rotation.x = .12; r.headPivot.rotation.z = s(t * 30) * .05; LL.kn.rotation.x = RL.kn.rotation.x = .25; r.hips.position.y = h * .96; break;
      case 'smug': A.sh.rotation.z = -.65; B.sh.rotation.z = .65; A.el.rotation.z = 1.7; B.el.rotation.z = -1.7; A.el.rotation.x = B.el.rotation.x = 0;
        r.headPivot.rotation.z = .12; r.headPivot.rotation.x = -.08; RL.hp.rotation.z = .12; break;
      case 'angry': A.sh.rotation.x = B.sh.rotation.x = -.55; A.el.rotation.x = B.el.rotation.x = -1.8 + s(t * 14) * .2; A.sh.rotation.z = -.3; B.sh.rotation.z = .3;
        r.torso.rotation.x = .14; r.headPivot.rotation.z = s(t * 40) * .05; break;
      case 'sad': r.headPivot.rotation.x = .45; r.torso.rotation.x = .2 + s(t * 1.2) * .02; A.sh.rotation.z = -.02; B.sh.rotation.z = .02; A.el.rotation.x = B.el.rotation.x = -.05; break;
      case 'sit': r.hips.position.y = r.sitY; LL.hp.rotation.x = RL.hp.rotation.x = -1.5; LL.kn.rotation.x = RL.kn.rotation.x = 1.5;
        A.sh.rotation.x = B.sh.rotation.x = -.6; A.el.rotation.x = B.el.rotation.x = -.7; r.headPivot.rotation.y = s(t * .6) * .1; break;
      case 'type': r.hips.position.y = r.sitY; LL.hp.rotation.x = RL.hp.rotation.x = -1.5; LL.kn.rotation.x = RL.kn.rotation.x = 1.5;   // seated, typing
        A.sh.rotation.x = B.sh.rotation.x = -.95; A.sh.rotation.z = .12; B.sh.rotation.z = -.12;
        A.el.rotation.x = -.7 + s(t * 22) * .18; B.el.rotation.x = -.7 + s(t * 22 + 2) * .18; r.headPivot.rotation.x = .12 + s(t * 3) * .03; r.torso.rotation.x = .08; break;
      case 'cheer': A.sh.rotation.z = -2.7 + s(t * 12) * .15; B.sh.rotation.z = 2.7 - s(t * 12) * .15; A.el.rotation.x = B.el.rotation.x = 0;
        r.torso.rotation.x = -.1; r.headPivot.rotation.x = -.25; r.hips.position.y = h + Math.abs(s(t * 8)) * h * .05; break;
      case 'fall': { const k = Math.min(1, t / .6), e = k * k;   // t = seconds since the fall started
        r.hips.rotation.x = -1.5 * e; r.hips.position.y = h + (h * .22 - h) * e; A.sh.rotation.z = -1.2 * e; B.sh.rotation.z = 1.2 * e;
        LL.hp.rotation.x = -.3 * e; RL.hp.rotation.x = -.1 * e; r.headPivot.rotation.x = -.3 * e; break; }
    }
    if (r.talking) { r.headPivot.rotation.x += Math.sin(t * 9) * .035; r.headPivot.rotation.z += Math.sin(t * 4.3) * .02; }   // talking nod
    if (r.flat) {  // a cut-out can only swing inside its own plane: turn forward/back swings into sideways ones
      [A.sh, A.el, B.sh, B.el, LL.hp, LL.kn, RL.hp, RL.kn].forEach(j => { j.rotation.z += j.rotation.x * .55; j.rotation.x = 0; j.rotation.y = 0; });
      r.torso.rotation.set(0, 0, r.torso.rotation.x * .3); r.headPivot.rotation.x = 0; r.headPivot.rotation.y = 0;
      if (name !== 'fall') { r.hips.rotation.x = 0; r.hips.rotation.y = 0; }
    }
  }

  // ---- weighted pose changes: no snapping from one pose to the next ----
  // A pose change eases over ~.2–.5 s (heavier = slower, smaller overshoot), and the joints don't all move at once: hips and legs
  // lead, the torso follows, then the shoulders, the head and last the elbows (successive breaking of joints), each overshooting a
  // little and settling. Stateless: the old pose is re-posed at the same time and mixed, so any frame renders the same on its own.
  const BLEND_J = r => [[r.hips, 0], [r.torso, .03], [r.headPivot, .07], [r.L.arm.sh, .05], [r.L.arm.el, .09], [r.R.arm.sh, .05], [r.R.arm.el, .09],
    [r.L.leg.hp, 0], [r.L.leg.kn, 0], [r.R.leg.hp, 0], [r.R.leg.kn, 0]];
  const _snap = [];
  function poseBlend(r, from, fromT, to, toT, since, mass = 1) {
    const D = .16 + .11 * Math.min(2.5, Math.max(.4, mass)), ov = Math.max(.03, .14 - .04 * mass);
    if (from == null || from === to || since >= D + .09 || since < 0) return pose(r, to, toT);
    const J = BLEND_J(r), lg = logEvents; logEvents = false; pose(r, from, fromT); logEvents = lg;
    J.forEach(([j], i) => { _snap[i] = [j.rotation.x, j.rotation.y, j.rotation.z]; }); const hy = r.hips.position.y;
    pose(r, to, toT);
    J.forEach(([j, d], i) => { const x = Math.min(1, Math.max(0, (since - d) / D)), f = 1 - (1 - x) ** 3 + ov * Math.sin(Math.PI * x) * x * x, a = _snap[i];
      j.rotation.set(a[0] + (j.rotation.x - a[0]) * f, a[1] + (j.rotation.y - a[1]) * f, a[2] + (j.rotation.z - a[2]) * f); });
    const x = Math.min(1, since / D); r.hips.position.y = hy + (r.hips.position.y - hy) * (1 - (1 - x) ** 3);
    r.poseName = to;
  }
  // R.act(T, [[t, pose, face?], …], { mass }) — for clips that pose a rig by hand each frame: holds each pose from its time and
  // blends into it with weight (above). 'fall' gets its own clock from its beat.
  function act(r, T, beats, o = {}) {
    let i = -1; beats.forEach((b, j) => { if (b[0] <= T) i = j; }); if (i < 0) i = 0;
    const B = beats[i], A = beats[i - 1], arg = (b, k) => b[1] === 'fall' ? T - b[0] : T;
    poseBlend(r, A && A[1], A ? arg(A) : T, B[1], arg(B), T - B[0], typeof o.mass === 'string' ? MASS[o.mass] ?? 1 : o.mass ?? 1);
    if (B[2]) r.face(B[2]);
    return B[1];
  }

  // ---------------- props ----------------
  // ---------------- set dressing: kit.detail (references/scenes.md "Detail pass") ----------------
  // Tools that turn a blockout into a believable place: chamfered boxes that catch light, framed windows and doors, room
  // trim, worn wall textures, story props, seeded scatter, sagging cables, and a merge so hundreds of small pieces stay cheap.
  const detail = (() => {
    const at = (m, o = {}) => { m.position.set(o.x || 0, o.y || 0, o.z || 0); if (o.yaw) m.rotation.y = o.yaw; (o.parent || world).add(m); return m; };
    const grp = o => at(new THREE.Group(), o);
    const facet = g => { g.setAttribute('normalS', g.attributes.normal.clone()); g.computeVertexNormals(); return g; };   // faceted + smooth normals, like kit parts
    function bevelGeo(w, h, d, r) {     // box with 45° chamfered edges (one bevel segment): edges catch the light like real furniture
      r = Math.max(1e-3, Math.min(r ?? Math.min(w, h, d) * .12, w / 2 - 1e-3, h / 2 - 1e-3, d / 2 - 1e-3));
      const W = w / 2 - r, H = h / 2 - r, s = new THREE.Shape([new THREE.Vector2(-W, -H), new THREE.Vector2(W, -H), new THREE.Vector2(W, H), new THREE.Vector2(-W, H)]);
      const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(1e-3, d - 2 * r), bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelSegments: 1, curveSegments: 1 });
      return g.translate(0, 0, -Math.max(1e-3, d - 2 * r) / 2); }
    // chamfered box centred at (x, y, z) like kit.box; o.r = chamfer size
    const bbox = (w, h, d, m, o = {}) => at(new THREE.Mesh(facet(bevelGeo(w, h, d, o.r)), m), o);
    // worn wall/floor texture: mottled base, darker damp band at the bottom, a few hairline cracks and stains (seeded)
    function wallTex(color, o = {}) {
      const c = new THREE.Color(color), sh = k => '#' + c.clone().multiplyScalar(k).getHexString();
      return tex(64, 64, g => { g.fillStyle = color; g.fillRect(0, 0, 64, 64);
        for (let i = 0; i < 90; i++) { g.fillStyle = sh(.9 + rnd() * .16); g.globalAlpha = .35; const s = 2 + rnd() * 7; g.fillRect(rnd() * 64, rnd() * 64, s, s); }
        g.globalAlpha = 1;
        if (o.damp !== false) { const gr = g.createLinearGradient(0, 64, 0, 44); gr.addColorStop(0, sh(.72)); gr.addColorStop(1, color + '00'); g.fillStyle = gr; g.fillRect(0, 44, 64, 20); }
        for (let i = 0; i < (o.stains ?? 3); i++) { g.fillStyle = sh(.82); g.globalAlpha = .4; const x = rnd() * 60; g.fillRect(x, 6 + rnd() * 20, 1 + rnd() * 2, 8 + rnd() * 18); }
        g.globalAlpha = 1; g.strokeStyle = sh(.6); g.lineWidth = .6;
        for (let i = 0; i < (o.cracks ?? 2); i++) { let x = rnd() * 64, y = rnd() * 40; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 4; k++) g.lineTo(x += rnd() * 6 - 3, y += 2 + rnd() * 4); g.stroke(); }
      }, o.repeat); }
    // framed window in a wall facing +z (local): frame, mullions, recessed glass (lit at night when o.lit, bright sky by day when o.daylight), sill
    let dayTex; const dayGlass = () => dayTex || (dayTex = tex(4, 32, g => { const gr = g.createLinearGradient(0, 0, 0, 32);   // daylight seen through glass: blue sky to a pale haze
      gr.addColorStop(0, '#9ec9e8'); gr.addColorStop(.6, '#dcebf2'); gr.addColorStop(1, '#eef2ea'); g.fillStyle = gr; g.fillRect(0, 0, 4, 32); }));
    function window_(o = {}) {
      const w = o.w ?? 1.2, h = o.h ?? 1.4, f = o.frame ?? .07, G = grp(o), fm = o.frameMat || mat(o.frameColor || '#e9e4da'),
        gm = o.daylight && !o.lit ? mat(o.glass || '#fff', dayGlass(), { unlit: true }) : mat(o.glass || '#3d5468', null, { glow: !!o.lit }), p = { parent: G };
      bbox(w, f, f * 1.4, fm, { ...p, y: h / 2 - f / 2 }); bbox(w, f, f * 1.4, fm, { ...p, y: -h / 2 + f / 2 });
      bbox(f, h, f * 1.4, fm, { ...p, x: -w / 2 + f / 2 }); bbox(f, h, f * 1.4, fm, { ...p, x: w / 2 - f / 2 });
      for (let i = 1; i < (o.panes ?? 2); i++) bbox(f * .6, h - f, f, fm, { ...p, x: -w / 2 + w * i / (o.panes ?? 2) });
      if (o.transom !== false) bbox(w - f, f * .6, f, fm, { ...p, y: h * .2 });
      at(new THREE.Mesh(new THREE.PlaneGeometry(w - f, h - f), gm), { ...p, z: -.03 });
      if (o.sill !== false) bbox(w + .12, .05, .16, fm, { ...p, y: -h / 2 - .02, z: .05 });
      return G; }
    // door facing +z: frame, slab with two raised panels, handle
    function door(o = {}) {
      const w = o.w ?? .9, h = o.h ?? 2.05, G = grp(o), fm = o.frameMat || mat(o.frameColor || '#e9e4da'), dm = o.mat || mat(o.color || '#8a5a3a'), p = { parent: G };
      bbox(.08, h, .1, fm, { ...p, x: -w / 2 - .04, y: h / 2 }); bbox(.08, h, .1, fm, { ...p, x: w / 2 + .04, y: h / 2 }); bbox(w + .16, .08, .1, fm, { ...p, y: h + .04 });
      bbox(w, h, .05, dm, { ...p, y: h / 2 }); [h * .3, h * .72].forEach(y => bbox(w * .7, h * .32, .02, dm, { ...p, y, z: .03, r: .008 }));
      at(new THREE.Mesh(new THREE.SphereGeometry(.03, 6, 4), mat(o.handle || '#c9b37a')), { ...p, x: w * .38, y: h * .48, z: .05 });
      return G; }
    // skirting board + cornice around the inside of a room (w × d, walls h high), centred at (x, z)
    function trimRoom(o = {}) {
      const w = o.w, d = o.d, h = o.h ?? 3, G = grp(o), m = o.mat || mat(o.color || '#f1ece2'), p = { parent: G };
      [[0, -d / 2 + .02, w, 0], [0, d / 2 - .02, w, 0], [-w / 2 + .02, 0, d, Math.PI / 2], [w / 2 - .02, 0, d, Math.PI / 2]].forEach(([x, z, L, yaw]) => {
        bbox(L, .1, .03, m, { ...p, x, z, y: .05, yaw }); if (o.cornice !== false) bbox(L, .08, .06, m, { ...p, x, z, y: h - .04, yaw }); });
      return G; }
    // cable/wire sagging between two points
    function wire(a, b, o = {}) {
      const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), pts = [];
      for (let i = 0; i <= 12; i++) { const t = i / 12, p = A.clone().lerp(B, t); p.y -= (o.sag ?? .4) * 4 * t * (1 - t); pts.push(p); }
      return at(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, o.r ?? .012, 4), o.mat || mat(o.color || '#1d1d1f')), { parent: o.parent }); }
    // story props: small, varied, seeded — the layer that makes a set look lived in
    const PAL = ['#c0392b', '#2e86de', '#e1b12c', '#27ae60', '#8e44ad', '#e67e22', '#ecf0f1', '#34495e'];
    const pick = a => a[Math.floor(rnd() * a.length)];
    const PROPS = {
      books(o) { const G = grp(o); let x = 0; const n = o.n ?? 8; for (let i = 0; i < n; i++) { const t = .025 + rnd() * .03, h = .17 + rnd() * .09;
        bbox(t, h, .15 + rnd() * .04, mat(pick(PAL)), { parent: G, x: x + t / 2, y: h / 2, yaw: 0, r: .003 }); x += t + .002; } G.children.forEach(c => c.position.x -= x / 2); return G; },
      bottles(o) { const G = grp(o); const n = o.n ?? 5; for (let i = 0; i < n; i++) { const h = .18 + rnd() * .12, m = mat(pick(['#2f6f4f', '#8a5a2b', '#c7d6d8', '#6b2f2f']));
        at(new THREE.Mesh(new THREE.CylinderGeometry(.03, .035, h, 7), m), { parent: G, x: (i - (n - 1) / 2) * .08, y: h / 2 });
        at(new THREE.Mesh(new THREE.CylinderGeometry(.012, .02, .07, 6), m), { parent: G, x: (i - (n - 1) / 2) * .08, y: h + .035 }); } return G; },
      plant(o) { const G = grp(o), s = o.size ?? 1; at(new THREE.Mesh(new THREE.CylinderGeometry(.16 * s, .12 * s, .26 * s, 8), mat(o.pot || '#b5653a')), { parent: G, y: .13 * s });
        for (let i = 0; i < 7; i++) { const l = new THREE.Mesh(new THREE.ConeGeometry(.07 * s, (.35 + rnd() * .25) * s, 4), mat(pick(['#3f7d3a', '#4f9a45', '#2f6b31'])));
          l.position.set(Math.cos(i * 2.4) * .06 * s, (.4 + rnd() * .12) * s, Math.sin(i * 2.4) * .06 * s); l.rotation.set(Math.sin(i * 2.4) * .5, 0, -Math.cos(i * 2.4) * .5); G.add(l); } return G; },
      crates(o) { const G = grp(o), m = mat('#fff', TX.wood); const n = o.n ?? 3; for (let i = 0; i < n; i++) bbox(.5, .4, .4, m, { parent: G, x: (i % 2) * .52 - .26, y: .2 + Math.floor(i / 2) * .41, yaw: (rnd() - .5) * .2, r: .02 }); return G; },
      boxes(o) { const G = grp(o), m = mat(o.color || '#c49a6c'); const n = o.n ?? 4; let y = 0; for (let i = 0; i < n; i++) { const s = .45 - i * .06; bbox(s, s * .7, s, m, { parent: G, y: y + s * .35, yaw: (rnd() - .5) * .5, r: .01 }); y += s * .7; } return G; },
      poster(o) { const w = o.w ?? .5, h = o.h ?? .7, bg = o.bg || pick(PAL), t = tex(32, 44, g => { g.fillStyle = bg; g.fillRect(0, 0, 32, 44); g.fillStyle = '#fff';
          g.fillRect(3, 3, 26, 22); g.fillStyle = pick(PAL); g.fillRect(6, 6, 20, 16); g.fillStyle = 'rgba(255,255,255,.85)'; g.fillRect(4, 29, 24, 3); g.fillRect(4, 34, 18, 2); g.fillRect(4, 38, 21, 2); });
        return at(new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat('#fff', t)), o); },
      frame(o) { const G = grp(o), w = o.w ?? .45, h = o.h ?? .35; bbox(w, h, .03, mat(o.color || '#3a2a1e'), { parent: G, r: .006 });
        at(new THREE.Mesh(new THREE.PlaneGeometry(w * .8, h * .78), mat(pick(['#8fb3c9', '#c9a88f', '#9fc98f']))), { parent: G, z: .016 }); return G; },
      bin(o) { const G = grp(o); at(new THREE.Mesh(new THREE.CylinderGeometry(.17, .14, .45, 8, 1, true), mat(o.color || '#5f6a6a', null, { side: THREE.DoubleSide })), { parent: G, y: .225 }); return G; },
      mug(o) { const G = grp(o); at(new THREE.Mesh(new THREE.CylinderGeometry(.04, .036, .09, 8), mat(o.color || pick(PAL))), { parent: G, y: .045 });
        at(new THREE.Mesh(new THREE.TorusGeometry(.025, .007, 4, 8), mat(o.color || '#ecf0f1')), { parent: G, x: .045, y: .05 }); return G; },
    };
    const prop = (name, o = {}) => { if (!PROPS[name]) throw new Error(`kit.detail.prop: no '${name}' (${Object.keys(PROPS).join(', ')})`); return PROPS[name](o); };
    // seeded scatter inside a rectangle: o.make(i) → Object3D; keeps o.gap between items and clear of o.avoid [[x, z, radius]]
    function scatter(o) {
      const [x0, z0, x1, z1] = o.area, placed = [], out = [];
      for (let i = 0, tries = 0; i < o.n && tries < o.n * 30; tries++) {
        const x = x0 + rnd() * (x1 - x0), z = z0 + rnd() * (z1 - z0);
        if (placed.some(([px, pz]) => Math.hypot(px - x, pz - z) < (o.gap ?? .5))) continue;
        if ((o.avoid || []).some(([ax, az, r]) => Math.hypot(ax - x, az - z) < r)) continue;
        const m = o.make(i); m.position.x = x; m.position.z = z; m.position.y += o.y || 0; m.rotation.y = o.yaw ?? rnd() * Math.PI * 2;
        if (!m.parent) (o.parent || world).add(m); placed.push([x, z]); out.push(m); i++;
      }
      return out; }
    // merge every plain mesh under `root` into one mesh per material (same look, a fraction of the draw calls)
    function merge(root) {
      root.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), by = new Map(), kill = [];
      root.traverse(m => { if (!m.isMesh || m.isSkinnedMesh || Array.isArray(m.material) || m.children.length || m === root) return;
        const g = (m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone()).applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld));
        if (!g.attributes.normalS) g.setAttribute('normalS', g.attributes.normal.clone());
        if (!g.attributes.uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
        if (!by.has(m.material)) by.set(m.material, []); by.get(m.material).push(g); kill.push(m); });
      kill.forEach(m => m.parent.remove(m));
      by.forEach((gs, m) => { const out = new THREE.BufferGeometry();
        for (const k of ['position', 'normal', 'normalS', 'uv']) { const n = gs[0].attributes[k].itemSize, arr = new Float32Array(gs.reduce((s, g) => s + g.attributes[k].count * n, 0)); let o = 0;
          gs.forEach(g => { arr.set(g.attributes[k].array, o); o += g.attributes[k].array.length; }); out.setAttribute(k, new THREE.BufferAttribute(arr, n)); }
        root.add(new THREE.Mesh(out, m)); });
      return root; }
    return { bevelGeo, box: bbox, wallTex, window: window_, door, trimRoom, wire, prop, PROPS: Object.keys(PROPS), scatter, merge };
  })();

  // ---- walkable ground: anything passed to kit.walkable() (stairs, ramps, platforms, terrain) is stood on by procedural feet ----
  const walkables = [], _gr = new THREE.Raycaster(), _gd = new THREE.Vector3(0, -1, 0), _go = new THREE.Vector3();
  function walkable(obj) { walkables.push(obj); obj.updateMatrixWorld(true); return obj; }
  function groundAt(x, z) {                                   // height of the walkable surface under (x, z); the street is 0
    let live = false; for (const o of walkables) if (o.parent) { live = true; break; } if (!live) return 0;
    _go.set(x, 80, z); _gr.set(_go, _gd); _gr.far = 160;
    const h = _gr.intersectObjects(walkables.filter(o => o.parent), true)[0]; return h ? Math.max(0, h.point.y) : 0;
  }
  const props = {
    // stairs climbing along +z from (x, z) (rotate with yaw): steps × rise up, run deep each, an optional landing on top. Walkable.
    stairs(o = {}) {
      const g = new THREE.Group(), n = o.steps ?? 5, rise = o.rise ?? .17, run = o.run ?? .3, W = o.width ?? 1.4, m = mat(o.color || '#b9b2a6', TX.tiles);
      for (let i = 0; i < n; i++) box(W, (i + 1) * rise, run, m, 0, (i + 1) * rise / 2, (i + .5) * run, g);
      if (o.landing) box(W, n * rise, o.landing, m, 0, n * rise / 2, n * run + o.landing / 2, g);
      g.position.set(o.x ?? 0, 0, o.z ?? 0); g.rotation.y = o.yaw ?? 0; world.add(g); return walkable(g);
    },
    // ramp rising along +z from (x, z): length (horizontal) × height, width. Walkable.
    ramp(o = {}) {
      const g = new THREE.Group(), L = o.length ?? 3, H = o.height ?? .6, W = o.width ?? 1.4, m = mat(o.color || '#a9a39a', TX.sidewalk);
      const side = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(L, 0), new THREE.Vector2(L, H)]);
      const wedge = new THREE.Mesh(new THREE.ExtrudeGeometry(side, { depth: W * .98, bevelEnabled: false }), m); wedge.rotation.y = -Math.PI / 2; wedge.position.set(W * .49, 0, 0); g.add(wedge);
      g.position.set(o.x ?? 0, 0, o.z ?? 0); g.rotation.y = o.yaw ?? 0; world.add(g); return walkable(g);
    },
    // polyline pipe whose shape can change every frame: p.setPath([[x,y,z],...]) with n+1 points
    pipe(n, color = '#9aa3ad', r = .5) {
      const m = mat(color), g = new THREE.CylinderGeometry(r, r, 1, 8, 4), segs = [], js = [];
      for (let i = 0; i < n; i++) { const s = new THREE.Mesh(g, m); world.add(s); segs.push(s); }
      for (let i = 0; i <= n; i++) { const j = new THREE.Mesh(new THREE.SphereGeometry(r * 1.04, 8, 6), m); world.add(j); js.push(j); }
      const up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3();
      return { m, setPath(P) { for (let i = 0; i < n; i++) { const a = P[i], b = P[i + 1]; d.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); const L = d.length();
        const s = segs[i]; s.position.set((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); s.scale.set(1, L, 1); s.quaternion.setFromUnitVectors(up, d.normalize()); }
        P.forEach((p, i) => js[i].position.set(p[0], p[1], p[2])); } };
    },
    // sign with canvas text; s.set('NEW TEXT') redraws
    sign(text, o = {}) {
      o = Object.assign({ w: 3, h: 1, bg: '#c42b20', fg: '#ffffff', post: '#6b4a2e', y: 2.2, px: 64 }, o);
      const gp = new THREE.Group(); world.add(gp);
      const can = document.createElement('canvas'); can.width = o.px; can.height = Math.round(o.px * o.h / o.w);
      const t = new THREE.CanvasTexture(can); t.magFilter = t.minFilter = THREE.NearestFilter; t.colorSpace = THREE.SRGBColorSpace; allTex.push(t);
      const draw = s => { const g = can.getContext('2d'); g.fillStyle = o.bg; g.fillRect(0, 0, can.width, can.height); g.fillStyle = o.fg;
        g.font = `bold ${Math.round(can.height * .6)}px sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, can.width / 2, can.height * .55); t.needsUpdate = true; };
      draw(text);
      box(o.w, o.h, .08, mat('#fff', t), 0, o.y, 0, gp); if (o.post) [-1, 1].forEach(s => box(.1, o.y, .1, mat(o.post), s * (o.w / 2 - .2), o.y / 2, -.06, gp));
      gp.set = draw; return gp;
    },
    // thermometer: th.set(degrees)
    thermometer(o = {}) {
      const gp = new THREE.Group(); world.add(gp);
      box(.12, 2.6, .12, mat('#6b4a2e'), 0, 1.3, -.1, gp);
      const board = tex(32, 96, g => { g.fillStyle = '#f3efe6'; g.fillRect(0, 0, 32, 96); g.fillStyle = '#222'; for (let y = 12; y <= 84; y += 6) g.fillRect(4, y, y % 18 === 12 ? 8 : 5, 1); });
      box(.7, 1.9, .08, mat('#fff', board), 0, 1.9, 0, gp);
      const merc = box(.12, 1, .1, mat('#d8352a'), .12, 1.05, .03, gp); merc.geometry.translate(0, .5, 0);
      const label = props.sign('', { w: 1.1, h: .42, post: null, y: 3.1, px: 64 }); world.remove(label); gp.add(label); label.position.x = .15;
      let last = null; gp.set = d => { d = Math.round(d); if (d === last) return; last = d; label.set(d + (o.unit || '°C')); merc.scale.y = .25 + Math.max(0, d - (o.min ?? 20)) / ((o.max ?? 50) - (o.min ?? 20)) * 1.5; };
      gp.set(o.start ?? 30); return gp;
    },
    // smartphone with a front: the screen (chat UI, unlit) is on its local +z, the back is dark with a camera bump at the top.
    // Hold it with R.carry(phone, { use: 'look' | 'show' | 'call' | 'side' }) so the screen faces the right way every frame.
    // o: { size (1 = sized for a 2.5-tall rig), color (case), screen: 'chat' | 'map' | 'off' | draw(g, w, h) }
    phone(o = {}) {
      const k = o.size ?? 1, W = .11 * k, H = .22 * k, D = .014 * k, gp = new THREE.Group(); world.add(gp);
      box(W, H, D, mat(o.color || '#1d1f24'), 0, 0, 0, gp);
      box(W * .28, W * .28, D * .5, mat('#0c0d10'), -W * .22, H * .36, -D * .62, gp);                       // camera bump on the back
      const draw = typeof o.screen === 'function' ? o.screen : (g, w, h) => {
        g.fillStyle = o.screen === 'off' ? '#050608' : '#101722'; g.fillRect(0, 0, w, h); if (o.screen === 'off') return;
        g.fillStyle = '#c9d3e0'; g.fillRect(4, 3, 10, 2); g.fillRect(w - 14, 3, 10, 2);                        // status bar
        if (o.screen === 'map') { g.fillStyle = '#2b3a2e'; g.fillRect(0, 9, w, h - 9); g.fillStyle = '#e8d9a0'; g.fillRect(0, 50, w, 5); g.fillRect(28, 9, 5, h);
          g.fillStyle = '#ff4d4d'; g.beginPath(); g.arc(31, 52, 5, 0, 6.283); g.fill(); return; }
        [[0, 14, 34], [1, 30, 26], [0, 44, 40], [1, 62, 30], [0, 78, 22], [1, 92, 36]].forEach(([me, y, bw]) => {   // chat bubbles
          g.fillStyle = me ? '#3fb36b' : '#2f3a4a'; g.fillRect(me ? w - 4 - bw : 4, y, bw, 10); });
        g.fillStyle = '#26303d'; g.fillRect(3, h - 14, w - 6, 10); };
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(W * .9, H * .92), new THREE.MeshBasicMaterial({ map: tex(64, 128, g => draw(g, 64, 128)) }));
      scr.position.z = D / 2 + .0008; gp.add(noCast(scr));
      gp.userData.screen = true; gp.userData.size = [W, H, D];
      gp.grips = { R: [0, -H * .3, -D * .3], L: [0, -H * .3, -D * .3] };                                  // the fist closes round the lower third, screen above it stays in view
      return gp;
    }
  };
  // R.carry(prop, { hand: 'R'|'L', use: 'look'|'show'|'call'|'side', at, grip }) — call every frame after the pose.
  // Places a held prop relative to the body and turns its front (local +z: a phone screen, a book's pages, a sign's face) the way the
  // action needs, then reaches the hand to its grip: look = in front of the face, front to the eyes (reading a phone); show = held
  // out at chest height, front away from the holder (towards `at`, default straight ahead); call = at the ear, front to the cheek;
  // side = hanging by the hip, front to the leg. A held phone whose screen faces away from its own reader is the classic mistake.
  const _ce = new THREE.Vector3(), _cf = new THREE.Vector3(), _cr = new THREE.Vector3(), _cp = new THREE.Vector3(), _ct = new THREE.Vector3(), _hc = new THREE.Vector3(),
    _sh = new THREE.Vector3(), _el = new THREE.Vector3(), _cb = new THREE.Box3();
  function carry(r, prop, o = {}) {
    const hand = o.hand || 'R', use = o.use || 'look', s = (r.opts.height || 2.5) * (r.opts.scale || 1) / 2.5;
    r.root.updateMatrixWorld(true); eyeOf(r, _ce);
    _cb.copy(faceBox(r) || headBox(r)); _cb.getCenter(_hc); const hr = Math.max(_cb.max.x - _cb.min.x, _cb.max.z - _cb.min.z) / 2;   // head centre + radius (chibi heads are big)
    r.root.getWorldDirection(_cf); _cf.y = 0; _cf.normalize(); _cr.set(-_cf.z, 0, _cf.x);                 // forward, and the character's right
    const lat = hand === 'R' ? 1 : -1, arm = r[hand].arm; arm.sh.getWorldPosition(_sh); arm.el.getWorldPosition(_el);
    const reachLen = (_sh.distanceTo(_el) + _el.distanceTo(r.handPosition(hand))) * .96;
    if (use === 'look') { _cp.copy(_ce).addScaledVector(_cf, hr + .32 * s).addScaledVector(_cr, lat * .04 * s); _cp.y -= hr * .6 + .3 * s; _ct.copy(_ce); }
    else if (use === 'call') { _cp.copy(_hc).addScaledVector(_cr, lat * (hr + .03 * s)).addScaledVector(_cf, hr * .15); _ct.copy(_hc); }
    else if (use === 'side') { _cp.copy(_sh).addScaledVector(_cr, lat * .06 * s); _cp.y -= reachLen * .92; _ct.copy(_cp).addScaledVector(_cr, -lat); }
    else { _cp.copy(_sh).addScaledVector(_cf, reachLen * .85).addScaledVector(_cr, -lat * .12 * s); _cp.y -= .1 * s; if (o.at) _ct.set(...o.at); else _ct.copy(_cp).add(_cf); }
    const v = _cp.clone().sub(_sh); if (v.length() > reachLen) _cp.copy(_sh).addScaledVector(v.normalize(), reachLen);   // keep it where the hand can actually hold it
    const P = prop.parent || world; P.updateMatrixWorld(true);
    prop.position.copy(P.worldToLocal(_cp.clone())); prop.lookAt(_ct);                                     // lookAt turns local +z (the front) to the target
    prop.updateMatrixWorld(true);
    const g = o.grip || (prop.grips && prop.grips[hand]) || [0, 0, -.02]; r.reach(hand, prop.localToWorld(new THREE.Vector3(...g)));
    r._carry = { prop, use }; return prop;
  }

  // ---------------- shots: camera moves + captions ----------------
  // shot: { t:[a,b], cam:[from,to], look:[from,to], whip:±1, shake:amount, caps:['word', ...] }
  const v3 = (a, b, k) => new THREE.Vector3(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k);
  const sstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  // depth of field: focus on the shot's look target (or S.focus: rig name | [x,y,z] | distance); strength = S.dof ?? kit.dof() override ?? style.dof
  const dofOpt = { amount: null, focus: null }, _f = new THREE.Vector3();
  function focusDist(f) {
    if (typeof f === 'number') return f;
    if (typeof f === 'string') { const r = rigs.find(r => r.name === f); if (!r) return null; r.headPivot ? r.headPivot.getWorldPosition(_f).y += .15 : _f.copy(r.root.position).setY(1.8); }
    else if (f && f.isVector3) _f.copy(f); else if (Array.isArray(f)) _f.set(f[0], f[1], f[2]); else return null;
    _f.applyMatrix4(camera.matrixWorldInverse); return Math.max(.3, -_f.z);
  }
  let shotThisFrame = false;
  function dofShot(S, k, T = nowT) {
    shotThisFrame = !!S;
    const pu = post.material.uniforms, st = STYLES[state.style];
    // rack timing: S.rack = [t0, t1] clip seconds (default: the whole shot)
    const rk = S && S.rack ? sstep(S.rack[0], S.rack[1], T) : k;
    const two = v => Array.isArray(v) && v.length === 2;                  // [from, to] animates; a 3-number array is a point
    let amt = S ? (S.dof ?? dofOpt.amount ?? st.dof ?? 0) : (dofOpt.amount ?? st.dof ?? 0);
    if (two(amt)) amt = amt[0] + (amt[1] - amt[0]) * rk;
    pu.uDof.value = st.lowRes ? 0 : amt;                 // pixel styles stay sharp
    camera.updateMatrixWorld();
    const sf = S && S.focus;
    let f;
    if (dofOpt.focus == null && two(sf)) { const a = focusDist(sf[0]), b = focusDist(sf[1]); f = a == null ? b : b == null ? a : a + (b - a) * rk; }   // rack focus
    else f = focusDist(dofOpt.focus ?? sf ?? (S && S.shot ? (Array.isArray(S.shot.on) ? S.shot.on[0] : S.shot.on) : S && S.keys ? keysFocus(S, T) : S ? v3(S.look[0], S.look[1] || S.look[0], k) : null));
    if (f != null) pu.uFocus.value = f;
  }
  // kit.dof({ amount, focus }) — global override (playground, single-shot scenes); pass null to clear a field
  function dof(o = {}) { if ('amount' in o) dofOpt.amount = o.amount; if ('focus' in o) dofOpt.focus = o.focus; }
  // ---------------- composed shots: { shot: { size, on, angle, side, move, lens, room, over, height } } instead of cam/look ----------------
  // Frames the rig(s) live every frame (follows them as they move) with film rules: eyes on the upper third line, look room in front
  // of the face, headroom by shot size, camera height by angle; lens in mm (35 mm full-frame long side = the 9:16 frame height).
  const mmToFov = mm => 2 * Math.atan(36 / (2 * mm)) * 180 / Math.PI;
  const SIZES = { ews: 6, ws: 2.2, fs: 1.25, mls: .9, ms: .62, mcu: .42, cu: .3, ecu: .13, ots: .5, two: 1.1 };   // frame height ÷ character height
  const ANGLES = { eye: 0, low: -14, high: 22, bird: 65, worm: -32, ground: -6 };                            // camera pitch (degrees, + looks down)
  const _fa = new THREE.Vector3(), _fb = new THREE.Vector3(), _fe = new THREE.Vector3(), _fd = new THREE.Vector3(), _fr = new THREE.Vector3();
  function rigByName(n) { return typeof n === 'string' ? rigs.find(r => r.name === n) || actors.find(r => r.name === n) : n; }
  const _hb = new THREE.Box3();
  function headBox(r) { return r.headPivot ? _hb.setFromObject(r.headPivot) : null; }       // real head extents (any rig, hats included)
  const _fb2 = new THREE.Box3();
  function faceBox(r) {                                                                   // the face-textured head shape (no neck, no hat)
    if (r._faceMesh === undefined) { r._faceMesh = null; r.headPivot && r.headPivot.traverse(m => { if (!r._faceMesh && m.isMesh && (m.material === r.faceMat || (Array.isArray(m.material) && m.material.includes(r.faceMat)))) r._faceMesh = m; }); }
    return r._faceMesh ? _fb2.setFromObject(r._faceMesh) : null; }
  function eyeOf(r, out) { const b = faceBox(r) || headBox(r); if (b && !b.isEmpty()) { b.getCenter(out); out.y += (b.max.y - b.min.y) * .06; }
    else out.copy(r.root.position).setY((r.opts.height || 2.5) * .9); return out; }
  function frameShot(o, k, T) {
    const list = (Array.isArray(o.on) ? o.on : [o.on]).map(rigByName).filter(Boolean); if (!list.length) return;
    list.forEach(r => r.root.updateMatrixWorld(true));                             // poses/positions set this frame: refresh before measuring eyes and heads (else one frame late, or the origin before the first render)
    const r0 = list[0], H = (r0.opts.height || 2.5) * (r0.opts.scale || 1), fov = state.fov * Math.PI / 180, prot = o.protect ?? state.protect,
          asp = Math.min(camera.aspect || 9 / 16, prot ? ratio(prot) : Infinity);   // center-safe: compose inside the protected strip (e.g. 9:16 inside a 16:9 frame)
    eyeOf(r0, _fe); const facing = r0.root.rotation.y;
    // shot size from the rig's own anatomy (works for chibi big heads too): eyes on the upper third → frame height = 1.5 × (eyes − cut line)
    const eyeY = _fe.y, neckY = r0.headPivot ? r0.headPivot.getWorldPosition(_fd).y : eyeY * .9, hipY = r0.hips ? r0.hips.getWorldPosition(_fd).y : eyeY * .55;
    const hb = headBox(r0), topY = hb && !hb.isEmpty() ? hb.max.y : eyeY * 1.08, fbx = faceBox(r0), chinY = fbx && !fbx.isEmpty() ? fbx.min.y : neckY, gY = r0.root.position.y, sz = typeof o.size === 'number' ? 'num' : (o.size || 'ms');
    const cut = { ms: hipY, mls: gY + (hipY - gY) * .55, mcu: (hipY + neckY) / 2, cu: chinY - (eyeY - chinY) * .55, ots: (hipY + neckY) / 2 }[sz];
    let size = sz === 'num' ? o.size * H : cut != null ? 1.5 * (eyeY - cut) : sz === 'ecu' ? Math.max(.18, (eyeY - chinY) * 1.9)
             : (topY - gY) * ({ fs: 1.3, two: 1.3, ws: 2.4, ews: 6 }[sz] || 1.3);
    // 9:16 is narrow: also make the subject's width fit (head width × how much of the body the size shows), whichever needs more room
    const hw = fbx && !fbx.isEmpty() ? Math.max(fbx.max.x - fbx.min.x, fbx.max.z - fbx.min.z) : H * .2;
    const wantW = { cu: 1.25, mcu: 1.6, ms: 2, mls: 2.1, ots: 1.8, fs: 2.1, two: 2.1 }[sz];   // ECU may crop
    if (wantW && sz !== 'num') size = Math.max(size, hw * wantW / asp);
    // headroom guard (any aspect): MS / MLS / MCU / OTS keep the whole head plus air; a CU may crop the forehead but keeps half the head above the eyes
    const eyesAt = o.eyes ?? { cu: .28, mcu: .32 }[sz] ?? 1 / 3, keepTop = { ms: 1.15, mls: 1.15, mcu: 1.1, ots: 1.1, cu: .55 }[sz];
    if (keepTop && sz !== 'num' && o.room !== 'short') size = Math.max(size, (topY - eyeY) * keepTop / eyesAt);
    let target = _fa.copy(_fe), full = ['fs', 'ws', 'ews', 'two'].includes(sz);
    if (full) target.y = gY + (topY - gY) * (sz === 'fs' || sz === 'two' ? .5 : .6);
    if (list.length > 1) { eyeOf(list[1], _fb); target.x = (_fe.x + _fb.x) / 2; target.z = (_fe.z + _fb.z) / 2; const sep = Math.hypot(_fe.x - _fb.x, _fe.z - _fb.z); size = Math.max(size, sep * 1.45 / asp); }   // both fit
    // side: degrees around the subject from its facing (0 = front, 35 = 3/4, 90 = profile); 'ots' places the camera behind `over`'s shoulder
    let yaw = facing + (o.side ?? 25) * Math.PI / 180;
    const move = o.move || 'static', m = k;
    if (move === 'orbit') yaw += (m - .5) * (o.amount ?? 30) * Math.PI / 180;
    let dist = size / 2 / Math.tan(fov / 2);
    if (move === 'push') dist *= 1.22 - .38 * m; else if (move === 'pull') dist *= .85 + .4 * m;
    // dolly zoom (vertigo) needs nothing special: give `lens: [24, 85]` and the distance follows the lens, so the subject holds size while the background warps
    const pitch = ((ANGLES[o.angle] ?? o.angle ?? 0) + (move === 'crane' ? (m - .5) * (o.amount ?? 30) : 0)) * Math.PI / 180;
    _fd.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
    if (o.size === 'ots' && o.over) { const ov = rigByName(o.over); if (ov) {       // over the shoulder: behind and beside the other rig's head, its shoulder framing one edge
        const ob = headBox(ov), ow = ob && !ob.isEmpty() ? Math.max(ob.max.x - ob.min.x, ob.max.z - ob.min.z) : .4; eyeOf(ov, _fb);
        _fd.copy(_fb).sub(target).setY(0).normalize(); _fr.set(_fd.z, 0, -_fd.x).normalize();
        camera.position.copy(_fb).addScaledVector(_fd, ow * 1.3 + .5).addScaledVector(_fr, (o.shoulder ?? 1) * ow * .75); camera.position.y += ow * .15;
        const lk = _fa.copy(target); lk.y -= size / 8; camera.lookAt(lk); return; } }
    camera.position.copy(target).addScaledVector(_fd, dist);
    const mid = list.length > 1 ? target.clone() : null;
    if (o.avoid !== false && blocked(list, mid)) {                                    // swing around the subject until everyone (and the space between) is in clear view
      // swing toward the side the shot already chose first, so a blocked single doesn't hop over the 180° line
      const sg = Math.sign(o.side ?? 25) || 1;
      for (const dy of [25, -20, 50, 80, -50, -80].map(d => d * sg)) { const y2 = yaw + dy * Math.PI / 180; _fd.set(Math.sin(y2) * Math.cos(pitch), Math.sin(pitch), Math.cos(y2) * Math.cos(pitch));
        camera.position.copy(target).addScaledVector(_fd, dist); if (!blocked(list, mid)) break; } }
    if (move === 'truck') { _fr.set(_fd.z, 0, -_fd.x).normalize(); camera.position.addScaledVector(_fr, (m - .5) * size * .5); }
    if (o.height != null) camera.position.y = o.height; else camera.position.y = Math.max(.12 + (r0.root.position.y || 0), camera.position.y);   // never under the ground
    // composition: eyes on the upper third (look point 1/6 frame below the eyes), look room: subject shifted away from where it faces
    if (o.avoid !== false && blocked(list)) avoidOcclusion(target, o);             // no clear angle found → move in front of the blocker
    // headroom shrinks as the shot gets closer: eyes at 1/3 from the top for MS/MCU, a little higher on a CU (forehead cropped), `eyes` overrides
    const look = _fb.copy(target); if (!full && sz !== 'ecu') look.y -= size * (.5 - eyesAt);
    const room = o.room === 'short' ? -1 : o.room ?? 1;                                  // 'short' / negative = short-sided: space behind the head (trapped, urgent)
    if (list.length === 1 && room !== 0) { _fr.set(_fd.z, 0, -_fd.x).normalize();                                   // screen-right in world
      const faceX = Math.sin(facing) * _fr.x + Math.cos(facing) * _fr.z;                                               // + = faces screen right
      look.addScaledVector(_fr, Math.sign(faceX || 1) * room * size * asp / 6 * Math.min(1, Math.abs(faceX) * 2.5)); }
    camera.lookAt(look);
  }
  // keep the subject visible: if a wall/tree sits between subject and camera, move the camera in front of it
  const _ray = new THREE.Raycaster(), _rd = new THREE.Vector3();
  function blocked(list, mid) { return [...list, ...(mid ? [mid] : [])].some(r => { if (r.isVector3) _rd.copy(r); else eyeOf(r, _rd); const d = camera.position.distanceTo(_rd); _ray.set(camera.position, _rd.sub(camera.position).normalize()); _ray.far = d - .4; _ray.layers.set(0);
    return _ray.intersectObjects(world.children, true).some(h => h.object.isMesh && h.object !== sky && !h.object.userData.noBlock); }); }
  function avoidOcclusion(target, o) {
    if (o.avoid === false) return;
    _rd.copy(camera.position).sub(target); const d = _rd.length(); _rd.divideScalar(d);
    _ray.set(target.clone().addScaledVector(_rd, .6), _rd); _ray.far = d - .6; _ray.layers.set(0);
    const hit = _ray.intersectObjects(world.children, true).find(h => h.object.isMesh && !h.object.userData.noBlock && h.object !== sky);
    if (hit) camera.position.copy(target).addScaledVector(_rd, Math.max(.8, hit.distance + .6 - .4));
  }
  function ratio(r) { if (typeof r === 'number') return r; const [a, b] = String(r).split(':').map(Number); return b ? a / b : 9 / 16; }
  // film grammar lint: run() poses the page at the middle of every shot, so the checks use the real camera and character positions
  //   30° rule: cutting to the same subject at the same size must move the camera ≥ 30° around it (else it reads as a jump cut)
  //   180° rule: once two characters share a scene, every composed shot of them keeps the camera on one side of the line between them;
  //              a buffer shot on the line (within ~10°) resets it; cross: true / scene: true silence it on purpose
  //   eyeline match: a shot / reverse shot pair (singles of two different rigs back to back) should share size, angle and lens (match: false if meant)
  const _l1 = new THREE.Vector3(), _l2 = new THREE.Vector3();
  function lintShots(SHOTS, frame) {
    const W = [], key = o => [].concat(o.on).join('+'), n = (S, i) => `shot ${i + 1} (${S.t[0]}s)`, P = [];
    world.updateMatrixWorld(true);                                         // the set has not been rendered yet: occlusion rays need its matrices
    SHOTS.forEach((S, i) => {                                               // sample each shot: camera position + every named rig
      if (frame) frame((S.t[0] + S.t[1]) / 2); else runShots(SHOTS, (S.t[0] + S.t[1]) / 2);
      const at = {}; rigs.forEach(r => { if (r.name) at[r.name] = r.root.position.clone(); });
      P.push({ cam: camera.position.clone(), at });
    });
    let pair = null, lastSide = 0;
    SHOTS.forEach((S, i) => {
      const o = S.shot, prev = i && SHOTS[i - 1].shot, p = P[i];
      if (S.scene || (o && o.scene)) { pair = null; lastSide = 0; }
      if (!o) return;
      const ons = [].concat(o.on);
      // 30° rule (geometric)
      if (prev && key(prev) === key(o) && (prev.size || 'ms') === (o.size || 'ms') && !o.jump && p.at[ons[0]]) {
        _l1.copy(P[i - 1].cam).sub(P[i - 1].at[ons[0]]).setY(0); _l2.copy(p.cam).sub(p.at[ons[0]]).setY(0);
        const deg = Math.round(_l1.angleTo(_l2) * 180 / Math.PI);
        if (deg < 30) W.push(`${n(S, i)}: same subject and size as the shot before, camera moved only ${deg}° (30° rule: move ≥ 30° or change size; jump: true if meant)`);
      }
      // which two characters define the line
      const pr = ons.length > 1 ? ons.slice(0, 2) : o.over ? [ons[0], o.over] : prev && !Array.isArray(prev.on) && prev.on !== o.on && !prev.over ? [prev.on, o.on] : null;
      if (pr && (!pair || !pr.every(x => pair.includes(x)))) { pair = pr; lastSide = 0; }
      if (pair && pair.some(x => ons.includes(x)) && p.at[pair[0]] && p.at[pair[1]]) {
        const A = p.at[pair[0]], B = p.at[pair[1]], dx = B.x - A.x, dz = B.z - A.z, cx = p.cam.x - A.x, cz = p.cam.z - A.z;
        const sin = (dx * cz - dz * cx) / (Math.hypot(dx, dz) * Math.hypot(cx, cz) || 1), sd = Math.abs(sin) < .17 ? 0 : Math.sign(sin);
        if (sd === 0) lastSide = 0;                                       // a buffer shot on the line
        else { if (lastSide && sd !== lastSide && !o.cross) W.push(`${n(S, i)}: camera jumps to the other side of the ${pair.join('–')} line (180° rule: flip this shot's side sign, put a buffer shot on the line first, or cross: true if meant)`); lastSide = sd; }
      }
      // eyeline match (shot / reverse shot)
      const single = x => x && !Array.isArray(x.on) && x.size !== 'ots';
      if (single(prev) && single(o) && prev.on !== o.on && o.match !== false) {
        const d = ['size', 'angle', 'lens'].filter(f => String(prev[f] ?? '') !== String(o[f] ?? ''));
        if (d.length) W.push(`${n(S, i)}: reverse shot of ${prev.on} → ${o.on} differs in ${d.join(', ')} (eyeline match: keep size, angle and lens the same unless the change is the point)`);
      }
    });
    return W;
  }
  // ---- motion keyframes: kit.keys({ time: { channel: value, …, ease }, … }, { smooth, mass, squash, lean }) ----
  // Times are clip seconds. Channels are sparse: each one tweens between the keys that set it and holds before the first / after the last.
  // Numbers and [x,y,z] arrays tween; strings (pose, face, look) step. `ease` on a key shapes the move INTO that key.
  // Weight (the 12 principles, applied for you):
  //   mass: 'light' | 'normal' | 'heavy' | number (1 = normal). Sets the default timing (heavy = slow to start, light = snappy),
  //     and follow-through: after a move stops the value carries past and settles (heavy = bigger, slower; light = small, quick).
  //   per key: anticipate: 0–1 (wind up the other way before the move), arc: metres (a hop / throw arc: horizontal at constant speed,
  //     vertical as a gravity parabola), settle: false (stop dead: mechanical).
  //   squash: 0–1 stretches along fast motion and squashes on landing (objects and rigs; volume kept). lean: 0–1 tilts a rig into its
  //     acceleration and lets the body overshoot when it stops (overlapping action). Both default on with mass for rigs.
  //   { smooth: true } runs numeric channels through a Catmull-Rom curve (camera paths, arcs through 3+ points).
  //   yaw: 'path' turns a character or object to face where it is going.
  const EASE = {
    linear: x => x, in: x => x * x * x, out: x => 1 - (1 - x) ** 3, inOut: x => x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2,
    heavy: x => x < .6 ? .45 * (x / .6) ** 3 : .45 + .55 * (1 - (1 - (x - .6) / .4) ** 2),                // slow build (60% of the time for 45% of the way), firm stop
    light: x => 1 - (1 - x) ** 4,                                                                                     // snappy start, soft landing
    cruise: x => x < .15 ? x * x / .3 / .85 : x > .85 ? 1 - (1 - x) ** 2 / .3 / .85 : (x - .075) / .85,           // walks / drives: short ramp, constant speed, short ramp (feet don't slide)
    fall: x => x * x,                                                                                                 // gravity: speeds up all the way down (lands with a squash)
    hold: x => x < 1 ? 0 : 1, back: x => 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2,
    bounce: x => { const n = 7.5625, d = 2.75; return x < 1 / d ? n * x * x : x < 2 / d ? n * (x -= 1.5 / d) * x + .75 : x < 2.5 / d ? n * (x -= 2.25 / d) * x + .9375 : n * (x -= 2.625 / d) * x + .984375; },
    elastic: x => x === 0 || x === 1 ? x : 2 ** (-10 * x) * Math.sin((x * 10 - .75) * 2 * Math.PI / 3) + 1
  };
  const MASS = { light: .4, normal: 1, heavy: 2.5 };
  const SPATIAL = new Set(['pos', 'x', 'y', 'z', 'yaw', 'rx', 'rz', 'scale', 'set']);
  function keys(def, opt = {}) {
    const list = (Array.isArray(def) ? def.map(k => [k.t, k]) : Object.entries(def).map(([t, v]) => [+t, v])).sort((a, b) => a[0] - b[0]);
    const m = opt.mass == null ? null : typeof opt.mass === 'number' ? opt.mass : MASS[opt.mass] ?? 1;
    const defEase = opt.ease || (m == null ? 'inOut' : m >= 1.6 ? 'heavy' : m <= .6 ? 'light' : 'inOut');
    const ch = {}, META = new Set(['t', 'ease', 'anticipate', 'arc', 'settle']);
    list.forEach(([t, v]) => Object.entries(v).forEach(([c, val]) => { if (META.has(c)) return; (ch[c] = ch[c] || []).push({ t, v: val, e: v.ease || defEase, ant: v.anticipate || 0, arc: v.arc || 0, settle: v.settle }); }));
    const num = x => typeof x === 'number', vec = x => Array.isArray(x) && x.every(num), tweens = x => num(x) || vec(x);
    const mix = (a, b, f) => num(a) ? a + (b - a) * f : a.map((x, i) => x + (b[i] - x) * f);
    const add = (a, d) => num(a) ? a + d : a.map((x, i) => x + d[i]);
    const sub = (a, b) => num(a) ? a - b : a.map((x, i) => x - b[i]);
    const scl = (a, f) => num(a) ? a * f : a.map(x => x * f);
    const cr = (p0, p1, p2, p3, f) => { const g = (a, b, c, d) => .5 * (2 * b + (-a + c) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (-a + 3 * b - 3 * c + d) * f * f * f); return num(p1) ? g(p0, p1, p2, p3) : p1.map((_, i) => g(p0[i], p1[i], p2[i], p3[i])); };
    const same = (a, b) => num(a) ? Math.abs(a - b) < 1e-6 : a.every((x, i) => Math.abs(x - b[i]) < 1e-6);
    // keyed value without follow-through
    function base(c, T) {
      const K = ch[c]; if (!K) return undefined;
      if (T <= K[0].t) return K[0].v; const L = K.length - 1; if (T >= K[L].t) return K[L].v;
      let i = 0; while (K[i + 1].t <= T) i++;
      const A = K[i], B = K[i + 1]; if (!tweens(A.v) || !tweens(B.v)) return A.v;               // strings / objects step
      let x = (T - A.t) / (B.t - A.t);
      if (B.arc && (c === 'pos' || c === 'x' || c === 'z' || c === 'y')) {                     // ballistic: constant horizontal speed, gravity parabola up
        const lin = mix(A.v, B.v, x), hop = 4 * B.arc * x * (1 - x);
        return c === 'pos' ? [lin[0], lin[1] + hop, lin[2]] : c === 'y' ? lin + hop : lin;
      }
      let f;
      if (B.ant > 0) { const p = .3, w = B.ant * .35; f = x < p ? -w * Math.sin(Math.PI / 2 * x / p) * (1 - (x / p) ** 4) : (EASE[B.e] || EASE.inOut)((x - p) / (1 - p)); }   // wind-up, then the move
      else f = (EASE[B.e] || EASE.inOut)(x);
      return opt.smooth && K.length > 2 ? cr((K[i - 1] || A).v, A.v, B.v, (K[i + 2] || B).v, f) : mix(A.v, B.v, f);
    }
    // follow-through: after a move stops, carry past and settle as a damped spring driven by the arrival speed
    function value(c, T) {
      let v = base(c, T); if (m == null || !SPATIAL.has(c) || !tweens(v)) return v;
      const K = ch[c]; let i = -1; for (let j = 1; j < K.length; j++) if (K[j].t <= T) i = j;
      if (i < 1) return v;
      const A = K[i - 1], B = K[i], N = K[i + 1];
      if (B.settle === false || !tweens(A.v) || !tweens(B.v) || same(A.v, B.v) || (N && tweens(N.v) && !same(N.v, B.v) && N.t - B.t < .05)) return v;
      if (B.arc || B.e === 'fall') return v;                                                                      // landings squash instead (see squash)
      const dt = T - B.t, w = 9 / Math.sqrt(m), z = Math.min(.7, .28 + .14 * m), wd = w * Math.sqrt(1 - z * z);   // heavy: damped (thud), light: springy
      const vin = scl(sub(B.v, A.v), Math.min(1, .5 / (B.t - A.t)) * (.1 + .04 * Math.min(m, 3)));   // momentum: faster and heavier moves carry further
      const g = Math.exp(-z * w * dt) * Math.sin(wd * dt) * (N ? Math.min(1, Math.max(0, (N.t - T) / .15)) : 1);
      return add(v, scl(vin, g));
    }
    const tr = {
      channels: Object.keys(ch), start: list.length ? list[0][0] : 0, end: list.length ? list[list.length - 1][0] : 0, mass: m,
      at(T) { const o = {}; for (const c in ch) o[c] = value(c, T); if (o.yaw === 'path') o.yaw = heading(T); return o; },
      value,
      // contact frames: every landing (arc / fall keys, bounce on y) with where it lands and how fast it hits (m/s) — kit.impactOn uses this
      contacts() { const out = [], bp = t => { const p = base('pos', t); return p ? p : [base('x', t) ?? 0, base('y', t) ?? 0, base('z', t) ?? 0]; };
        for (const c of ['pos', 'y']) (ch[c] || []).forEach((k, j) => { if (!j || !(k.arc || k.e === 'fall' || (c === 'y' && k.e === 'bounce'))) return;
          const a = bp(k.t - .02), b = bp(k.t); out.push({ t: k.t, pos: b, speed: Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / .02 }); });
        return out.sort((a, b) => a.t - b.t); },
      pos(T) { const p = value('pos', T); return p ? p.slice() : [value('x', T) ?? 0, value('y', T) ?? 0, value('z', T) ?? 0]; },
      // apply to a character rig, a prop with .set(), or any Object3D
      apply(obj, T) {
        const v = tr.at(T), R = obj && obj.root && obj.pose ? obj : null, O = R ? R.root : obj && obj.isObject3D ? obj : obj && obj.group;
        const pos = v.pos || [v.x, v.y, v.z];
        if (R) {
          R.at(pos[0] ?? R.root.position.x, pos[2] ?? R.root.position.z, v.yaw ?? R.yaw ?? R.root.rotation.y);
          R.root.position.y = pos[1] ?? 0;
          R.root.userData.rig = R; R.root.rotation.x = 0;
          if (v.pose != null) {   // pose changes blend with the track's weight (opt.blend: false snaps); 'fall' runs on its own clock from its key
            const K = ch.pose; let i = 0; while (K[i + 1] && K[i + 1].t <= T) i++; const B = K[i], A = T >= B.t ? K[i - 1] : null, arg = k => k.v === 'fall' ? T - k.t : T;
            if (opt.blend === false || !A) R.pose(v.pose, B.v === 'fall' ? Math.max(0, T - B.t) : T); else poseBlend(R, A.v, arg(A), B.v, arg(B), T - B.t, m ?? 1);
          } else if (R.poseName) R.pose(R.poseName, T);   // joints reset every frame, so the overlap offsets never pile up
          if (v.face != null) R.face(v.face);
          if (v.look !== undefined) R.look(v.look);
        } else if (O) {
          if (pos[0] != null) O.position.x = pos[0]; if (pos[1] != null) O.position.y = pos[1]; if (pos[2] != null) O.position.z = pos[2];
          if (v.yaw != null) O.rotation.y = v.yaw; if (v.rx != null) O.rotation.x = v.rx; if (v.rz != null) O.rotation.z = v.rz;
          if (v.scale != null) Array.isArray(v.scale) ? O.scale.set(...v.scale) : O.scale.setScalar(v.scale);
          if (v.visible != null) O.visible = !!v.visible;
        }
        if (O) body(O, T, !!R);
        if (R && opt.gait === true) gait(R, T, R.root.rotation.y);     // procedural walk/run (experimental): opt in per track with { gait: true }
        if (v.set !== undefined && obj && obj.set) obj.set(v.set);       // props: thermometer degrees, sign text, …
        return v;
      }
    };
    // squash & stretch + lean, from the motion itself (deterministic: any T renders the same)
    const sq = opt.squash ?? (m == null ? 0 : m <= .6 ? .8 : m >= 1.6 ? .12 : .4), ln = opt.lean ?? (m == null ? 0 : 1);   // rigid heavy things barely squash
    function body(O, T, isRig) {
      if (!sq && !(isRig && ln)) return;
      if (O.userData.base == null) O.userData.base = O.scale.clone();
      const h = 1 / 60, p0 = tr.pos(T - h), p1 = tr.pos(T), p2 = tr.pos(T + h);
      const vel = [(p2[0] - p0[0]) / (2 * h), (p2[1] - p0[1]) / (2 * h), (p2[2] - p0[2]) / (2 * h)];
      let s = 1;
      if (sq) {
        const vy = vel[1], ay = (p2[1] - 2 * p1[1] + p0[1]) / (h * h);
        // landing / take-off: a spike of upward acceleration at the ground squashes; fast vertical motion stretches
        const land = landing(T); s = 1 + Math.min(.35, Math.abs(vy) * .035) * sq - land * .45 * sq;
        if (!isFinite(ay)) s = 1;
      }
      const B = O.userData.base, xz = 1 / Math.sqrt(Math.max(.4, s));
      O.scale.set(B.x * xz, B.y * s, B.z * xz);
      if (isRig && ln) overlap(O.userData.rig, T, yawOf(O));
    }
    // overlapping action on a rig: the feet stay planted and the bend travels up the spine — waist first, then the head, each later
    // and looser than the one below (successive breaking of joints). Forward: lean into the walk, drag back on the start, pitch
    // past on a stop and settle. Sideways: bank into turns while the head leads the turn and stays nearly level.
    function overlap(R, T, yaw0) {
      if (!R) return;
      const st = 1 / 60, W = 1.2, w = 8 / Math.sqrt(m || 1);
      const bp = t => { const p = base('pos', t); return p ? p : [base('x', t) ?? 0, 0, base('z', t) ?? 0]; };   // keyed path, before follow-through
      const vel = t => { const a = bp(t - st), b = bp(t + st); return [(b[0] - a[0]) / (2 * st), (b[2] - a[2]) / (2 * st)]; };
      const sp = [[w * .75, .68], [w * .5, .55], [w * 1.2, .7]];                 // torso, head (looser, later), head turn lead (quick)
      const x = [0, 0, 0, 0], xv = [0, 0, 0, 0];                               // torso pitch, head pitch, head yaw lead, bank
      let pv = null, ph = null;
      for (let t = T - W; t <= T + 1e-9; t += st) {
        const [vx, vz] = vel(t), speed = Math.hypot(vx, vz), f = vx * Math.sin(yaw0) + vz * Math.cos(yaw0);
        const acc = pv == null ? 0 : (f - pv) / st; pv = f;
        const hd = speed > .15 ? Math.atan2(vx, vz) : ph; let yr = 0;
        if (hd != null && ph != null) { let d = hd - ph; d = Math.atan2(Math.sin(d), Math.cos(d)); yr = d / st; } ph = hd;
        const pitch = Math.min(.07, f * .035) - Math.max(-6, Math.min(6, acc)) * .022,   // speed lean capped (~4°): the run pose leans on its own
           bank = Math.max(-.2, Math.min(.2, -yr * speed * .045));
        const tg = [pitch, pitch, Math.max(-.5, Math.min(.5, yr * .12)), bank];
        for (let j = 0; j < 4; j++) { const [ww, zz] = sp[Math.min(j, 2)]; const a = ww * ww * (tg[j] - x[j]) - 2 * zz * ww * xv[j]; xv[j] += a * st; x[j] += xv[j] * st; }
      }
      const c = v => Math.max(-.35, Math.min(.35, v * ln));
      R.torso.rotation.x += c(x[0] * 1.1); R.torso.rotation.z += c(x[3] * .7);
      R.headPivot.rotation.x += c(x[1] * .6); R.headPivot.rotation.y += c(x[2]); R.headPivot.rotation.z -= c(x[3] * .45);   // head keeps the eyes nearly level
    }
    const yawOf = O => O.rotation.y;
    // ---- procedural gait: legs driven by the keyed path, feet locked to the ground ----
    // Phase advances with distance travelled (speed = step length × cadence), so feet never slide. Step length and cadence come from
    // speed and leg length via the Froude number F = v² / (g·L): walk below ~0.5, run above (double support → flight phase).
    // Each foot is planted (stance) at a footprint ahead of the body and held there by 2-bone IK while the body passes over it,
    // then swings in an arc to the next footprint. Arms counter-swing, the pelvis bobs, the chest twists against the hips.
    const GAIT_POSES = new Set(['walk', 'run', 'idle', 'point', 'wave', 'laugh', 'shocked', 'smug', 'angry', 'sad', 'cheer']);
    let G = null;
    function gaitTable(R) {
      if (G && G.R === R) return G;
      const LL = R.L.leg, L = (LL.l1 + LL.l2) * (R.root.userData.base ? R.root.userData.base.y : R.root.scale.y), g = 9.8;
      const bp = t => { const p = base('pos', t); return p ? p : [base('x', t) ?? 0, 0, base('z', t) ?? 0]; };
      const t0 = tr.start - .5, t1 = tr.end + 1.5, dt = 1 / 120, n = Math.ceil((t1 - t0) / dt) + 1;
      const phi = new Float64Array(n), spd = new Float64Array(n), P = [], run = new Float64Array(n);
      for (let i = 0; i < n; i++) P.push(bp(t0 + i * dt));
      // ground under the path; step edges (height jumps) mark stairs, and the tread between two edges is one step
      const gnd = new Float64Array(n), sd = new Float64Array(n);
      for (let i = 0; i < n; i++) { gnd[i] = groundAt(P[i][0], P[i][2]); sd[i] = i ? sd[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][2] - P[i - 1][2]) : 0; }
      const edges = []; for (let i = 1; i < n; i++) if (Math.abs(gnd[i] - gnd[i - 1]) > .03 && (!edges.length || sd[i] - edges[edges.length - 1] > .05)) edges.push(sd[i]);
      const treadAt = d => { let a = -1; for (let q = 0; q < edges.length; q++) if (edges[q] <= d) a = q;
        const prev = edges[a], next = edges[a + 1], prev2 = edges[a - 1], next2 = edges[a + 2];
        if (prev != null && next != null && next - prev < .6) return next - prev;                                   // on a tread inside a flight
        if (next != null && next2 != null && next - d < .3 && next2 - next < .6) return next2 - next;               // the last step before the first riser
        if (prev != null && prev2 != null && d - prev < .3 && prev - prev2 < .6) return prev - prev2;               // just off the last step
        return 0; };
      let ph = 0, fastStairs = 0;
      for (let i = 0; i < n; i++) {
        const p = P[i], v = i ? Math.hypot(p[0] - P[i - 1][0], p[2] - P[i - 1][2]) / dt : 0;
        const F = v * v / (g * L), rn = Math.min(1, Math.max(0, (F - .4) / .2)), sq = Math.sqrt(F);
        const duty = .62 * (1 - rn) + .36 * rn;
        let step = Math.max(.12 * L, Math.min(.42 * L / duty, L * ((.3 + 1.0 * sq) * (1 - rn) + (.5 + .75 * sq) * rn)));   // short legs take short quick steps
        const tread = treadAt(sd[i]); if (tread > .12) { step = Math.min(step, tread); const on = edges.some(e => e <= sd[i]) && edges.some(e => e > sd[i]); if (on && v / step > 2.6) fastStairs = Math.max(fastStairs, v); }   // stairs: one tread per step
        if (i) ph += v * dt / (2 * step);                          // one cycle = two steps
        phi[i] = ph; spd[i] = v; run[i] = rn;
      }
      if (fastStairs && new URLSearchParams(location.search).get('render') !== '1') console.warn(`[vibe-lint] ${R.name || 'a character'} climbs stairs at ${fastStairs.toFixed(1)} m/s: over 2.6 steps a second reads as scurrying. Key about 0.5 m/s on stairs (people slow down).`);
      // where the body will next come to rest (so the last footprints land under it, not a stride beyond)
      const stopAt = new Int32Array(n); let nx = n - 1; for (let i = n - 1; i >= 0; i--) { if (spd[i] < .04) nx = i; stopAt[i] = nx; }
      const restFrom = new Int32Array(n); let rs = 0; for (let i = 0; i < n; i++) { if (spd[i] >= .04) rs = i + 1; restFrom[i] = rs; }   // first still frame of the current rest
      // ground under the path, and the body height that follows it smoothly (stairs read as a slope for the pelvis; ±0.3 m window)
      const rootY = new Float64Array(n);
      for (let i = 0, a = 0, b = 0, sum = 0; i < n; i++) {
        while (b < n && sd[b] <= sd[i] + .3) sum += gnd[b++]; while (sd[a] < sd[i] - .3) sum -= gnd[a++];
        rootY[i] = sd[b - 1] - sd[a] < .05 ? gnd[i] : sum / (b - a);
      }
      const lastStill = new Int32Array(n); let ls = 0; for (let i = 0; i < n; i++) { if (spd[i] < .04) ls = i; lastStill[i] = ls; }   // where it last stood
      const moves = spd.some(v => v >= .04);
      // touchdowns per foot (left at whole cycles, right at half cycles)
      const td = [[], []];
      for (let f = 0; f < 2; f++) { let last = Math.floor(f ? -.5 : 0); for (let i = 1; i < n; i++) { const c = Math.floor(phi[i] - f * .5); if (c > last) { td[f].push(i); last = c; } } }
      return (G = { R, L, t0, dt, n, phi, spd, run, P, td, bp, stopAt, restFrom, lastStill, moves, rootY, ground: walkables.some(o => o.parent) });
    }
    function gait(R, T, yaw) {
      if (!R || !R.L || !R.L.leg || R.L.leg.l1 == null || R.opts.rig === 'paper' || !GAIT_POSES.has(R.poseName || 'idle')) return;
      const Gt = gaitTable(R), { L, t0, dt, n, phi, spd, run, P, td, stopAt, restFrom, lastStill, moves, rootY, ground } = Gt;
      if (!moves) return;
      const idx = t => Math.max(0, Math.min(n - 1, Math.round((t - t0) / dt)));
      const R0 = R.root;
      if (ground) { const fi = (T - t0) / dt, i0 = Math.max(0, Math.min(n - 2, Math.floor(fi))), fr = Math.max(0, Math.min(1, fi - i0)); R0.position.y = rootY[i0] + (rootY[i0 + 1] - rootY[i0]) * fr; }
      R0.updateMatrixWorld(true);
      const gy = (x, z) => ground ? groundAt(x, z) : 0;
      // keep footprints off step edges: if the ground changes height within ±6 cm along the walk, slide the footprint onto the flat
      const snap = (x, z, fx, fz) => { if (!ground) return [x, z];
        for (const d of [0, .07, -.07, .14, -.14, .2]) { const X = x + fx * d, Z = z + fz * d; if (Math.abs(gy(X + fx * .06, Z + fz * .06) - gy(X - fx * .06, Z - fz * .06)) < .015) return [X, Z]; }
        return [x, z]; };
      const sideOf = f => (f ? 1 : -1) * Math.abs(R.L.leg.hp.position.x) * (R0.userData.base ? R0.userData.base.x : R0.scale.x);
      const fwdAt = j => { const a = P[Math.max(0, j - 6)], b = P[Math.min(n - 1, j + 6)], dx = b[0] - a[0], dz = b[2] - a[2], d = Math.hypot(dx, dz); return d > 1e-4 ? [dx / d, dz / d] : null; };
      const dirAt = j => { for (let q = j; q >= 0; q -= 6) { const d = fwdAt(q); if (d) return d; } for (let q = j; q < n; q += 6) { const d = fwdAt(q); if (d) return d; } return [Math.sin(yaw), Math.cos(yaw)]; };
      const at = (j, f, reach) => { const p = P[j], [fx, fz] = dirAt(j), sd = sideOf(f); return snap(p[0] + fx * reach + fz * sd, p[2] + fz * reach - fx * sd, fx, fz); };
      const dutyAt = j => .62 * (1 - run[j]) + .36 * run[j], liftAt = j => L * (.09 * (1 - run[j]) + .2 * run[j]);
      const footprint = (f, j) => { const stepNow = spd[j] / Math.max(.01, (phi[Math.min(n - 1, j + 1)] - phi[j]) / dt) / 2, q = P[stopAt[j]];
        return at(j, f, Math.min(dutyAt(j) * stepNow, Math.hypot(q[0] - P[j][0], q[2] - P[j][2]))); };
      // the foot while moving: planted at its footprint during stance, an arc to the next footprint during swing
      const moving = (f, i) => {
        const ph = phi[i] - f * .5, u = ph - Math.floor(ph), list = td[f], duty = dutyAt(i);
        let k = -1; for (let a = 0, b = list.length - 1; a <= b;) { const m = (a + b) >> 1; if (list[m] <= i) { k = m; a = m + 1; } else b = m - 1; }
        const cur = k >= 0 ? footprint(f, list[k]) : at(lastStill[Math.min(i, list.length ? list[0] : i)], f, 0);   // before its first step: where it stood
        if (u < duty) return [cur[0], gy(cur[0], cur[1]), cur[1]];
        const nxt = k + 1 < list.length ? footprint(f, list[k + 1]) : at(stopAt[i], f, 0);
        // real swing: the heel peels up and the knee folds first (lift peaks ~35% in), the foot reaches forward later and lands softly
        const s = (u - duty) / (1 - duty), sh = Math.max(0, Math.min(1, (s - .12) / .88)), e = sh * sh * (3 - 2 * sh), gc = gy(cur[0], cur[1]), gn = gy(nxt[0], nxt[1]);
        let gmax = Math.max(gc, gn); if (ground) for (let q = 1; q < 6; q++) gmax = Math.max(gmax, gy(cur[0] + (nxt[0] - cur[0]) * q / 6, cur[1] + (nxt[1] - cur[1]) * q / 6));
        // vertical leads the horizontal going up (lift, then reach over the edge), so the toe clears the step
        const ey = gn > gc ? Math.min(1, e * 1.6) : e, clear = Math.max(0, gmax - Math.max(gc, gn));
        const arc = Math.sin(Math.PI * Math.pow(s, .75));
        return [cur[0] + (nxt[0] - cur[0]) * e, gc + (gn - gc) * ey + (liftAt(i) + clear + (gn > gc + .02 ? .04 : 0)) * arc, cur[1] + (nxt[1] - cur[1]) * e];
      };
      const i = idx(T), rn = run[i];
      let tg;
      if (spd[i] >= .04 || restFrom[i] === 0) tg = [0, 1].map(f => moving(f, i));
      else {
        // at rest after moving: finishing step(s) — each foot steps from where it was when the body stopped to its place under the hips
        const s0 = restFrom[i], ts = t0 + s0 * dt, from = [0, 1].map(f => moving(f, Math.max(0, s0 - 1))), to = [0, 1].map(f => at(s0, f, 0));
        const dist = [0, 1].map(f => Math.hypot(to[f][0] - from[f][0], to[f][1] - from[f][2])), first = dist[0] >= dist[1] ? 0 : 1, dur = .3;
        tg = [0, 1].map(f => { const d0 = f === first ? 0 : .16, s = Math.max(0, Math.min(1, (T - ts - d0) / dur)), e = s * s * (3 - 2 * s), gt = gy(to[f][0], to[f][1]);
          if (dist[f] < .03 && Math.abs(from[f][1] - gt) < .005) return [to[f][0], gt, to[f][1]];
          return [from[f][0] + (to[f][0] - from[f][0]) * e, from[f][1] + (gt - from[f][1]) * e + L * .07 * Math.sin(Math.PI * s), from[f][2] + (to[f][1] - from[f][2]) * e]; });
      }
      const legs = [R.L.leg, R.R.leg];
      // pelvis: a smooth bob tied to the gait phase (compass gait) — lowest in double support, highest over the planted foot.
      // Depth comes from the stride geometry (how far the feet reach fore and aft), never from a per-frame max, so it can't pop.
      const sc = R0.scale.y || 1, legL = R.L.leg.l1 + R.L.leg.l2, stepI = spd[i] / Math.max(.01, (phi[Math.min(n - 1, i + 1)] - phi[i]) / dt) / 2 / sc;
      const half = Math.min(.9 * legL, stepI / 2), sag = Math.min(.08 * legL, .5 * (legL - Math.sqrt(Math.max(0, legL * legL - half * half))));   // ≈4 cm for an adult walk
      const c = Math.cos(2 * Math.PI * phi[i]), c2 = Math.cos(4 * Math.PI * phi[i]), amp = Math.min(1, spd[i] / 2.5), w = Math.min(1, spd[i] / .3);
      const moveW = Math.min(1, spd[i] / .15);
      R.hips.position.y = R.hipY - moveW * ((1 - rn) * sag * (1 + c2) / 2 + rn * sag * .6) + rn * L / sc * .035 * (1 - c2) / 2;   // walk: full height over the planted foot (knee nearly straight), lowest in double support
      R.hips.rotation.y = -.08 * c * w;
      tg.forEach(([X, Y, Z], f) => legIK(R, legs[f], X, Y, Z));
      // feet: the ankle counters the shin so the sole stays flat on the ground (tilted to a ramp), then rolls like a real step
      const [hx, hz] = dirAt(i);
      [0, 1].forEach(f => {
        const lg = legs[f]; if (!lg.ank) return;
        const [X, Y, Z] = tg[f], g = gy(X, Z), slope = ground ? Math.atan2(gy(X + hx * .12, Z + hz * .12) - gy(X - hx * .12, Z - hz * .12), .24) : 0;
        let pitch = -slope;                                              // toe down is +; uphill lifts the toe
        if (spd[i] >= .04) {
          const ph = phi[i] - f * .5, u = ph - Math.floor(ph), duty = dutyAt(i);
          if (u < duty) { const late = Math.max(0, (u - duty * .7) / (duty * .3)); pitch += .45 * late * late; }   // heel-off at the end of stance
          else { const s = (u - duty) / (1 - duty); pitch += s < .5 ? .45 * (1 - s / .5) : -.18 * Math.sin(Math.PI * (s - .5) / .5 * .5) ; }   // toe-down after push-off, toe-up to meet the ground heel first
        }
        lg.ank.rotation.set(-(lg.hp.rotation.x + lg.kn.rotation.x) + pitch, 0, 0);
      });
      R.torso.rotation.y += .14 * c * w;
      if (R.poseName === 'walk' || R.poseName === 'run' || R.poseName === 'idle') {
        const A = R.L.arm, B = R.R.arm, aa = (.25 + .55 * amp) * w * (1 - .35 * rn);   // runners swing shorter, elbows bent
        A.sh.rotation.x = aa * c; B.sh.rotation.x = -aa * c;
        A.el.rotation.x = -(.15 + 1.25 * rn + .25 * Math.max(0, c) * w); B.el.rotation.x = -(.15 + 1.25 * rn + .25 * Math.max(0, -c) * w);
      }
    }
    // 2-bone IK in the leg's plane: hip → knee → ankle reaching an ankle target (world), knee bending forward
    const _ik = new THREE.Vector3();
    function legIK(R, lg, X, Y, Z) {
      const ankleUp = (R.hipY - .04 - lg.l1 - lg.l2);               // rest ankle height in rig units (feet rest on the ground)
      R.root.updateMatrixWorld(true);
      _ik.set(X, Y, Z); R.root.worldToLocal(_ik); _ik.y += ankleUp;   // foot-on-ground point (world) → rig space; the ankle sits ankleUp above it
      R.hips.updateMatrix(); const inv = R.hips.matrix.clone().invert(); _ik.applyMatrix4(inv);   // into hips space (the leg's parent)
      const dx = _ik.x - lg.hp.position.x, dy = _ik.y - lg.hp.position.y, dz = _ik.z - lg.hp.position.z;
      // exact solve: Rx swings the leg in its own plane, then Rz (outer, order ZXY) tilts that plane sideways onto the target
      // soft IK: near full extension the reach eases in exponentially, so the knee never snaps straight and pops back
      const l1 = lg.l1, l2 = lg.l2, down = Math.hypot(dx, dy), raw = Math.hypot(down, dz), full = l1 + l2, soft = .08 * full, da = full - soft;
      const Dsoft = raw > da ? da + soft * (1 - Math.exp(-(raw - da) / soft)) : raw;
      const D = Math.min(full - 1e-4, Math.max(Math.abs(l1 - l2) + 1e-4, Dsoft));
      const knee = Math.PI - Math.acos(Math.max(-1, Math.min(1, (l1 * l1 + l2 * l2 - D * D) / (2 * l1 * l2))));
      const a = Math.acos(Math.max(-1, Math.min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D))));
      const th = Math.atan2(dz, down);                              // forward angle of the hip→ankle line inside the leg plane
      lg.hp.rotation.order = 'ZXY'; lg.hp.rotation.set(-(th + a), 0, Math.atan2(dx, -dy)); lg.kn.rotation.set(knee, 0, 0);
    }
    // squash after touching down: arc keys mark a landing at their time
    function landing(T) {
      let best = 0;
      for (const c of ['pos', 'y']) (ch[c] || []).forEach((k, j, K) => {
        if (k.arc && j > 0 && !K[j - 1].arc && K[j - 1].e !== 'fall') { const d = K[j - 1].t - T;   // only from standing, not between bounces
          if (d >= 0 && d < .25) best = Math.max(best, .6 * Math.sin(Math.PI * (1 - d / .25))); }   // take-off: crouch before the jump
        if (k.arc || k.e === 'fall' || (c === 'y' && k.e === 'bounce')) { const d = T - k.t; if (d >= 0 && d < .35) best = Math.max(best, Math.exp(-d * 9) * Math.cos(d * 18) * (1 - d / .35)); if (d < 0 && d > -.06) best = Math.max(best, -.4 * (1 + d / .06)); } });
      return best;
    }
    function heading(T) {                                                 // yaw from the KEYED path (follow-through wobble never turns anyone round); when still, the last way it moved
      const bp = t => { const p = base('pos', t); return p ? p : [base('x', t) ?? 0, 0, base('z', t) ?? 0]; };
      const dir = t => { const a = bp(t - .05), b = bp(t + .05), dx = b[0] - a[0], dz = b[2] - a[2]; return Math.hypot(dx, dz) > .01 ? Math.atan2(dx, dz) : null; };   // > 0.1 m/s
      for (let t = T; t > T - 8; t -= .05) { const d = dir(t); if (d != null) return d; }
      for (let t = T; t < T + 8; t += .05) { const d = dir(t); if (d != null) return d; }
      return 0;
    }
    return tr;
  }
  function keysFocus(S, T) { const v = S.keys.at ? S.keys.at(T) : null, l = v && v.look; return typeof l === 'string' ? l : l ? new THREE.Vector3(...l) : null; }   // DOF focus = the keyed look target
  // camera keyframes for a shot: { t:[a,b], keys: kit.keys({ 0: { pos:[x,y,z], look:[x,y,z] | 'rigName', lens, fov, roll }, … }) }
  function camKeys(S, T) {
    const v = S.keys.at(T), _cl = new THREE.Vector3();
    if (v.pos) camera.position.set(...v.pos);
    if (typeof v.look === 'string') { const r = rigByName(v.look); if (r) { r.root.updateMatrixWorld(true); eyeOf(r, _cl); camera.lookAt(_cl); } }
    else if (v.look) camera.lookAt(_cl.set(...v.look));
    if (v.lens != null) state.fov = mmToFov(v.lens); else if (v.fov != null) state.fov = v.fov;
    if (v.shake) { camera.position.y += Math.sin(T * 53) * v.shake; camera.position.x += Math.sin(T * 41) * v.shake * .7; }   // key it up for an impact, back to 0 after
    return v;
  }
  function runShots(SHOTS, T) {
    let i = SHOTS.findIndex(s => T >= s.t[0] && T < s.t[1]); if (i < 0) i = T < SHOTS[0].t[0] ? 0 : SHOTS.length - 1;
    const S = SHOTS[i], k = sstep(S.t[0], S.t[1], T);
    const lens = S.lens ?? (S.shot && S.shot.lens), fv = S.fov ?? (lens != null ? (Array.isArray(lens) ? lens.map(mmToFov) : mmToFov(lens)) : 55);
    state.fov = Array.isArray(fv) ? fv[0] + (fv[1] - fv[0]) * k : fv;
    let kv = null;
    if (S.keys) { if (!S.keys.at) S.keys = keys(S.keys); kv = camKeys(S, T); }
    else if (S.shot) frameShot(S.shot, k, T); else { camera.position.copy(v3(S.cam[0], S.cam[1] || S.cam[0], k)); camera.lookAt(v3(S.look[0], S.look[1] || S.look[0], k)); }
    const roll = kv && kv.roll != null ? [kv.roll, kv.roll] : S.roll ?? (S.shot && S.shot.roll); if (roll) camera.rotateZ((Array.isArray(roll) ? roll[0] + (roll[1] - roll[0]) * k : roll) * Math.PI / 180);   // dutch angle (degrees)
    if (S.whip) camera.rotateY(S.whip * (1 - sstep(S.t[0], S.t[0] + .3, T)) * 1.3);
    dofShot(S, k, T);
    if (S.shake) { camera.position.y += Math.sin(T * 50) * S.shake; camera.position.x += Math.sin(T * 37) * S.shake; }
    const fin = S.fadeIn ? 1 - Math.min(1, (T - S.t[0]) / S.fadeIn) : 0, fout = S.fadeOut ? 1 - Math.min(1, (S.t[1] - T) / S.fadeOut) : 0;
    post.material.uniforms.uFade.value = Math.max(0, fin, fout); post.material.uniforms.uFadeColor.value.set(S.fadeColor || '#000000');
    const caps = S.caps || [], n = caps.length, u = (T - S.t[0]) / (S.t[1] - S.t[0]) * n, ci = Math.min(n - 1, Math.floor(u));
    const c = caps[ci], text = c == null ? '' : typeof c === 'string' ? c : c.text, who = c && typeof c === 'object' ? c.who : null;
    const talking = !!who && (u - ci) < .85;                       // short pause before the next caption
    [...rigs, ...actors].forEach(r => { if (r.name) r.talking = talking && r.name === who; });
    return { index: i, shot: S, k, caption: text, who };
  }

  // ---------------- lamps, wet ground, reflections ----------------
  // kit.lamp({ pos:[x,y,z], color, intensity, range, dir:[x,y,z] (spot; omit for omni), cone (deg), shadow, bulb, beam }) → lamp
  //   intensity ≈ how bright at 1 m; a street lamp is ~6–10, a window ~2. Up to 8 lamps; one (shadow:true) casts real shadows.
  // kit.wet({ amount, puddles, ripples }) — wet street: darker, glossy, puddles that mirror the scene, rain rings on them.
  const lamps = [];
  const beamMat = (color, k) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { uCol: { value: new THREE.Color(color) }, uK: { value: k }, uTime: U.uTime, uH: { value: 1 } },
    vertexShader: 'varying vec3 vW, vN; varying float vY; uniform float uH; void main(){ vec4 w = modelMatrix*vec4(position,1.); vW = w.xyz; vN = normalize(mat3(modelMatrix)*normal); vY = position.y/uH + .5; gl_Position = projectionMatrix*viewMatrix*w; }',
    fragmentShader: `uniform vec3 uCol; uniform float uK, uTime; varying vec3 vW, vN; varying float vY;
      float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719)))*43758.5); }
      void main(){ vec3 V = normalize(cameraPosition - vW); float edge = pow(abs(dot(normalize(vN), V)), 1.6);   // soft edges: thin where the cone is seen side-on
        float along = pow(vY, .7);                                                                            // brightest near the lamp, fading down
        float n = .75 + .25*sin(vW.y*9. + uTime*1.3 + vW.x*3.) * sin(vW.x*5. - uTime*.7);                    // drifting moisture
        gl_FragColor = vec4(uCol*uK*edge*edge*along*along*n*.07, 1.); }` });
  function lamp(o = {}) {
    if (lamps.length >= 8) { console.warn('kit.lamp: 8 lamps max'); return null; }
    const L = { pos: new THREE.Vector3(...(o.pos || [0, 4, 0])), color: new THREE.Color(o.color || '#ffc27a'), intensity: o.intensity ?? 8, range: o.range ?? 14,
      dir: o.dir ? new THREE.Vector3(...o.dir).normalize() : null, cone: o.cone ?? 55, shadow: !!o.shadow, objs: [] };
    if (o.bulb !== false) {                                                                                   // the bulb itself: unlit, bright enough to bloom and to show in puddles
      const b = part(new THREE.SphereGeometry(.13, 10, 8), mat(L.color.clone().lerp(new THREE.Color('#ffffff'), .55), null, { unlit: 1, noFog: 1 }), L.pos.x, L.pos.y, L.pos.z, world, { noOutline: true });
      b.scale.y = .6; L.objs.push(noCast(b));
    }
    if (o.beam && L.dir) {                                                                                    // light seen in the fog/rain under a spot
      const hgt = Math.min(L.range * .8, L.pos.y), r = Math.tan(Math.min(L.cone, 26) * Math.PI / 180) * hgt;   // the visible shaft is narrower than the light it casts
      const geo = new THREE.CylinderGeometry(.08, r, hgt, 24, 1, true), m = beamMat(L.color, o.beam === true ? 1 : o.beam); m.uniforms.uH.value = hgt;
      const cone = new THREE.Mesh(geo, m); cone.position.copy(L.pos).addScaledVector(L.dir, hgt / 2 + .05);
      cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), L.dir); world.add(noCast(cone)); L.objs.push(cone);
    }
    lamps.push(L); syncLamps(); return L;
  }
  function clearLamps() { lamps.length = 0; syncLamps(); }
  function syncLamps() {
    U.uLampN.value = lamps.length; U.uLampShadow.value = lamps.findIndex(l => l.shadow);
    lamps.forEach((l, i) => { U.uLampPos.value[i].set(l.pos.x, l.pos.y, l.pos.z, l.range); U.uLampCol.value[i].set(l.color.r, l.color.g, l.color.b).multiplyScalar(l.intensity);
      if (l.dir) U.uLampDir.value[i].set(l.dir.x, l.dir.y, l.dir.z, Math.cos(l.cone * Math.PI / 180)); else U.uLampDir.value[i].set(0, -1, 0, -2); });
  }
  const reflRT = new THREE.WebGLRenderTarget(256, 256, { type: THREE.HalfFloatType });
  reflRT.texture.minFilter = reflRT.texture.magFilter = THREE.LinearFilter; U.tRefl.value = reflRT.texture;
  const reflCam = new THREE.PerspectiveCamera(), _rv = new THREE.Vector3(), _rt = new THREE.Vector3(), _ru = new THREE.Vector3(), _rm = new THREE.Matrix4();
  function wet(o = {}) {
    if (o === false) o = { amount: 0 };
    U.uWet.value = o.amount ?? 1; U.uPuddle.value = o.puddles ?? .6; U.uRainI.value = o.ripples ?? 1; U.uReflOn.value = U.uWet.value > 0 ? 1 : 0;
  }
  function reflectionPass() {                                  // mirror the camera in the ground plane (y = 0) and render the scene into reflRT
    if (!U.uReflOn.value) return;
    const w = Math.max(64, rt.width >> 1), h = Math.max(64, rt.height >> 1); if (reflRT.width !== w || reflRT.height !== h) reflRT.setSize(w, h);
    camera.updateMatrixWorld(); _rm.extractRotation(camera.matrixWorld);
    _rv.copy(camera.position); _rv.y = -_rv.y;
    _rt.set(0, 0, -1).applyMatrix4(_rm).add(camera.position); _rt.y = -_rt.y;
    _ru.set(0, 1, 0).applyMatrix4(_rm); _ru.y = -_ru.y;
    reflCam.position.copy(_rv); reflCam.up.copy(_ru); reflCam.lookAt(_rt); reflCam.near = camera.near; reflCam.far = camera.far;
    reflCam.updateMatrixWorld(); reflCam.projectionMatrix.copy(camera.projectionMatrix); reflCam.layers.mask = camera.layers.mask;
    U.uReflMat.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(reflCam.projectionMatrix).multiply(reflCam.matrixWorldInverse);
    const shown = mirrorHide.map(o => o.visible); mirrorHide.forEach(o => o.visible = false); U.uReflPass.value = 1; const keep = U.uReflOn.value; U.uReflOn.value = 0;         // no reflections inside the reflection
    const inPond = mirrorHide.length + ponds.length > 0; if (inPond) U.tRefl.value = null;   // a pool is in the scene: never sample the mirror while drawing it (WebGL drops the draw)
    renderer.setRenderTarget(reflRT); renderer.clear(); renderer.render(scene, reflCam);
    if (inPond) U.tRefl.value = reflRT.texture;
    U.uReflPass.value = 0; U.uReflOn.value = keep; mirrorHide.forEach((o, i) => o.visible = shown[i]);
  }

  // ---------------- post pass + render ----------------
  const rt = new THREE.WebGLRenderTarget(320, 240, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthTexture: new THREE.DepthTexture(320, 240), depthBuffer: true });
  const glowRT = new THREE.WebGLRenderTarget(160, 120, { depthBuffer: false, type: THREE.HalfFloatType }); 
  const post = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: { tDiffuse: { value: rt.texture }, uLow: { value: new THREE.Vector2(320, 240) }, uOn: { value: 1 }, uSmooth: { value: 0 }, uMode: { value: 0 }, uTime: { value: 0 },
      tAir: { value: null }, uAir: { value: 0 }, tDepth: { value: rt.depthTexture }, uNear: { value: .05 }, uFar: { value: 260 }, uAo: { value: 0 }, uBloom: { value: 0 },
      uFilmic: { value: 0 }, uSat: { value: 1 }, uContrast: { value: 1 }, uVig: { value: 0 }, uGrain: { value: 0 }, uBW: { value: 0 },
      uShTint: { value: new THREE.Vector3(1, 1, 1) }, uHiTint: { value: new THREE.Vector3(1, 1, 1) }, uFade: { value: 0 }, uFadeColor: { value: new THREE.Color('#000') },
      uFlash: { value: 0 }, uFlashColor: { value: new THREE.Color('#fff') }, uChroma: { value: 0 }, uSpeed: { value: 0 },
      uShock: { value: new THREE.Vector4(0, 0, 0, 0) }, uImpact: { value: 0 }, uImpactPos: { value: new THREE.Vector3(.5, .5, 8) }, uImpactTint: { value: new THREE.Color('#fff') }, uFlashPos: { value: new THREE.Vector3(.5, .5, 0) }, uDof: { value: 0 }, uFocus: { value: 6 }, tGlow: { value: glowRT.texture }, uGlow: { value: 1 } },
    vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `uniform sampler2D tDiffuse, tDepth, tGlow, tAir; uniform float uAir; uniform float uGlow; uniform vec3 uImpactPos, uImpactTint, uFlashPos; uniform vec2 uLow; uniform float uOn, uSmooth, uMode, uTime, uNear, uFar, uAo, uBloom, uFilmic, uSat, uContrast, uVig, uGrain, uBW; uniform vec3 uShTint, uHiTint, uFadeColor, uFlashColor; uniform float uFade, uFlash, uChroma, uSpeed, uImpact, uDof, uFocus; uniform vec4 uShock; varying vec2 vUv;
    float lin(vec2 uv){ float d = texture2D(tDepth, uv).r*2.-1.; return 2.*uNear*uFar/(uFar+uNear-d*(uFar-uNear)); }
    float coc(float z){ return uDof * clamp(abs(z - uFocus)/max(z, .01) * 1.6, 0., 1.) * uLow.y * .011; }   // blur radius in px: 0 at the focus distance
    vec3 dof(vec2 uv, vec3 c0){                // depth of field: golden-angle gather; samples only count where they are blurred too → sharp subject edges, no halo
      float r = coc(lin(uv)); if(r < .6) return c0;
      vec3 acc = c0; float wsum = 1.;
      for(int i=1;i<16;i++){ float fi = float(i), d = sqrt(fi/16.)*r; float a = fi*2.39996;
        vec2 suv = uv + vec2(cos(a), sin(a))*d/uLow; float rs = coc(lin(suv));
        float w = smoothstep(d - 1., d + .5, rs); acc += texture2D(tDiffuse, suv).rgb*w; wsum += w; }
      return acc/wsum; }
    float ssao(vec2 uv){                       // screen-space AO from opposing sample pairs: flat ground/walls cancel out, creases and corners darken
      float zc = lin(uv); if(zc > uFar*.9) return 1.;
      float rs = uLow.y/1080., r = clamp(.3*uLow.y/zc, 2.*rs, 18.*rs), occ = 0.;
      float jit = fract(52.9829189*fract(dot(gl_FragCoord.xy, vec2(.06711056,.00583715))));   // per-pixel rotation → fine grain, no streaks
      for(int i=0;i<8;i++){ float a = (float(i) + jit)*.7854, k = .3 + .7*fract(float(i)*.618 + jit);
        vec2 o = vec2(cos(a), sin(a))*r*k/uLow;
        float d1 = zc - lin(uv+o), d2 = zc - lin(uv-o), crease = (d1 + d2)*.5;
        float range = 1. - smoothstep(.1, .35, max(abs(d1), abs(d2)));   // ignore depth jumps → no dark halo around limbs or boxes in front of a wall
        occ += smoothstep(.02, .25, crease) * range; }
      return 1. - uAo*min(1., occ/6.); }
    float m2(float a,float b){return mod(2.*a+3.*b,4.);}
    void main(){ vec2 px=floor(vUv*uLow); vec2 uv = uSmooth>.5 ? vUv : (px+.5)/uLow;
      if(uShock.w > 0.){ vec2 asp = vec2(uLow.x/uLow.y, 1.), d = (uv - uShock.xy)*asp; float r = length(d);         // shockwave: air ripple ring
        uv -= d/asp/max(r, 1e-4) * smoothstep(.06, 0., abs(r - uShock.z)) * uShock.w * .03; }
      vec3 c = texture2D(tDiffuse,uv).rgb;
      if(uDof>0.){ c = dof(uv, c); }
      if(uChroma>0.){ vec2 o = (vUv-.5)*uChroma/uLow*2.; c.r = texture2D(tDiffuse, uv+o).r; c.b = texture2D(tDiffuse, uv-o).b; }   // impact colour split
      if(uAir>.5){ vec4 air = texture2D(tAir, vUv); c = c*(1.-air.a) + air.rgb; }   // atmosphere (kit.air)
      c = mix(c*12.92, 1.055*pow(max(c,vec3(0.)), vec3(1./2.4)) - .055, step(.0031308, c));   // linear → sRGB: colours now match their hex values
      if(uMode>1.5 && uMode<2.5){ c.r = texture2D(tDiffuse, uv+vec2(.003,0.)).r; c.b = texture2D(tDiffuse, uv-vec2(.003,0.)).b;   // VHS
        c *= .9+.1*mod(floor(vUv.y*uLow.y),2.); c = mix(vec3(dot(c,vec3(.3,.59,.11))), c, .8);
        c += (fract(sin(dot(vUv*uTime,vec2(12.9898,78.233)))*43758.5453)-.5)*.06; }
      if(uAo>0.){ c *= ssao(uv); }
      if(uBloom>0.){ vec3 b = vec3(0.);                // soft glow from bright areas (sun-lit walls, sky, lamps)
        for(int i=0;i<12;i++){ float a = float(i)*.5236; for(int j=1;j<=2;j++){ vec2 o = vec2(cos(a),sin(a))*float(j)*7./uLow;
          b += max(pow(texture2D(tDiffuse, uv+o).rgb, vec3(1./2.2)) - .8, 0.); } }
        c += b/24.*uBloom*vec3(1.,.9,.75)*2.2; }
      if(uGlow>0.){ vec3 g = texture2D(tGlow, vUv).rgb*.5;   // selective bloom: VFX light only, wide soft halo (two rings)
        for(int i=0;i<10;i++){ float a = float(i)*.6283 + .3; vec2 o = vec2(cos(a)*uLow.y/uLow.x, sin(a));
          g += texture2D(tGlow, vUv + o*.015).rgb*.09 + texture2D(tGlow, vUv + o*.04).rgb*.05; }
        c += g*uGlow; }
      if(uFilmic>0.){ c *= 1.12; c = (c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); }                        // filmic tone curve
      float lum = dot(c,vec3(.3,.59,.11));
      c = mix(vec3(lum), c, uSat); c = (c-.5)*uContrast+.5;                                           // saturation, contrast
      c *= mix(uShTint, uHiTint, smoothstep(.15,.75,lum));                                            // split toning
      if(uBW>0.){ c = vec3(dot(c,vec3(.3,.59,.11))); }
      c *= 1.-uVig*pow(length(vUv-.5)*1.25, 2.);                                                       // vignette
      if(uGrain>0.){ c += (fract(sin(dot(vUv*(uTime+1.),vec2(12.9898,78.233)))*43758.5453)-.5)*uGrain; }
      float d = 0.; if(uOn>.5){ vec2 q=mod(px,4.); d=(4.*m2(mod(q.x,2.),mod(q.y,2.))+m2(floor(q.x/2.),floor(q.y/2.)))/16.-.47; }
      if(uMode>.5 && uMode<1.5){ float l=dot(c,vec3(.3,.59,.11))+d*.25; float i=floor(clamp(l,0.,.999)*4.);   // Game Boy
        c = i<1.? vec3(.06,.22,.06) : i<2.? vec3(.19,.38,.19) : i<3.? vec3(.55,.67,.06) : vec3(.61,.74,.06); }
      else if(uOn>.5) c=floor(c*31.+d+.5)/31.;
      if(uSpeed>0.){ vec2 v = vUv-.5; float a = atan(v.y, v.x), n = fract(sin(floor(a*38.)*91.7)*43758.5);   // manga speed lines
        float line = step(.55, n)*smoothstep(.22, .5, length(v*vec2(uLow.x/uLow.y, 1.))); c = mix(c, vec3(1.), line*uSpeed*.75); }
      if(uImpact > 0.){                         // anime impact frame: 1 = white shapes on black, 2 = negative, 3 = shapes in the hit colour; rays burst from the hit
        vec2 v = (vUv - uImpactPos.xy)*vec2(uLow.x/uLow.y, 1.); float r = length(v), a = atan(v.y, v.x);
        float n = fract(sin(floor(a*44.)*91.7)*43758.5), rays = step(.58, n)*smoothstep(.06, .3, r)*smoothstep(1.4, .5, r);
        float l = dot(c, vec3(.3,.59,.11)), z0 = lin(vUv), near = step(z0, uImpactPos.z);   // everything up to just behind the hit becomes the shape
        vec2 px = 1.5/uLow; float e = max(max(abs(lin(vUv + vec2(px.x, 0.)) - z0), abs(lin(vUv - vec2(px.x, 0.)) - z0)), max(abs(lin(vUv + vec2(0., px.y)) - z0), abs(lin(vUv - vec2(0., px.y)) - z0)));
        // ink that follows the form, like a hand-inked key frame: outline, inner lines, solid shadow side, hatching in the half-tone
        vec2 sp = vec2(px.x, 0.), tp = vec2(0., px.y);
        float zr = lin(vUv + sp), zl = lin(vUv - sp), zu = lin(vUv + tp), zd = lin(vUv - tp);
        float crease = step(.018*z0, max(abs(zr + zl - 2.*z0), abs(zu + zd - 2.*z0)));      // folds and corners: depth bends sharply (arm over body, box edges)
        vec3 W = vec3(.3,.59,.11); float gx = dot(texture2D(tDiffuse, vUv + sp).rgb - texture2D(tDiffuse, vUv - sp).rgb, W), gy = dot(texture2D(tDiffuse, vUv + tp).rgb - texture2D(tDiffuse, vUv - tp).rgb, W);
        float inner = step(.2, length(vec2(gx, gy)));                                       // colour borders: clothes, face, panels
        // surface normal from the depth slope (world size of a texel ≈ depth × .8 × uv step), lit from the upper left like the inked key
        vec2 tn = clamp(vec2((zr - zl)/(z0*.8*px.x*uLow.x/uLow.y*2.), (zu - zd)/(z0*.8*px.y*2.)), -4., 4.);
        float nl = dot(normalize(vec3(tn, 1.)), normalize(vec3(-.55, .5, .65)));
        float hz = z0*22., hl = abs(fract(hz) - .5)/max(fwidth(hz), 1e-4);                  // depth contours wrap around each shape, so the hatching bends with it
        float hd = fract((gl_FragCoord.x + gl_FragCoord.y)*.16);                             // diagonal hatch where the contours run too sparse
        float hatch = max((1. - smoothstep(.5, 1.5, hl))*step(fwidth(hz), .5), step(.62, hd));
        float tone = step(nl, .05) + hatch*step(nl, .38) + step(l, .12);                   // turned-away side solid ink, half-tone hatched, darkest colours stay ink
        float floor_ = smoothstep(.9, 1.8, tn.y - abs(tn.x));                              // ground seen at a grazing angle: keep it clean so the figure reads
        float ink = step(.25 + z0*.04, e) + crease + (inner + tone)*(1. - floor_);
        float s = max(near > .5 ? 1. - min(1., ink) : rays, smoothstep(.09, .03, r));
        vec3 fg = uImpact > 2.5 ? uImpactTint : vec3(1.), bg = uImpact > 2.5 ? uImpactTint*.06 : vec3(0.);
        c = uImpact > 1.5 && uImpact < 2.5 ? mix(fg, bg, s) : mix(bg, fg, s); }
      float fk = uFlashPos.z > 0. ? .3 + .7*exp(-pow(length((vUv - uFlashPos.xy)*vec2(uLow.x/uLow.y, 1.))/uFlashPos.z, 2.)) : 1.;   // flash centred on the hit: faces stay readable
      c = mix(c, uFlashColor, uFlash*fk*step(uImpact, 0.));
      c = mix(c, uFadeColor, uFade);
      gl_FragColor=vec4(c,1.); }`
  }));
  const postScene = new THREE.Scene(); postScene.add(post); const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  // ?ss=2 supersamples smooth styles (renders 2× each way, the post pass averages 2×2 texels per pixel): clean edges for final renders.
  // Pixel styles (lowRes) keep their deliberate low resolution.
  const SS = Math.min(3, Math.max(1, +new URLSearchParams(location.search).get('ss') || 1));
  function resize(w = innerWidth, h = innerHeight) {
    renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
    const st = STYLES[state.style], k = st.lowRes ? st.lowRes / Math.min(w, h) : renderer.getPixelRatio() * SS;
    const lw = Math.round(w * k), lh = Math.round(h * k); rt.setSize(lw, lh); glowRT.setSize(Math.max(1, lw >> 1), Math.max(1, lh >> 1)); post.material.uniforms.uLow.value.set(lw, lh); U.uRes.value.set(lw, lh);
  }
  function applyStyle(name) {
    state.style = name; const st = STYLES[name];
    const ms = st.lowRes ? 0 : 4; if (rt.samples !== ms) { rt.samples = ms; rt.dispose(); }   // 4× MSAA for smooth styles
    U.uSnap.value = st.snap; U.uAffine.value = st.affine; U.uBands.value = st.bands; applyFog();
    U.uShadow.value = st.shadow ?? .5; U.uPcf.value = st.pcf ?? 0; U.uSpec.value = st.spec || 0; U.uSmoothN.value = st.smoothN || 0; U.uRim.value = st.rim ?? .35;
    U.uKey.value = st.key || 1; U.uFill.value = st.fill || 1; U.uSpread.value = st.spread || 1;
    const pu = post.material.uniforms; pu.uOn.value = st.dither; pu.uSmooth.value = st.smooth; pu.uMode.value = st.post || 0; pu.uAo.value = st.ao || 0; pu.uBloom.value = st.bloom || 0; pu.uFilmic.value = st.filmic || 0; pu.uSat.value = st.sat ?? 1; pu.uContrast.value = st.contrast ?? 1;
    pu.uGlow.value = st.glow ?? .8; pu.uVig.value = st.vig || 0; pu.uGrain.value = st.grain || 0; pu.uBW.value = st.bw || 0; pu.uShTint.value.set(...(st.shTint || [1, 1, 1])); pu.uHiTint.value.set(...(st.hiTint || [1, 1, 1]));
    const f = st.smooth ? THREE.LinearFilter : THREE.NearestFilter, tf = st.crispTex ? THREE.NearestFilter : f; rt.texture.minFilter = rt.texture.magFilter = f; rt.texture.needsUpdate = true;
    allTex.forEach(t => { if (t.userData.crisp) return; t.magFilter = t.userData.linear ? THREE.LinearFilter : tf; t.needsUpdate = true; }); outlines.forEach(o => o.visible = !!st.outline); resize();
  }
  // ---------------- shadow map: depth from the sun, centred a little in front of the camera ----------------
  const SH = window.__vibePreview ? 1024 : 4096;
  const shadowRT = new THREE.WebGLRenderTarget(SH, SH, { depthTexture: new THREE.DepthTexture(SH, SH), depthBuffer: true });
  U.uShadowMap.value = shadowRT.depthTexture; U.uShadowTexel.value = 1 / SH;
  const lightCam = new THREE.OrthographicCamera(-30, 30, 30, -30, .5, 200), depthMat = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide });
  camera.layers.enable(1);
  const _dir = new THREE.Vector3(), _c = new THREE.Vector3();
  const spotCam = new THREE.PerspectiveCamera(90, 1, .2, 40);
  function shadowPass() {
    if (U.uShadow.value <= 0) return;
    const SL = lamps.find(l => l.shadow);
    if (SL) {                                                  // a shadow-casting lamp: perspective depth from the bulb along its cone
      spotCam.fov = Math.min(150, (SL.dir ? SL.cone : 75) * 2 + 10); spotCam.far = SL.range; spotCam.updateProjectionMatrix();
      spotCam.position.copy(SL.pos); _c.copy(SL.pos).add(SL.dir || new THREE.Vector3(0, -1, 0)); spotCam.up.set(0, 0, 1); spotCam.lookAt(_c); spotCam.updateMatrixWorld();
      U.uShadowMat.value.multiplyMatrices(spotCam.projectionMatrix, spotCam.matrixWorldInverse);
      const bg = scene.background; scene.background = null; scene.overrideMaterial = depthMat; lamps.forEach(l => l.objs.forEach(o => o.visible = false));
      renderer.setRenderTarget(shadowRT); renderer.clear(); renderer.render(scene, spotCam);
      scene.overrideMaterial = null; scene.background = bg; lamps.forEach(l => l.objs.forEach(o => o.visible = true)); return;
    }
    camera.getWorldDirection(_dir); _c.copy(camera.position).addScaledVector(_dir, 16); _c.y = 0;
    const step = 60 / SH * 4; _c.x = Math.round(_c.x / step) * step; _c.z = Math.round(_c.z / step) * step;   // less shimmer
    lightCam.position.copy(_c).addScaledVector(U.uLight.value, 100); lightCam.lookAt(_c); lightCam.updateMatrixWorld();
    U.uShadowMat.value.multiplyMatrices(lightCam.projectionMatrix, lightCam.matrixWorldInverse);
    const bg = scene.background; scene.background = null; scene.overrideMaterial = depthMat;
    renderer.setRenderTarget(shadowRT); renderer.clear(); renderer.render(scene, lightCam);
    scene.overrideMaterial = null; scene.background = bg;
  }
  // ---------------- voices: real audio loudness drives mouths (see scripts/envelope.py) ----------------
  const voices = [], captions = [];
  function captionTrack(lines) {
    const tokenizer = new Intl.Segmenter('th', {granularity: 'word'});
    for (const line of lines) {
      const {start, end, t, who} = line;
      if (!(end > start && start >= 0) || (captions.length && captions.at(-1).end > start + .001))
        throw Error('Captions must be ordered and non-overlapping');
      let words;
      if (line.words?.length) {
        words = line.words.map(w => ({text: w.text, start: t + w.start, end: t + w.end}));
      } else {
        const tokens = [];
        for (const {segment, isWordLike} of tokenizer.segment(line.text)) {
          if (!isWordLike && tokens.length) tokens[tokens.length - 1] += segment;
          else tokens.push(segment);
        }
        // Weight by written length over active voice frames, skipping long silences.
        const voice = voices.find(v => v.name === who && v.start === t);
        const speech = [];
        voice?.env.forEach((level, i) => {
          const tick = t + i / voice.fps;
          if (level > .08 && tick >= start && tick < end) speech.push(tick);
        });
        const weight = tokens.map(s => Math.max(1, s.trim().replace(/\p{M}/gu, '').length));
        const total = weight.reduce((a, b) => a + b, 0);
        let cursor = start, sum = 0;
        words = tokens.map((text, i) => {
          const from = cursor, ratio = (sum += weight[i]) / total;
          cursor = ratio === 1 ? end : speech.length >= total ?
            speech[Math.floor(speech.length * ratio)] : start + (end - start) * ratio;
          return {text, start: from, end: cursor};
        });
      }
      captions.push({...line, words});
    }
  }

  function paintCaption(element, time) {
    const line = captions.find(c => c.start <= time && time < c.end);
    if (!line) { element.replaceChildren(); element.hidden = true; return; }
    if (line.kinetic) {
      element._line = null;
      motion.caption(element, line.words, time, line);
      element.hidden = false;
      return;
    }
    element._motionWords = null;
    element.hidden = false;
    if (element._line !== line || !element.childElementCount) {
      element._line = line;
      element.replaceChildren(...line.words.map(w => {
        const span = document.createElement('span');
        span.style.cssText = 'display:inline-block;white-space:pre-wrap;transform-origin:center bottom';
        span.textContent = w.text;
        return span;
      }));
    }
    line.words.forEach((word, i) => {
      const span = element.children[i], on = time >= word.start && time < word.end;
      const strong = line.emphasis?.includes(word.text.trim());
      span.style.color = on ? line.color || '#FFE356' : '';
      span.style.transform = on && !state.calm ? 'scale(' + (1 + (strong ? .17 : .08) *
        Math.sin(Math.PI * Math.min(1, (time - word.start) / .2))) + ')' : '';
    });
  }

  // Called by the preview checker only. Screen-space warnings are review prompts.
  function inspectFrame(shots, time, element) {
    const notes = [], w = innerWidth, h = innerHeight, tall = w / h < .7;
    const cap = element && !element.hidden && element.textContent ? element : document.getElementById('cap');
    let bounds = null;
    if (cap && cap.textContent && !cap.hidden) {
      const range = document.createRange();
      range.selectNodeContents(cap);
      bounds = range.getBoundingClientRect();
      if (bounds.left < w * .05 || bounds.right > w * (tall ? .89 : .95) || bounds.top < h * .05 ||
          bounds.bottom > h * (tall ? .833 : .88)) notes.push('caption outside safe area');
    }
    const active = shots?.find(s => time >= s.t[0] && time < s.t[1]);
    const subjects = [active?.shot?.on].flat().filter(Boolean);
    const ray = new THREE.Raycaster();
    for (const r of rigs) {
      const expected = subjects.includes(r.name) || subjects.includes(r);
      let visible = true;
      for (let obj = r.root; obj; obj = obj.parent) visible &&= obj.visible;
      const eye = eyeOf(r, new THREE.Vector3());
      const point = eye.clone().project(camera);
      if (!visible || Math.max(Math.abs(point.x), Math.abs(point.y), Math.abs(point.z)) > 1) {
        if (expected) notes.push('subject outside frame: ' + r.name);
        continue;
      }
      if (expected) {
        const dir = eye.clone().sub(camera.position);
        ray.far = dir.length() - .15;
        ray.set(camera.position, dir.normalize());
        const hit = ray.intersectObject(world, true).find(({object}) => {
          if (object.material?.transparent) return false;
          for (let o = object; o; o = o.parent) if (!o.visible || o === r.root) return false;
          return true;
        });
        if (hit) notes.push('possible obstruction: ' + r.name);
      }
      if (r._carry && r._carry.prop.userData.screen && r._carry.use !== 'show' && r._carry.use !== 'side') {   // held screen must face its reader
        const pr = r._carry.prop, n = pr.localToWorld(new THREE.Vector3(0, 0, 1)).sub(pr.getWorldPosition(new THREE.Vector3())), to = eye.clone().sub(pr.getWorldPosition(new THREE.Vector3()));
        if (n.dot(to) < 0) notes.push('held screen faces away from ' + r.name + ' (use R.carry(prop, { use: \'look\' }))'); }
      const box = faceBox(r);
      if (bounds && box && !box.isEmpty()) {
        const rect = new THREE.Box2();
        for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y])
          for (const z of [box.min.z, box.max.z]) {
            const p = new THREE.Vector3(x, y, z).project(camera);
            rect.expandByPoint(new THREE.Vector2((1 + p.x) * w / 2, (1 - p.y) * h / 2));
          }
        if (rect.min.x < bounds.right && rect.max.x > bounds.left && rect.min.y < bounds.bottom && rect.max.y > bounds.top)
          notes.push('caption may cover face: ' + r.name);
      }
    }
    // a prop between the camera and the subject that fills much of the frame (an umbrella canopy, a held sign, a bag):
    //   a 9 × 9 grid of rays through the frame, counting the ones a prop stops before they reach the subject's distance
    const near = subjects.map(x => rigByName(x)).filter(Boolean).map(r => eyeOf(r, new THREE.Vector3()).distanceTo(camera.position));
    const subjectDist = near.length ? Math.min(...near) : Infinity, roots = new Set([...rigs, ...actors].map(r => r.root));
    const props = new Set([...world.children, ...rigs.filter(r => r._carry).map(r => r._carry.prop)]);
    const fb = new THREE.Box3(), sz = new THREE.Vector3(), pray = new THREE.Raycaster(), nd = new THREE.Vector2();
    camera.updateMatrixWorld(true);
    if (subjectDist < Infinity) for (const g of props) {
      if (!g || !g.visible || roots.has(g)) continue;
      fb.setFromObject(g); if (fb.isEmpty()) continue;
      fb.getSize(sz); if (Math.max(sz.x, sz.y, sz.z) > 3) continue;                 // sets, walls and ground: not props
      if (fb.distanceToPoint(camera.position) > subjectDist - .2) continue;          // only what stands in front of the subject
      let hit = 0; const sides = [];                                                // count back faces too (camera under a canopy)
      g.traverse(m => { if (m.isMesh && m.material && !Array.isArray(m.material)) { sides.push([m.material, m.material.side]); m.material.side = THREE.DoubleSide; } });
      for (let gy = 0; gy < 9; gy++) for (let gx = 0; gx < 9; gx++) {
        pray.setFromCamera(nd.set((gx + .5) / 4.5 - 1, (gy + .5) / 4.5 - 1), camera); pray.far = subjectDist - .2;
        if (pray.intersectObject(g, true).some(({ object }) => { for (let o = object; o; o = o.parent) if (!o.visible) return false; return !object.material?.transparent; })) hit++;
      }
      sides.forEach(([m, sd]) => { m.side = sd; });
      const fill = hit / 81;
      if (fill > .3) notes.push(`foreground prop ${g.name || 'unnamed'} fills about ${Math.round(fill * 100)}% of the frame (move the camera or the prop, or lower it out of shot)`);
    }
    return notes;
  }
  function voice(name, envelope, start = 0, engine = 'recording') {
    voices.push({ name, env: envelope.env || envelope, fps: envelope.fps || 30, start, engine });
  }
  function applyVoices(time) {
    [...rigs, ...actors].forEach(r => {
      r.voiceLevel = null;
      if (voices.some(v => v.name === r.name)) r.talking = false;
    });
    voices.forEach(v => { const i = Math.floor((time - v.start) * v.fps); if (i < 0 || i >= v.env.length) return;
      [...rigs, ...actors].forEach(r => { if (r.name === v.name) { r.voiceLevel = Math.max(r.voiceLevel || 0, v.env[i]); r.talking = r.voiceLevel > .08; } }); });
  }
  // ---------------- VFX: particles, cartoon marks, text pops, screen effects ----------------
  // All stateless: every particle's position is a formula of time (birth, velocity, gravity, drag),
  // so any frame can be drawn in any order — what render.py and Remotion need.
  const vfxTime = { value: 0 }, vfxItems = [], screenFx = [], vfxCues = [];
  const CAMU = { value: camera.position };   // particles that wrap around the camera read its live position
  const GLOW_LAYER = 2, GLOW = { depth: { value: null }, pass: { value: 0 } };   // selective bloom: only layer-2 things glow
  const PVS = `uniform float uTime, uT0, uGrav, uDrag, uGrow, uStreak, uStreakV, uLoop, uFogNear, uFogFar, uWobble; uniform vec3 uOrigin, uWrap, uCam; uniform vec2 uRes;
  attribute float aBirth, aLife, aSize, aSeed, aEnd; attribute vec3 aVel, aColor;
  varying float vAge, vSeed, vFog; varying vec3 vColor;
  void main(){
    float t = uTime - uT0 - aBirth; if(uLoop > .5) t = mod(t, aLife);
    vAge = t / aLife; vSeed = aSeed; vColor = aColor;
    float dt = max(t, 0.), k = uDrag > 0. ? (1. - exp(-uDrag*dt))/uDrag : dt;
    vec3 v = aVel*(uDrag > 0. ? exp(-uDrag*dt) : 1.) + vec3(0., uGrav*dt, 0.);
    vec3 p = uOrigin + position + aVel*k + vec3(0., .5*uGrav*dt*dt, 0.);
    if(uWobble > 0.){ float w = uTime + aSeed*40.; p += vec3(sin(w*1.3 + aSeed*17.), .5*sin(w*.9), cos(w*1.1 + aSeed*23.)) * uWobble; }   // drifting / fluttering
    if(uWrap.x > 0.){ p.xz = uCam.xz + mod(p.xz - uCam.xz + uWrap.xz*.5, uWrap.xz) - uWrap.xz*.5; }      // endless volume around the camera
    vec4 mh = viewMatrix*vec4(p, 1.);                                        // the head, before the tail
    p -= normalize(v + vec3(1e-4)) * aEnd * uStreak * (uStreakV > .5 ? clamp(length(v)*.1, .12, 1.6) : 1.);   // line particles: tail behind the head (streakV: as long as the speed)
    vec4 mv = viewMatrix*vec4(p, 1.); gl_Position = projectionMatrix*mv;
    if(t < 0. || vAge > 1.) gl_Position = vec4(2., 2., 2., 1.);             // not born yet / dead → off screen
    if(uWrap.x > 0. && -mh.z < 1.8) gl_Position = vec4(2., 2., 2., 1.);     // ambient rain/snow never streaks across the lens
    gl_PointSize = max(1., aSize*max(.05, 1. + uGrow*vAge) * projectionMatrix[1][1]*uRes.y*.5 / -mv.z);
    if(uWrap.x > 0.) gl_PointSize = min(gl_PointSize, uRes.y*.025);         // ambient bits never balloon in front of the lens
    vFog = smoothstep(uFogNear, uFogFar, -mv.z); }`;
  const PFS = `uniform sampler2D uTex; uniform vec3 uC0, uC1, uC2, uFogColor, uSunColor, uSky; uniform float uAlpha, uSoft, uAdd, uFlicker, uSquare, uLine, uUseAttr, uTexOn, uSpin, uLit, uDiff, uAmb, uFadeIn;
  uniform sampler2D tSceneDepth; uniform float uGlowPass; uniform vec2 uRes;
  varying float vAge, vSeed, vFog; varying vec3 vColor;
  void main(){
    if(uGlowPass > .5 && gl_FragCoord.z > texture2D(tSceneDepth, gl_FragCoord.xy/uRes).r + 1e-4) discard;   // glow pass: hidden behind walls → no glow
    float m = 1.;
    if(uLine < .5){
      vec2 q = gl_PointCoord - .5; float r = vSeed*6.283 + vAge*uSpin, cs = cos(r), sn = sin(r);
      q = mat2(cs, -sn, sn, cs)*q;
      if(uTexOn > .5) m = texture2D(uTex, q + .5).a*step(abs(q.x), .5)*step(abs(q.y), .5);      // noisy puff / flame / glow sprite
      else { float d = dot(q, q)*4.; m = uSquare > .5 ? (uSpin > 0. ? step(abs(q.x), .45)*step(abs(q.y), .5*(.25 + .75*abs(sin(vAge*uSpin*2.5 + vSeed*9.)))) : 1.) :   // spinning squares tumble (leaves)
           uSoft > .5 ? 1. - smoothstep(.2, 1., d) : step(d, 1.); } }
    if(m < .01) discard;
    vec3 c = uUseAttr > .5 ? vColor : vAge < .5 ? mix(uC0, uC1, vAge*2.) : mix(uC1, uC2, vAge*2. - 1.);
    if(uLit > .5) c *= uSky*uAmb*1.3 + uSunColor*uDiff*.75*(.6 + .4*(1. - gl_PointCoord.y));   // smoke picks up the scene light, brighter on top
    float a = uAlpha*m*(1. - smoothstep(.55, 1., vAge))*smoothstep(0., uFadeIn, vAge + .001);
    if(uFlicker > 0.) a *= .65 + .35*sin(vSeed*91. + vAge*47.);
    c = mix(c, uFogColor, vFog*.85);
    gl_FragColor = uAdd > .5 ? vec4(c*a, 1.) : vec4(c, a); }`;
  function noiseTex(kind) {
    const N = 64, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'), img = g.createImageData(N, N);
    const h = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7 + kind.length * 17) * 43758.5453; return s - Math.floor(s); };
    const vn = (x, y) => { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
      return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v; };
    const fbm = (x, y) => vn(x, y) * .5 + vn(x * 2.1, y * 2.1) * .25 + vn(x * 4.3, y * 4.3) * .15 + vn(x * 8.7, y * 8.7) * .1;
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const dx = (x + .5) / N * 2 - 1, dy = (y + .5) / N * 2 - 1, r = Math.hypot(dx, dy * (kind === 'flame' ? .7 : 1)); let a;
      if (kind === 'glow') a = Math.max(0, 1 - r) ** 2.2;
      else { const n = fbm(x / 9, y / 9); a = Math.max(0, Math.min(1, (1 - r * 1.15) * 1.6 + (n - .5) * 1.4)) * (kind === 'flame' ? Math.max(0, 1 - (dy + 1) * .35) + .3 : 1); }
      const i = (y * N + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = 255; img.data[i + 3] = Math.round(Math.max(0, Math.min(1, a)) * 255); }
    g.putImageData(img, 0, 0); const t = new THREE.CanvasTexture(c); t.minFilter = THREE.LinearFilter; t.magFilter = THREE.LinearFilter; return t;
  }
  const PTEX = { puff: noiseTex('puff'), flame: noiseTex('flame'), glow: noiseTex('glow') };
  // low-level emitter: o = { count, t, dur, burst, life:[a,b], pos()->[x,y,z], vel()->[x,y,z], size:[a,b], grav, drag, grow, c0, c1,
  //                          colors:[...], alpha, soft, add, flicker, square, line, streak, loop, at:[x,y,z], follow: rig|Object3D, lift }
  function emit(o) {
    const sd = seed; seed = 1000 + vfxItems.length * 97 + (o.seed || 0);
    const n = Math.max(1, Math.round(o.count)), per = o.line ? 2 : 1, R = (a, b) => a + (b - a) * rnd();
    const P = new Float32Array(n * per * 3), V = new Float32Array(n * per * 3), Cc = new Float32Array(n * per * 3), B = [], L = [], S = [], E = [], Sd = [];
    const cols = (o.colors || []).map(c => new THREE.Color(c));
    for (let i = 0; i < n; i++) {
      const birth = o.burst ? R(0, .05) : (i / n) * (o.dur || 1), life = R(...(o.life || [1, 1])), p = o.pos ? o.pos() : [0, 0, 0], v = o.vel ? o.vel() : [0, 0, 0];
      const size = R(...(o.size || [.1, .1])), s = rnd(), col = cols.length ? cols[Math.floor(rnd() * cols.length)] : null;
      for (let e = 0; e < per; e++) { const j = i * per + e; P.set(p, j * 3); V.set(v, j * 3); if (col) Cc.set([col.r, col.g, col.b], j * 3); B.push(birth); L.push(life); S.push(size); Sd.push(s); E.push(e); }
    }
    seed = sd;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('aVel', new THREE.BufferAttribute(V, 3));
    g.setAttribute('aColor', new THREE.BufferAttribute(Cc, 3));
    [['aBirth', B], ['aLife', L], ['aSize', S], ['aSeed', Sd], ['aEnd', E]].forEach(([k, a]) => g.setAttribute(k, new THREE.Float32BufferAttribute(a, 1)));
    const m = new THREE.ShaderMaterial({ vertexShader: PVS, fragmentShader: PFS, transparent: true, depthWrite: false,
      blending: o.add ? THREE.AdditiveBlending : THREE.NormalBlending,
      uniforms: { uTime: vfxTime, uRes: U.uRes, uFogNear: U.uFogNear, uFogFar: U.uFogFar, uFogColor: U.uFogColor,
        uT0: { value: o.t || 0 }, uGrav: { value: o.grav || 0 }, uDrag: { value: o.drag || 0 }, uGrow: { value: o.grow || 0 }, uStreak: { value: o.streak || 0 }, uStreakV: { value: o.streakV ? 1 : 0 },
        uLoop: { value: o.loop ? 1 : 0 }, uOrigin: { value: new THREE.Vector3(...(o.at || [0, 0, 0])) },
        uC0: { value: new THREE.Color(o.c0 || '#ffffff') }, uC1: { value: new THREE.Color(o.c1 || o.c0 || '#ffffff') }, uAlpha: { value: o.alpha ?? 1 },
        uSoft: { value: o.soft ? 1 : 0 }, uAdd: { value: o.add ? 1 : 0 }, uFlicker: { value: o.flicker ? 1 : 0 }, uSquare: { value: o.square ? 1 : 0 },
        uLine: { value: o.line ? 1 : 0 }, uUseAttr: { value: cols.length ? 1 : 0 },
        uC2: { value: new THREE.Color(o.c2 || o.c1 || o.c0 || '#ffffff') }, uTex: { value: PTEX[o.tex] || PTEX.glow }, uTexOn: { value: o.tex ? 1 : 0 },
        uSpin: { value: o.spin || 0 }, uLit: { value: o.lit ? 1 : 0 }, uFadeIn: { value: o.fadeIn || .06 },
        uSunColor: U.uSunColor, uSky: U.uSky, uDiff: U.uDiff, uAmb: U.uAmb, tSceneDepth: GLOW.depth, uGlowPass: GLOW.pass,
        uWobble: { value: o.wobble || 0 }, uWrap: { value: new THREE.Vector3(...(o.wrap ? [o.wrap, 0, o.wrap] : [0, 0, 0])) }, uCam: CAMU } });
    const obj = o.line ? new THREE.LineSegments(g, m) : new THREE.Points(g, m);
    obj.frustumCulled = false; obj.renderOrder = 2; world.add(noCast(obj)); if (o.add || o.glow) obj.layers.enable(GLOW_LAYER);   // additive light (sparks, fire, flashes) blooms
    const item = { obj, m, follow: o.follow, lift: o.lift || 0, side: o.side || 0 }; vfxItems.push(item); return item;
  }
  const rr = (a, b) => a + (b - a) * rnd();
  const dirSphere = (up = 0) => { const z = rr(up, 1), a = rr(0, 6.283), r = Math.sqrt(1 - z * z); return [r * Math.cos(a), z, r * Math.sin(a)]; };
  const S3 = (v, s) => v.map(x => x * s);
  // presets: kit.vfx(name, { t, at:[x,y,z] | follow: rig, dur, scale, color, dir:[x,y,z] })
  const VFX = {
    sparks: o => { const sp = { ...o, burst: 1, life: [.35, 1], vel: () => S3(dirSphere(.1), rr(3, 13) * o.s), grav: -9.8, drag: 1.1, c0: '#ffffff', c1: o.color || '#ffc25a', c2: '#ff5a10', add: 1, flicker: 1 };
      emit({ ...sp, count: 60 * o.k, line: 1, streak: .45 * o.s, streakV: 1, seed: 1 });     // streak trails, long while fast, short as they slow
      return emit({ ...sp, count: 60 * o.k, size: [.06 * o.s, .16 * o.s], grow: -.7, seed: 1, tex: 'glow' }); },   // glowing heads (same seed → same paths)
    smoke: o => emit({ ...o, count: 28 * o.dur * o.k, life: [1.6, 2.6], pos: () => [rr(-.2, .2) * o.s, 0, rr(-.2, .2) * o.s], vel: () => [rr(-.25, .25), rr(.5, 1.1) * o.s, rr(-.25, .25)],
      drag: .35, size: [.45 * o.s, .7 * o.s], grow: 2.6, c0: o.color || '#6d6a66', c1: o.color || '#9a9792', c2: '#c9c6c0', alpha: .42, tex: 'puff', spin: 1.2, lit: 1, fadeIn: .15 }),
    dust: o => emit({ ...o, burst: 1, count: 36 * o.k, life: [.6, 1.1], pos: () => { const a = rr(0, 6.283); return [Math.cos(a) * .2 * o.s, .05, Math.sin(a) * .2 * o.s]; },
      vel: () => { const a = rr(0, 6.283), v = rr(1, 2.4) * o.s; return [Math.cos(a) * v, rr(.1, .6), Math.sin(a) * v]; }, drag: 2.2, size: [.4 * o.s, .6 * o.s], grow: 2.4,
      c0: o.color || '#b9a27c', c1: '#cdb994', c2: '#e2d6bf', alpha: .5, tex: 'puff', spin: .8, lit: 1, fadeIn: .1 }),
    spray: o => { const d = new THREE.Vector3(...(o.dir || [0, 1, 0])).normalize();
      return emit({ ...o, count: 150 * o.dur * o.k, life: [.6, 1.1], vel: () => { const v = d.clone().add(new THREE.Vector3(rr(-.15, .15), rr(-.15, .15), rr(-.15, .15))).normalize().multiplyScalar(rr(6, 9) * o.s); return [v.x, v.y, v.z]; },
        grav: -9.8, size: [.09 * o.s, .14 * o.s], c0: o.color || '#16120e', c1: o.color || '#2a221a', alpha: .95, tex: 'glow' }); },
    fire: o => { light({ t: o.t, dur: o.dur + .4, at: [(o.at || [0, 0, 0])[0], (o.at || [0, 0, 0])[1] + .6, (o.at || [0, 0, 0])[2]], color: '#ff8a2a', intensity: 3 * o.s, flicker: 1 });
      emit({ ...o, count: 25 * o.dur * o.k, life: [.8, 1.6], pos: () => [rr(-.2, .2) * o.s, rr(.2, .6), rr(-.2, .2) * o.s], vel: () => [rr(-.4, .4), rr(1.5, 3) * o.s, rr(-.4, .4)], drag: .4,
        size: [.04, .07], c0: '#fff1b0', c1: '#ff8a2a', c2: '#ff3d00', add: 1, flicker: 1, tex: 'glow', seed: 3 });     // rising embers
      return emit({ ...o, count: 90 * o.dur * o.k, life: [.4, .85], pos: () => [rr(-.25, .25) * o.s, rr(0, .1), rr(-.25, .25) * o.s], vel: () => [rr(-.2, .2), rr(1.2, 2.4) * o.s, rr(-.2, .2)],
      drag: .8, size: [.5 * o.s, .75 * o.s], grow: -.55, c0: '#ffe9a8', c1: '#ff9a1f', c2: '#b8220a', alpha: .7, add: 1, flicker: 1, tex: 'flame', spin: .6 }); },
    explosion: o => { light({ t: o.t, dur: .9, at: o.at || [0, 1, 0], color: '#ffa040', intensity: 10 * o.s }); shockwave({ t: o.t, at: [(o.at || [0, 0, 0])[0], 0, (o.at || [0, 0, 0])[2]], size: 1.4 * o.s, power: 1.5 });
      emit({ ...o, burst: 1, count: 70 * o.k, life: [.25, .6], vel: () => S3(dirSphere(-.2), rr(2, 5) * o.s), drag: 3, size: [.9 * o.s, 1.4 * o.s], grow: .6,
        c0: '#fff2c0', c1: '#ffa531', c2: '#a8300c', alpha: .75, add: 1, flicker: 1, tex: 'flame', spin: 2 });                                   // fireball
      emit({ ...o, burst: 1, count: 1, life: [.18, .18], size: [5 * o.s, 5 * o.s], grow: .5, c0: '#fff3c4', alpha: .55, add: 1, tex: 'glow' });       // flash glow
      VFX.sparks({ ...o, k: o.k * 1.4 }); VFX.dust({ ...o, at: [(o.at || [0, 0, 0])[0], 0, (o.at || [0, 0, 0])[2]], s: o.s * 1.5 });
      return VFX.smoke({ ...o, t: o.t + .12, dur: .9, s: o.s * 1.6, color: '#3e3a36' }); },
    rain: o => emit({ ...o, loop: 1, wrap: 30, count: 1100 * o.k, life: [.9, .9], pos: () => [rr(-15, 15), rr(0, 20), rr(-15, 15)], vel: () => [-1.5, -22, 0],
      line: 1, streak: .45, c0: o.color || '#a9c6e6', alpha: .45 }),
    snowfall: o => emit({ ...o, loop: 1, wrap: 30, wobble: .25, count: 700 * o.k, life: [14, 14], pos: () => [rr(-15, 15), rr(4, 18), rr(-15, 15)], vel: () => [rr(-.3, .3), -1.1, rr(-.3, .3)],
      size: [.07, .11], c0: '#ffffff', alpha: .9, soft: 1 }),
    confetti: o => emit({ ...o, burst: 1, count: 130 * o.k, life: [2.4, 3.4], vel: () => { const d = dirSphere(.55); return S3(d, rr(4, 7.5) * o.s); }, grav: -4, drag: 1.4,
      size: [.06 * o.s, .09 * o.s], colors: ['#ff4d6d', '#ffd23f', '#3ec1d3', '#7bd389', '#9d6bff', '#ffffff'], square: 1 }),
    steam: o => { [-1, 1].forEach(sd => emit({ ...o, side: sd, count: 26 * o.dur * o.k, life: [.5, .8], vel: () => [sd * rr(.3, .6), rr(.7, 1.2), 0], drag: .6,
      size: [.1, .14], grow: 2.4, c0: '#ffffff', c1: '#f4f4f4', c2: '#e8e8e8', alpha: .75, tex: 'puff', spin: 1.5, fadeIn: .1 })); return true; },
    // ---- environment life (loop forever, wrap around the camera; kit.ambience() adds the right ones per set) ----
    motes: o => emit({ ...o, loop: 1, wrap: 16, count: 160 * o.k, life: [6, 9], pos: () => [rr(-8, 8), rr(.3, 4.5), rr(-8, 8)], vel: () => [rr(.05, .2), rr(-.03, .06), rr(-.05, .05)],
      wobble: .35, size: [.025, .045], c0: o.color || '#fff6dc', alpha: .55, add: 1, flicker: 1, tex: 'glow', fadeIn: .3 }),            // dust / pollen in the light
    leaves: o => emit({ ...o, loop: 1, wrap: 24, count: 70 * o.k, life: [5, 7], pos: () => [rr(-12, 12), rr(4, 8), rr(-12, 12)], vel: () => [rr(.4, 1), -1.1, rr(-.2, .2)],
      wobble: .7, size: [.09, .13], colors: o.colors || ['#5f8f3a', '#9bb04a', '#d1a23a', '#c4652d'], square: 1, spin: 4, fadeIn: .1 }),
    fireflies: o => emit({ ...o, loop: 1, wrap: 20, count: 70 * o.k, life: [3, 5], pos: () => [rr(-10, 10), rr(.3, 2.6), rr(-10, 10)], vel: () => [rr(-.1, .1), rr(-.05, .1), rr(-.1, .1)],
      wobble: .6, size: [.06, .1], c0: '#f6ff9a', c1: '#b8ff5a', add: 1, flicker: 1, tex: 'glow', glow: 1, fadeIn: .4 }),
    wisps: o => emit({ ...o, loop: 1, wrap: 30, count: 26 * o.k, life: [4, 6], pos: () => [rr(-15, 15), rr(.05, .4), rr(-15, 15)], vel: () => [rr(1.2, 2.4), rr(0, .1), rr(-.3, .3)],
      wobble: .2, size: [1.2, 2], grow: 1.2, c0: o.color || '#d9b88f', c1: o.color || '#e6cfae', alpha: .13, tex: 'puff', spin: .3, lit: 1, fadeIn: .3 }),   // ground dust / blowing snow
    // lightning: deterministic midpoint-displacement bolt, bright core + wide glow drawn separately, 3 re-strikes; from → to (default: sky above `at` → `at`)
    lightning: o => { const to = new THREE.Vector3(...(o.to || o.at || [0, 0, 0])), from = new THREE.Vector3(...(o.from || [to.x + rr(-2, 2), to.y + 14, to.z + rr(-2, 2)]));
      const strikes = o.strikes ?? 3, gap = o.gap ?? .11, col = o.color || '#cfe4ff';
      light({ t: o.t, dur: strikes * gap + .25, at: [to.x, to.y + 1.5, to.z], color: col, intensity: 12 * o.s, flicker: 1 });
      for (let k = 0; k < strikes; k++) { const t = o.t + k * gap, pts = bolt(from, to, 6, (o.jag ?? 1) * from.distanceTo(to) / 14, o.branches ?? 2);
        const list = []; pts.forEach(([a, b]) => { const m = Math.max(2, Math.ceil(a.distanceTo(b) / .03)); for (let j = 0; j < m; j++) list.push(a.clone().lerp(b, j / m).sub(from)); });
        let i = 0, n = list.length; const at = from.toArray(), life = [gap * .8, gap * .8];
        emit({ ...o, t, at, burst: 1, count: n, life, pos: () => list[i++ % n].toArray(), size: [.13 * o.s, .17 * o.s], c0: '#ffffff', c1: col, alpha: .9, add: 1, tex: 'glow', glow: 1, fadeIn: .01 });   // core
        i = 0; emit({ ...o, t, at, burst: 1, count: n, life, pos: () => list[i++ % n].toArray(), size: [.6 * o.s, .8 * o.s], c0: col, alpha: .04, add: 1, tex: 'glow', fadeIn: .01 });   // glow
        const g = new THREE.BufferGeometry().setFromPoints(pts.flat()), ln = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#ffffff', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
        ln.visible = false; ln.frustumCulled = false; ln.renderOrder = 3; world.add(noCast(ln)); ln.layers.enable(GLOW_LAYER); bolts.push({ obj: ln, t, dur: gap * .75 }); }   // crisp 1-px core: the bolt reads as a line, not a smear
      if (o.ground !== false) { VFX.sparks({ ...o, t: o.t, at: to.toArray(), s: o.s * .7, k: o.k * .6 }); VFX.smoke({ ...o, t: o.t + .1, at: to.toArray(), dur: .6, s: o.s * .8 });
        if (to.y < 2.2) scar({ t: o.t, at: [to.x, 0, to.z], size: .7 * o.s, glow: col }); }
      impact({ t: o.t, at: to.toArray(), power: 1.1 * o.s, fx: false, cue: false, flashWide: true, flashColor: col, color: col, beat: o.beat, frame: o.frame ?? 'auto' });   // the director decides its flash / stop
      return true; },
    sparkle: o => emit({ ...o, count: 40 * o.dur * o.k, life: [.35, .6], pos: () => S3(dirSphere(-1), rr(.2, .7) * o.s), vel: () => [0, .3, 0],
      size: [.12, .2], grow: -.8, c0: '#ffffff', c1: '#ffe27a', add: 1, flicker: 1, tex: 'glow' })
  };
  function vfx(name, o = {}) {
    o = Object.assign({ t: 0, dur: 1, scale: 1 }, o); o.s = o.scale; o.k = o.amount ?? 1;
    if (!VFX[name]) throw new Error('unknown vfx ' + name + ' — use ' + Object.keys(VFX).join(', '));
    vfxCues.push({ t: o.t, type: 'vfx', name, dur: o.dur });
    return VFX[name](o);
  }
  // cartoon marks above a character + floating text pops (sprites; Kanit for Thai)
  function spriteTex(draw, w = 256, h = 128) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
  const MARKS = {
    '!': g => { g.font = '900 110px "Kanit", sans-serif'; g.textAlign = 'center'; g.lineWidth = 14; g.strokeStyle = '#1a1a1a'; g.strokeText('!', 128, 110); g.fillStyle = '#ff3b30'; g.fillText('!', 128, 110); },
    '?': g => { g.font = '900 110px "Kanit", sans-serif'; g.textAlign = 'center'; g.lineWidth = 14; g.strokeStyle = '#1a1a1a'; g.strokeText('?', 128, 110); g.fillStyle = '#3ec1ff'; g.fillText('?', 128, 110); },
    anger: g => { g.lineCap = 'round';                                     // classic "vein" mark: four arcs bowing towards the centre
      [[1, 1], [-1, 1], [1, -1], [-1, -1]].forEach(([sx, sy]) => { const cx = 128 + sx * 46, cy = 64 + sy * 46, a0 = Math.atan2(-sy, -sx);
        [['#1a1a1a', 20], ['#e0242b', 11]].forEach(([col, w]) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.arc(cx, cy, 30, a0 - .55, a0 + .55); g.stroke(); }); }); },
    sweat: g => { g.fillStyle = '#7fc8ff'; g.strokeStyle = '#1a1a1a'; g.lineWidth = 6; g.beginPath(); g.moveTo(128, 14); g.quadraticCurveTo(170, 80, 128, 112); g.quadraticCurveTo(86, 80, 128, 14); g.fill(); g.stroke(); },
    heart: g => { g.fillStyle = '#ff4d6d'; g.beginPath(); g.moveTo(128, 110); g.bezierCurveTo(40, 60, 90, 0, 128, 40); g.bezierCurveTo(166, 0, 216, 60, 128, 110); g.fill(); },
    star: g => { g.fillStyle = '#ffd23f'; g.strokeStyle = '#1a1a1a'; g.lineWidth = 5; g.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 22 : 52, a = -Math.PI / 2 + i * Math.PI / 5; g.lineTo(128 + Math.cos(a) * r, 64 + Math.sin(a) * r); } g.closePath(); g.fill(); g.stroke(); }
  };
  const markTex = {};
  function addSprite(tex, o, kind) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false })); sp.renderOrder = 3; sp.visible = false; world.add(noCast(sp));
    const it = { sprite: sp, t: o.t || 0, dur: o.dur || 1.2, follow: o.follow, at: o.at, size: o.size || .6, kind, aspect: tex.image.width / tex.image.height, spin: o.spin || 0 };
    vfxItems.push(it); return it;
  }
  function mark(kind, o = {}) {
    if (kind === 'dizzy') { for (let i = 0; i < 3; i++) addSprite(markTex.star || (markTex.star = spriteTex(MARKS.star)), { ...o, size: .32 }, 'orbit' + i); vfxCues.push({ t: o.t || 0, type: 'vfx', name: 'dizzy', dur: o.dur || 1.2 }); return; }
    vfxCues.push({ t: o.t || 0, type: 'vfx', name: 'mark', dur: o.dur || 1.2 });
    return addSprite(markTex[kind] || (markTex[kind] = spriteTex(MARKS[kind])), { size: kind === 'sweat' ? .32 : .5, ...o }, kind === 'sweat' ? 'sweat' : 'mark');
  }
  function textPop(text, o = {}) {
    const tex = spriteTex((g, w, h) => { g.font = `900 ${o.px || 96}px "Kanit", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
      g.lineWidth = 22; g.strokeStyle = o.stroke || '#1a1a1a'; g.strokeText(text, w / 2, h / 2 + 6); g.fillStyle = o.color || '#ffd23f'; g.fillText(text, w / 2, h / 2 + 6); }, 512, 192);
    vfxCues.push({ t: o.t || 0, type: 'vfx', name: 'textpop', dur: o.dur || 1.2 });
    return addSprite(tex, { size: 1.4, ...o }, 'text');
  }
  function shockwave(o = {}) {
    const ring = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ map: ringTex(), color: o.color || '#fff4d6', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI / 2; ring.position.set(o.at[0], .06, o.at[2]); ring.visible = false; ring.renderOrder = 2; world.add(noCast(ring));
    shocks.push({ t: o.t || 0, dur: o.dur || .55, at: new THREE.Vector3(...o.at), size: o.size || 1, power: o.power ?? 1, ring });
  }
  function chunks(o = {}) {
    const sd = seed; seed = 7000 + debris.length; const base = new THREE.Color(o.color || '#6b5e52'), n = Math.round(22 * (o.amount || 1));
    const ms = [mat(base), mat(base.clone().multiplyScalar(.62)), mat(base.clone().lerp(new THREE.Color('#d8cbb8'), .35))];
    for (let i = 0; i < n; i++) { const small = i % 3 === 2, r = (small ? rr(.025, .05) : rr(.05, .14)) * (o.size || 1);
      const b = new THREE.Mesh(i % 2 ? new THREE.BoxGeometry(r * 2, r * 1.4, r * 1.8) : new THREE.TetrahedronGeometry(r * 1.3), ms[i % 3]); b.visible = false; world.add(b);
      const d = dirSphere(.25), sp = rr(3, 8) * (o.power || 1);
      debris.push({ m: b, t: o.t || 0, life: o.life || 4, r: r * .7, p: [o.at[0], Math.max(o.at[1], r), o.at[2]], v: [d[0] * sp, d[1] * sp * 1.1, d[2] * sp], spin: rr(6, 16) }); }
    seed = sd;
  }
  // canvas sprites for hits: a spiky anime hit-spark, a soft shock ring, a crack + scorch scar (seeded, made once)
  const fxTex = {};
  function canvasTex(key, n, draw, o = {}) {
    if (fxTex[key]) return fxTex[key];
    const sd = seed; seed = 4242 + key.length * 31; const c = document.createElement('canvas'); c.width = c.height = n; draw(c.getContext('2d'), n); seed = sd;
    const t = new THREE.CanvasTexture(c); t.colorSpace = o.srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
    if (o.crisp) { t.userData.crisp = true; }
    return (fxTex[key] = t);
  }
  const burstTex = () => canvasTex('burst', 256, (g, n) => { const C = n / 2;   // 12–16 sharp spikes of mixed length around a hot core
    const k = 14, pts = []; for (let i = 0; i < k * 2; i++) { const a = i / (k * 2) * Math.PI * 2 + rr(-.08, .08), r = i % 2 ? rr(.12, .2) : (i % 4 ? rr(.55, .8) : rr(.85, 1)); pts.push([C + Math.cos(a) * r * C, C + Math.sin(a) * r * C]); }
    const gr = g.createRadialGradient(C, C, 0, C, C, C); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.35, 'rgba(255,255,255,.95)'); gr.addColorStop(1, 'rgba(255,255,255,.25)');
    g.fillStyle = gr; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill();
    const core = g.createRadialGradient(C, C, 0, C, C, C * .3); core.addColorStop(0, 'rgba(255,255,255,1)'); core.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = core; g.fillRect(0, 0, n, n); }, { srgb: true });
  const ringTex = () => canvasTex('ring', 128, (g, n) => { const C = n / 2, img = g.createImageData(n, n);   // hot thin outer edge, soft trailing inside
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const r = Math.hypot(x + .5 - C, y + .5 - C) / C;
      const a = r > 1 ? 0 : r > .92 ? (1 - r) / .08 : Math.max(0, (r - .45) / .47) ** 2.2 * .85 + (r > .86 ? (r - .86) / .06 * .15 : 0);
      const i = (y * n + x) * 4; img.data[i] = img.data[i + 1] = img.data[i + 2] = 255; img.data[i + 3] = Math.round(Math.min(1, a) * 255); }
    g.putImageData(img, 0, 0); });
  const scarTex = () => canvasTex('scar', 256, (g, n) => { const C = n / 2;   // scorched blotch + cracks running out of it (alpha < .5 = ground shows through)
    for (let i = 0; i < 40; i++) { const a = rr(0, 6.283), r = rr(0, .3) * C, s = rr(.08, .2) * C; g.fillStyle = `rgba(0,0,0,${rr(.55, .9).toFixed(2)})`;
      g.beginPath(); g.arc(C + Math.cos(a) * r, C + Math.sin(a) * r, s, 0, 6.283); g.fill(); }
    g.strokeStyle = '#000'; g.lineCap = 'round';
    const crack = (x, y, a, len, w, depth) => { let px = x, py = y; g.lineWidth = w; g.beginPath(); g.moveTo(px, py);
      for (let s = 0; s < 6; s++) { a += rr(-.45, .45); px += Math.cos(a) * len / 6; py += Math.sin(a) * len / 6; g.lineTo(px, py);
        if (depth && rnd() < .3) { g.stroke(); crack(px, py, a + rr(-1, 1), len * .45, w * .6, depth - 1); g.lineWidth = w; g.beginPath(); g.moveTo(px, py); } w *= .86; g.lineWidth = w; }
      g.stroke(); };
    for (let i = 0; i < 9; i++) crack(C, C, i / 9 * 6.283 + rr(-.2, .2), rr(.45, .9) * C, rr(3, 6), 2); }, { crisp: true });
  // hit spark: a spiky star that pops on the contact frame and is gone in ~5 frames; the one shape the eye locks on to
  function burst(o = {}) {
    [[o.color || '#ffe7b0', 1], ['#ffffff', .55]].forEach(([col, k], j) => {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: burstTex(), color: new THREE.Color(col), transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending }));
      sp.renderOrder = 4; sp.visible = false; sp.layers.enable(GLOW_LAYER); world.add(noCast(sp)); sp.layers.enable(GLOW_LAYER);
      vfxItems.push({ sprite: sp, t: o.t || 0, dur: o.dur || .17, at: o.at, size: (o.size || 1) * k, kind: 'burst', aspect: 1, spin: rr(0, 6.283) + j * .4 }); });
  }
  // ground scar: cracks + scorch that stay after a hit (glow hot for a moment); kit.scar({ t, at, size, color, glow, life })
  const scars = [];
  function scar(o = {}) {
    const at = o.at || [0, 0, 0], k = o.size || 1, y = .016 + (scars.length % 8) * .0015, spin = rr(0, 6.283);
    const d = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat(o.color || '#2b2723', scarTex())); d.rotation.set(-Math.PI / 2, 0, spin); d.position.set(at[0], y, at[2]); d.scale.setScalar(k);
    const hot = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ map: scarTex(), color: new THREE.Color(o.glow || '#ff8a3a'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    hot.rotation.copy(d.rotation); hot.position.set(at[0], y + .002, at[2]); hot.scale.setScalar(k); hot.layers.enable(GLOW_LAYER);
    [d, hot].forEach(m => { m.visible = false; m.renderOrder = 1; world.add(noCast(m)); });
    scars.push({ t: o.t || 0, life: o.life ?? 1e9, d, hot }); return d;
  }
  // ---------------- impact director ----------------
  // Every hit (kit.impact, the hit of kit.spell, a lightning strike, kit.impactOn landings) registers here. Before the first frame the kit
  // looks at all of them together and decides, per hit, how hard the screen reacts:
  //   'frame'  — the clip's biggest moments: 4–5 frame hit-stop, 2-frame anime impact frame aimed at the hit, centred flash, big shake
  //   'heavy'  — power ≥ 1: 2–4 frame hit-stop, centred flash, punch zoom, shake, colour split
  //   'light'  — power < 1: one-frame stop, small shake, no flash
  // Impact frames are rationed (about one per 8 s of clip, ≥ 2 s apart, top score = power × beat weight), flashes are kept ≥ .34 s apart
  // (≤ 3 per second), hit-stops never overlap, and an impact frame is skipped on any frame where the hit is off screen.
  // Per hit: frame: 'auto' (default) | true (always) | false (never), beat: 'minor' | 'hit' | 'climax', frameStyle: 'ink' | 'invert' | 'tint'.
  const hits = [], BEAT = { minor: .5, hit: 1, climax: 2.5 }; let hitsDirty = false;
  // kit.impact({ t, at, power: .5 small · 1 hit · 1.5 crash · 2+ blast, color, beat, frame, debris, scar, flash }) — the full "juice" stack in one call
  function impact(o = {}) {
    const P = o.power ?? 1, at = o.at || [0, 1, 0], ground = [at[0], 0, at[2]], t = o.t || 0;
    if (o.fx !== false) {
      light({ t, dur: .35 + .25 * P, at, color: o.color || '#ffb060', intensity: 8 * P });
      burst({ t, at, size: .8 + .55 * P, color: o.sparkColor || o.color });
      shockwave({ t, at: ground, size: .7 + .6 * P, power: P, color: o.ringColor });
      VFX.sparks({ t, at, s: .8 + .5 * P, k: .7 + .5 * P, color: o.sparkColor || o.color });
      VFX.dust({ t: t + .02, at: ground, s: 1 + .8 * P, k: .8 + .6 * P, color: o.dustColor });
      if (o.debris !== false) chunks({ t, at, power: .7 + .4 * P, amount: .6 + .6 * P, color: o.debrisColor });
      if (o.scar ?? (P >= .9 && at[1] < 2.2)) scar({ t, at: ground, size: .45 + .45 * P, glow: o.color });
      if (P >= 1.5) VFX.explosion({ t, at, s: P * .7, k: 1, dur: 1 });
    }
    const cue = { t, type: 'vfx', name: P >= 1.5 ? 'explosion' : 'impact', dur: .6, power: +P.toFixed(2) };
    if (o.cue !== false) vfxCues.push(cue);
    const h = { t, at: at.slice(), P, beat: o.beat || 'hit', frame: o.frame ?? 'auto', flash: o.flash !== false, flashColor: o.flashColor || '#fff6e0',
      style: o.frameStyle || (o.color ? 'tint' : 'ink'), tint: o.color || '#ffffff', wide: !!o.flashWide, cue, tier: null, why: '' };
    hits.push(h); hitsDirty = true; return h;
  }
  function planImpacts() {
    hitsDirty = false;
    for (let i = screenFx.length - 1; i >= 0; i--) if (screenFx[i].auto) screenFx.splice(i, 1);
    const list = hits.slice().sort((a, b) => a.t - b.t); if (!list.length) return [];
    const end = Math.max(state.duration || 0, list[list.length - 1].t + 1), forced = list.filter(h => h.frame === true);
    let budget = Math.max(1, Math.round(end / 8)) - forced.length;
    list.forEach(h => { h.score = h.P * (BEAT[h.beat] ?? 1); h.tier = h.P >= 1 || h.beat === 'climax' ? 'heavy' : 'light';
      h.why = h.tier === 'heavy' ? (h.P >= 1 ? 'power ≥ 1' : 'climax beat') : 'power < 1'; });
    forced.forEach(h => { h.tier = 'frame'; h.why = 'frame: true'; });
    list.filter(h => h.frame === 'auto' && h.score >= 1).sort((a, b) => b.score - a.score || a.t - b.t).forEach(h => {
      if (budget <= 0) { if (h.tier === 'heavy') h.why += ', impact frame budget used'; return; }
      const near = list.find(x => x.tier === 'frame' && Math.abs(x.t - h.t) < 2);
      if (near) { h.why += `, ${Math.abs(near.t - h.t).toFixed(2)} s from the impact frame at ${near.t.toFixed(2)} s`; return; }
      h.tier = 'frame'; h.why = 'top score ' + h.score.toFixed(2); budget--; });
    let lastFlash = -9, stopEnd = -9;
    const F = (type, o) => screenFx.push(Object.assign({ type, auto: true, amount: 1, color: '#ffffff' }, o));
    list.forEach(h => { const { t, P, at } = h, big = h.tier === 'frame', heavy = h.tier !== 'light';
      let stop = big ? .13 + .03 * P : heavy ? .06 + .04 * P : .034;
      if (t < stopEnd) stop = Math.max(0, stop - (stopEnd - t) * 2); if (stop > 0) { F('hitstop', { t, dur: stop }); stopEnd = t + stop; }
      if (big) F('impactframe', { t, dur: .067, at, style: h.style, tint: h.tint });
      h.flashed = heavy && h.flash && t - lastFlash >= .34;
      if (h.flashed) { F('flash', { t, dur: (big ? .16 : .1) + .06 * P, amount: Math.min(.8, (big ? .45 : .28) + .18 * P), color: h.flashColor, at: h.wide ? null : at }); lastFlash = t; }
      else if (heavy && h.flash) h.why += ', flash dropped (< .34 s after the last)';
      F('punch', { t, dur: .3 + .15 * P, amount: (big ? .8 : heavy ? .5 : .25) + .35 * P });
      F('shake', { t, dur: (heavy ? .4 : .25) + .25 * P, amount: (big ? 1.1 : heavy ? .8 : .45) + .55 * P });
      if (heavy) F('chroma', { t, dur: big ? .35 : .25, amount: (big ? 1.2 : .7) * P });
      h.cue.tier = h.tier;
      if (big && !h.pre) {   // a beat of suction into the hit point just before contact (lines converge, sound swells)
        let d0; h.pre = emit({ t: t - .16, at, burst: 1, count: 46, life: [.16, .16], pos: () => (d0 = S3(dirSphere(-1), rr(1.4, 2.4))), vel: () => S3(d0, -5.2), drag: 0,
          line: 1, streak: .5, c0: '#ffffff', c1: h.tint, add: 1, seed: 9 });
        h.preCue = { t: t - .4, type: 'vfx', name: 'prehit', dur: .4 }; vfxCues.push(h.preCue); }
      if (!big && h.pre) { h.pre.obj.removeFromParent(); vfxItems.splice(vfxItems.indexOf(h.pre), 1); vfxCues.splice(vfxCues.indexOf(h.preCue), 1); h.pre = h.preCue = null; } });
    return list;
  }
  // the plan as data: [{ t, power, tier, beat, why }] (check.py prints it as `impact:` lines; use it to see why a hit did or didn't get an impact frame)
  function impactPlan() { if (hitsDirty) planImpacts(); return hits.slice().sort((a, b) => a.t - b.t).map(h => ({ t: +h.t.toFixed(3), power: h.P, tier: h.tier, beat: h.beat, why: h.why })); }
  // hits that land in the first frames after a cut are hard to read: the eye is still finding the new shot
  function lintImpacts(shots) {
    const out = [], cuts = (shots || []).slice(1).map(S => S.t[0]);
    hits.forEach(h => { const c = cuts.find(c => h.t - c > 0 && h.t - c < .1);
      if (c != null) out.push(`impact at ${h.t.toFixed(2)} s lands ${(h.t - c).toFixed(2)} s after the cut at ${c.toFixed(2)} s: move the cut ≥ .15 s earlier, or cut exactly on the hit`); });
    return out;
  }
  // kit.impactOn(track, { power, minSpeed, at, ...impact options }) — the kit finds the contact frames itself: every landing of a kit.keys track
  // (arc / fall keys) becomes an impact on the exact frame it touches down, its power from the landing speed and the track's mass.
  function impactOn(track, o = {}) {
    return track.contacts().filter(c => c.speed >= (o.minSpeed ?? 2)).map(c => impact(Object.assign({ debris: (track.mass || 1) >= 1.6, scar: (track.mass || 1) >= 1.6 }, o,
      { t: c.t, at: o.at || [c.pos[0], Math.max(.05, c.pos[1]), c.pos[2]], power: o.power ?? Math.min(o.maxPower ?? 1.4, Math.max(.4, c.speed / 6 * Math.sqrt(track.mass || 1))) })));   // a landing is a thud, not a blast: capped below the explosion (1.5) unless maxPower says otherwise
  }
  // screen effects: kit.screen('flash'|'punch'|'chroma'|'speed'|'shake', { t, dur, amount, color })
  // jagged line from a to b (midpoint displacement), with a few forked branches → array of [start, end] segments
  function bolt(a, b, depth, jag, branches) {
    let pts = [a.clone(), b.clone()], amp = jag; const segs = [];
    for (let d = 0; d < depth; d++) { const nx = [];
      for (let i = 0; i < pts.length - 1; i++) { const m = pts[i].clone().lerp(pts[i + 1], .5);
        m.x += rr(-amp, amp); m.y += rr(-amp, amp) * .4; m.z += rr(-amp, amp); nx.push(pts[i], m); }
      nx.push(pts[pts.length - 1]); pts = nx; amp *= .55; }
    for (let i = 0; i < pts.length - 1; i++) segs.push([pts[i], pts[i + 1]]);
    for (let k = 0; k < branches; k++) { const s0 = pts[Math.floor(rr(.2, .7) * pts.length)], dir = b.clone().sub(a).multiplyScalar(rr(.15, .3));
      const e = s0.clone().add(dir).add(new THREE.Vector3(rr(-1, 1), 0, rr(-1, 1)).multiplyScalar(dir.length() * .6));
      bolt(s0, e, depth - 2, jag * .5, 0).forEach(sg => segs.push(sg)); }
    return segs;
  }
  // kit.spell({ t, from, to, color, power, charge, travel }) — one lifecycle: charge (gathering sparkles + growing orb + light)
  //   → release (orb flies with a glowing trail) → impact (kit.impact at `to`) → dissipate (sparkle + smoke). Returns { release, hit } times.
  function spell(o = {}) {
    const t = o.t || 0, P = o.power ?? 1, col = o.color || '#7fd4ff', ch = o.charge ?? .8, tr = o.travel ?? .45;
    const A = new THREE.Vector3(...(o.from || [0, 1.4, 0])), B = new THREE.Vector3(...(o.to || [0, 1, 5])), rel = t + ch, hit = rel + tr, arc = o.arc ?? .35 * A.distanceTo(B) / 6;
    // flight path with weight: a small pull-back (anticipation), then accelerating flight on a shallow arc
    const path = (time, out = new THREE.Vector3()) => {
      if (time < rel) return out.copy(A);
      const k = Math.min(1, (time - rel) / tr), e = k < .12 ? -.04 * Math.sin(k / .12 * Math.PI) : ((k - .12) / .88) ** 1.6;
      return out.copy(A).lerp(B, e).add(new THREE.Vector3(0, 4 * e * (1 - e) * arc, 0)); };
    orb({ t, t1: hit, path, grow: [t, rel], size: .32 * P, color: col });
    light({ t, dur: ch + tr, path, color: col, intensity: 5 * P, flicker: 1 });                         // the orb lights the set as it flies
    let d0; emit({ t, at: A.toArray(), dur: ch, count: 70 * P, life: [.35, .5], pos: () => (d0 = S3(dirSphere(-1), rr(.7, 1.2))), vel: () => S3(d0, -2.3), grow: -.5,   // charge: points pulled in
      size: [.08, .13], c0: '#ffffff', c1: col, add: 1, flicker: 1, tex: 'glow' });
    VFX.dust({ t: t + ch * .5, at: [A.x, 0, A.z], s: .6 * P, k: .6 });                                // the charge pushes the ground
    const n = Math.round(90 * P), seg = i => path(rel + (i / n) * tr).sub(A).toArray(); let i = 0, i2 = 0, i3 = 0;
    emit({ t: rel, at: A.toArray(), dur: tr, count: n, life: [.18, .3], pos: () => seg(i++), vel: () => S3(dirSphere(-1), .25), grow: -.8,   // hot trail
      size: [.3 * P, .4 * P], c0: '#ffffff', c1: col, c2: col, alpha: .8, add: 1, tex: 'glow' });
    emit({ t: rel, at: A.toArray(), dur: tr, count: n * .5, life: [.5, .9], pos: () => seg(i2 += 2), vel: () => S3(dirSphere(-1), .35), grow: 2.2, drag: 1,  // smoky wake
      size: [.2 * P, .3 * P], c0: '#d8dde4', c1: '#9aa3ad', alpha: .22, tex: 'puff', spin: 1, lit: 1 });
    emit({ t: rel, at: A.toArray(), dur: tr, count: n * .6, life: [.4, .8], pos: () => seg(Math.round(i3++ / .6)), vel: () => S3(dirSphere(-.4), rr(1, 2.5)), grav: -9.8, drag: .6,   // sparks shed, falling
      line: 1, streak: .08, c0: '#ffffff', c1: col, add: 1, flicker: 1 });
    screen('speed', { t: rel, dur: tr + .1, amount: .5 }); vfxCues.push({ t, type: 'vfx', name: 'charge', dur: ch }, { t: rel, type: 'vfx', name: 'release', dur: tr });
    impact({ t: hit, at: B.toArray(), power: P * 1.25, color: col, flashColor: o.flashColor || '#ffffff', debris: o.debris, beat: o.beat, frame: o.frame ?? 'auto' });
    VFX.sparkle({ t: hit + .1, at: B.toArray(), dur: .6, s: P, k: 1 }); VFX.smoke({ t: hit + .15, at: [B.x, 0, B.z], dur: .8, s: P, k: 1 });
    return { release: rel, hit };
  }
  // energy orb with volume: hot white core, noisy fresnel shell, two spinning rings; follows path(time), grows while charging,
  // stretches along its speed (squash & stretch), all in the glow layer. kit.orb({ t, t1, path(time, out) | at, size, color, grow:[t0,t1] })
  const orbs = [], ORB_VS = `uniform float uTime, uNoise; varying vec3 vN, vV; float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 45.164)))*43758.5453); }
    void main(){ vec3 p = position; float n = sin(p.x*7. + uTime*9.)*sin(p.y*6. - uTime*7.)*sin(p.z*8. + uTime*11.); p *= 1. + n*uNoise;
      vec4 mv = modelViewMatrix*vec4(p, 1.); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    ORB_FS = `uniform vec3 uColor; uniform float uCore, uAlpha; varying vec3 vN, vV;
    void main(){ float f = 1. - abs(dot(normalize(vN), normalize(vV)));
      vec3 c = uCore > .5 ? mix(vec3(1.), uColor, smoothstep(.3, .9, f)) * 1.6 : uColor * pow(f, 1.6) * 2.2;
      gl_FragColor = vec4(c, uCore > .5 ? 1. : uAlpha * pow(f, 1.2)); }`;
  function orbMat(col, core, noise, alpha = 1) { return new THREE.ShaderMaterial({ vertexShader: ORB_VS, fragmentShader: ORB_FS, transparent: !core, depthWrite: !!core,
    blending: core ? THREE.NormalBlending : THREE.AdditiveBlending, uniforms: { uTime: vfxTime, uNoise: { value: noise }, uColor: { value: new THREE.Color(col) }, uCore: { value: core ? 1 : 0 }, uAlpha: { value: alpha } } }); }
  function orb(o = {}) {
    const g = new THREE.Group(), col = o.color || '#7fd4ff', add = m => { noCast(m); m.layers.enable(GLOW_LAYER); g.add(m); return m; };
    add(new THREE.Mesh(new THREE.IcosahedronGeometry(.42, 3), orbMat(col, true, .04)));                 // core
    add(new THREE.Mesh(new THREE.IcosahedronGeometry(.75, 3), orbMat(col, false, .12, .9)));            // crackling shell
    add(new THREE.Mesh(new THREE.IcosahedronGeometry(1.15, 2), orbMat(col, false, .2, .35)));           // outer haze
    const rings = [0, 1].map(k => { const r = add(new THREE.Mesh(new THREE.TorusGeometry(.9 + k * .18, .035, 6, 40), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: .8, blending: THREE.AdditiveBlending, depthWrite: false })));
      r.rotation.set(k ? 1.1 : -.5, k ? .4 : 1.2, 0); return r; });
    g.visible = false; g.frustumCulled = false; world.add(noCast(g)); g.renderOrder = 3;
    const it = { g, rings, t: o.t || 0, t1: o.t1 ?? (o.t || 0) + 1, size: o.size || .3, grow: o.grow, path: o.path || ((tm, out = new THREE.Vector3()) => out.set(...(o.at || [0, 1, 0]))), prev: new THREE.Vector3() };
    orbs.push(it); return it;
  }
  const _op = new THREE.Vector3(), _ov = new THREE.Vector3();
  function updateOrbs(time) {
    orbs.forEach(O => { const on = time >= O.t && time < O.t1; O.g.visible = on; if (!on) return;
      O.path(time, _op); O.path(time - 1 / 60, _ov); const sp = _op.distanceTo(_ov) * 60;               // speed (units/s)
      const gk = O.grow ? Math.min(1, Math.max(0, (time - O.grow[0]) / (O.grow[1] - O.grow[0]))) : 1;
      const pulse = 1 + .08 * Math.sin(time * 31) * Math.sin(time * 17), sz = O.size * (.15 + .85 * (1 - (1 - gk) ** 3)) * pulse;
      O.g.position.copy(_op);
      if (sp > .5) O.g.lookAt(_op.clone().sub(_ov).add(_op));                                       // +z along travel → stretch axis
      const st = Math.min(.9, sp * .035); O.g.scale.set(sz * (1 - st * .35), sz * (1 - st * .35), sz * (1 + st));
      O.rings.forEach((r, k) => { r.rotation.z = time * (k ? -14 : 11) * (1 + gk); r.material.opacity = .8 * Math.min(1, gk * 2); }); });
  }
  function screen(type, o = {}) { screenFx.push({ type, t: o.t || 0, dur: o.dur || (type === 'speed' ? 1 : .35), amount: o.amount ?? 1, color: o.color || '#ffffff' });
    vfxCues.push({ t: o.t || 0, type: 'vfx', name: type, dur: o.dur || .35 }); }
  const _hp = new THREE.Vector3();
  function headTop(r, out) { r.headPivot.getWorldPosition(out); out.y += (r.opts.height || 2.5) * r.opts.scale * .2; return out; }
  const lights = [], shocks = [], debris = [], bolts = [];
  // hit-stop: during a stop the action freezes (camera shake keeps going), then resumes
  function warp(T) { if (hitsDirty) planImpacts(); let w = T; screenFx.forEach(f => { if (f.type === 'hitstop' && T >= f.t && T < f.t + f.dur) w = Math.min(w, f.t); }); return w; }
  function light(o = {}) { lights.push({ t: o.t || 0, dur: o.dur || .4, at: new THREE.Vector3(...(o.at || [0, 1, 0])), color: new THREE.Color(o.color || '#ffb060'),
    i: o.intensity ?? 6, flicker: !!o.flicker, follow: o.follow, path: o.path }); }
  function updateVfx(time, realT = time) {
    if (hitsDirty) planImpacts();
    vfxTime.value = time; updateOrbs(time);
    bolts.forEach(B => { const k = (time - B.t) / B.dur; B.obj.visible = k >= 0 && k < 1; if (B.obj.visible) B.obj.material.opacity = 1 - k * k; });
    scars.forEach(S => { const a = time - S.t, on = a >= 0 && a < S.life; S.d.visible = on; const h = on ? Math.max(0, 1 - a / 1.4) : 0;
      S.hot.visible = h > 0; S.hot.material.opacity = h * h * .9; });
    // strongest active VFX light wins
    let best = 0; lights.forEach(L => { const k = (time - L.t) / L.dur; if (k < 0 || k > 1) return;
      let I = L.i * (L.flicker ? (.75 + .25 * Math.sin(time * 37 + L.t) * Math.sin(time * 23)) * Math.min(1, k * 8) * (1 - Math.max(0, k - .85) / .15) : (1 - k) ** 2);
      if (I > best) { best = I; if (L.path) L.path(time, U.uPLPos.value); else U.uPLPos.value.copy(L.follow ? headTop(L.follow, _hp) : L.at); U.uPLColor.value.copy(L.color); } });
    U.uPLI.value = best;
    // shockwave ring on screen
    const su = post.material.uniforms.uShock.value; su.set(0, 0, 0, 0);
    shocks.forEach(S => { const k = (time - S.t) / S.dur; if (k < 0 || k > 1) return; const v = S.at.clone().project(camera); if (v.z > 1) return;
      su.set(v.x * .5 + .5, v.y * .5 + .5, (1 - (1 - k) ** 3) * .55 * S.size, (1 - k) * S.power);
      S.ring.visible = true; const r = (1 - (1 - k) ** 3) * 4 * S.size; S.ring.scale.set(r, r, 1); S.ring.material.opacity = (1 - k) * .8; });
    shocks.forEach(S => { const k = (time - S.t) / S.dur; if (k < 0 || k > 1) S.ring.visible = false; });
    // debris chunks: ballistic with ground bounces, spin, settle
    debris.forEach(D => { const t = time - D.t; D.m.visible = t >= 0 && t < D.life; if (!D.m.visible) return;
      let x = D.p[0], y = D.p[1], z = D.p[2], vx = D.v[0], vy = D.v[1], vz = D.v[2], tt = t, bounce = 0;
      while (tt > 0 && bounce < 4) { const tHit = (vy + Math.sqrt(vy * vy + 2 * 9.8 * Math.max(0, y - D.r))) / 9.8;
        if (tt < tHit) { x += vx * tt; z += vz * tt; y += vy * tt - 4.9 * tt * tt; tt = 0; break; }
        x += vx * tHit; z += vz * tHit; y = D.r; vy = -(vy - 9.8 * tHit) * .35; vx *= .5; vz *= .5; tt -= tHit; bounce++; }
      if (tt > 0) y = D.r;
      D.m.position.set(x, y, z); const spin = Math.min(t, 1.2) * D.spin; D.m.rotation.set(spin, spin * .7, spin * .4); });

    vfxItems.forEach(it => {
      if (it.obj) { if (it.follow) { const r = it.follow; if (r.headPivot) { headTop(r, _hp); _hp.y -= (r.opts.height || 2.5) * .1; } else r.getWorldPosition(_hp);
          if (it.side) { const yaw = Math.atan2(camera.position.x - _hp.x, camera.position.z - _hp.z); _hp.x += Math.cos(yaw) * it.side * .16; _hp.z -= Math.sin(yaw) * it.side * .16; }
          it.m.uniforms.uOrigin.value.copy(_hp); } return; }
      const k = ((it.kind === 'burst' ? realT : time) - it.t) / it.dur, sp = it.sprite; sp.visible = k >= 0 && k <= 1; if (!sp.visible) return;
      if (it.kind === 'burst') { const p = it.at; sp.position.set(p[0], p[1], p[2]); const sc = it.size * (k < .25 ? .55 + k / .25 * .75 : 1.3 - (k - .25) * .5);
        sp.scale.set(sc, sc, 1); sp.material.rotation = it.spin + k * .3; sp.material.opacity = (1 - k) ** 1.5; return; }
      const pos = it.follow ? headTop(it.follow, _hp) : _hp.set(...(it.at || [0, 1, 0]));
      const pop = k < .12 ? (k / .12) * 1.25 : k < .2 ? 1.25 - (k - .12) / .08 * .25 : k > .85 ? 1 - (k - .85) / .15 : 1;
      let x = pos.x, y = pos.y, z = pos.z, s = it.size * pop;
      if (it.kind === 'mark') y += .15 + Math.sin(time * 6) * .03;
      if (it.kind === 'sweat') { x += .22; y -= .1 + k * .25; }
      if (it.kind.startsWith('orbit')) { const a = time * 5 + (+it.kind.slice(5)) * 2.094; x += Math.cos(a) * .35; z += Math.sin(a) * .35; y += .05 + Math.sin(a * 2) * .04; }
      if (it.kind === 'text') { sp.material.rotation = Math.sin(time * 9) * .05 + (it.spin || 0); y += k * .3; }
      sp.position.set(x, y, z); sp.scale.set(s * it.aspect, s, 1); sp.material.opacity = Math.min(1, (1 - k) * 6);
    });
    // screen fx
    const pu = post.material.uniforms; let flash = 0, chroma = 0, speed = 0, punch = 0, shake = 0, flashAt = null;
    screenFx.forEach(f => { const k = (realT - f.t) / f.dur; if (k < 0 || k > 1) return; const dec = 1 - k;
      if (f.type === 'flash') { const v = dec * dec * f.amount; if (v > flash) { flash = v; pu.uFlashColor.value.set(f.color); flashAt = f.at; } }
      if (f.type === 'chroma') chroma = Math.max(chroma, dec * 6 * f.amount);
      if (f.type === 'hitstop') return;
      if (f.type === 'speed') speed = Math.max(speed, Math.min(1, k * 6, (1 - k) * 6) * f.amount);
      if (f.type === 'punch') punch = Math.max(punch, Math.sin(Math.min(1, k * 3) * Math.PI) * .14 * f.amount + (k > .33 ? dec * .06 * f.amount : 0));
      if (f.type === 'shake') shake = Math.max(shake, dec * .06 * Math.min(2, f.amount)); });
    if (state.calm) { flash = Math.min(flash * .35, .2); chroma = 0; speed *= .3; shake = 0; punch *= .4; }   // reduced motion / photosensitive-safe: ?calm=1
    pu.uFlash.value = flash; pu.uChroma.value = chroma; pu.uSpeed.value = speed; pu.uFlashPos.value.z = 0;
    if (flash && flashAt) { const v = _hp.set(...flashAt).project(camera); if (v.z < 1 && Math.abs(v.x) < 1.3 && Math.abs(v.y) < 1.3) pu.uFlashPos.value.set(v.x * .5 + .5, v.y * .5 + .5, .45); }
    const fov = (state.fov || 55) * (1 - punch); if (Math.abs(camera.fov - fov) > 1e-4) { camera.fov = fov; camera.updateProjectionMatrix(); }
    shake = shake * shake / .06;                                                         // trauma²: big hits shake hard, small ones barely
    if (shake) { camera.position.x += Math.sin(realT * 61) * shake; camera.position.y += Math.sin(realT * 47) * shake; camera.rotation.z += Math.sin(realT * 53) * shake * .5; }
    pu.uImpact.value = 0;
    if (!state.calm) screenFx.forEach(f => { if (f.type !== 'impactframe' || time < f.t || realT >= f.t + f.dur) return;
      let x = .5, y = .5; if (f.at) { const v = _hp.set(...f.at).project(camera); if (v.z > 1 || Math.abs(v.x) > 1.05 || Math.abs(v.y) > 1.05) return; x = v.x * .5 + .5; y = v.y * .5 + .5; }   // hit off screen: no impact frame
      const first = realT - f.t < f.dur / 2; pu.uImpact.value = f.style === 'invert' ? 2 : first ? (f.style === 'tint' ? 3 : 1) : 2;
      pu.uImpactPos.value.set(x, y, f.at ? camera.position.distanceTo(_hp.set(...f.at)) + 6 : 14); pu.uImpactTint.value.set(f.tint || '#ffffff'); });
  }

  // selective bloom: draw only GLOW_LAYER (additive VFX) into a half-res buffer, depth-tested against the main pass; post blurs and adds it
  const _res = new THREE.Vector2(), _clr = new THREE.Color();
  function glowPass() {
    const pu = post.material.uniforms; if (pu.uGlow.value <= 0) return;
    let any = false; scene.traverseVisible(o => { if (!any && o.layers.isEnabled(GLOW_LAYER)) any = true; });
    renderer.getClearColor(_clr); const ca = renderer.getClearAlpha(), bg = scene.background, fog = scene.fog;
    renderer.setRenderTarget(glowRT); renderer.setClearColor(0x000000, 1); renderer.clear(true, false, false);
    if (any) {
      _res.copy(U.uRes.value); U.uRes.value.set(glowRT.width, glowRT.height); GLOW.pass.value = 1; GLOW.depth.value = rt.depthTexture; scene.background = null;
      camera.layers.set(GLOW_LAYER); renderer.render(scene, camera); camera.layers.set(0); camera.layers.enable(1);
      U.uRes.value.copy(_res); GLOW.pass.value = 0; GLOW.depth.value = null; scene.background = bg;
    }
    renderer.setClearColor(_clr, ca);
  }
  // ?view=wire | normals draws every mesh as bare structure (wireframe, or smooth normals as colour) to judge shape apart from surface; check.py --passes uses it
  const VIEW = new URLSearchParams(location.search).get('view');
  const VIEW_MAT = VIEW === 'wire' ? new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true }) : VIEW === 'normals' ? new THREE.MeshNormalMaterial() : null;
  function render(time = 0, realT = time, out = null, grainT = time) {
    updateEnv(time); updateVfx(time, realT);
    if (voices.length) applyVoices(realT);
    updateActors(time);
    rigs.forEach(r => { if (r.root.parent) { updateFace(r, time); r.blob.position.set(r.root.position.x, .03, r.root.position.z); } });
    billboards.forEach(b => { if (!b.root.parent) return; const p = b.root.position; b.root.rotation.y = Math.atan2(camera.position.x - p.x, camera.position.z - p.z); });
    post.material.uniforms.uTime.value = grainT % 10 + 1;
    if (sky) sky.position.copy(camera.position);
    if (!shotThisFrame) dofShot(null); shotThisFrame = false;
    giPass(); shadowPass(); reflectionPass(); clearWaterPass();
    renderer.setRenderTarget(rt); scene.overrideMaterial = VIEW_MAT; renderer.render(scene, camera); scene.overrideMaterial = null;
    glowPass();
    const pu = post.material.uniforms; pu.uAir.value = airPass() ? 1 : 0; if (pu.uAir.value) pu.tAir.value = airRT.texture;
    if (gradeOpt) { const v = renderer.getDrawingBufferSize(_mbSize); if (!gradeRT) gradeRT = new THREE.WebGLRenderTarget(v.x, v.y, HALF); if (gradeRT.width !== v.x || gradeRT.height !== v.y) gradeRT.setSize(v.x, v.y); }
    renderer.setRenderTarget(gradeOpt ? gradeRT : out); renderer.render(postScene, postCam);
    if (gradeOpt) gradePass(out, grainT);
  }
  // ---------------- motion blur: temporal accumulation ----------------
  // ?mb=N draws N sub-frames spread over a shutter window (?shutter=<seconds>, render.py sends half a frame = 180°) and averages them.
  // Every pose is a pure function of time, so each sub-frame is exact; each also gets a golden-angle sub-pixel offset, which adds anti-aliasing.
  // Skipped for pixel styles (lowRes), whose look is deliberate.
  const mbCopy = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { tSrc: { value: null }, uW: { value: 1 } }, depthTest: false, depthWrite: false,
    vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: 'uniform sampler2D tSrc; uniform float uW; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(tSrc, vUv).rgb*uW, 1.); }' }));
  const mbScene = new THREE.Scene(); mbScene.add(mbCopy);
  const mbOpt = { depthBuffer: false, type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter };
  let mbSub = null, mbAcc = null; const _mbSize = new THREE.Vector2();
  function mbTargets() {
    renderer.getDrawingBufferSize(_mbSize); const w = _mbSize.x, h = _mbSize.y;
    if (!mbSub) { mbSub = new THREE.WebGLRenderTarget(w, h, mbOpt); mbAcc = new THREE.WebGLRenderTarget(w, h, mbOpt); }
    else if (mbSub.width !== w || mbSub.height !== h) { mbSub.setSize(w, h); mbAcc.setSize(w, h); }
  }
  // frameAt(ts) poses the clip at a time and returns its warped time; samples = sub-frame count; shutter = window in seconds
  function renderBlurred(t, samples, shutter, frameAt) {
    mbTargets();
    renderer.setRenderTarget(mbAcc); renderer.setClearColor(0x000000, 1); renderer.clear(true, false, false);
    const W = rt.width, H = rt.height, mat = mbCopy.material;
    for (let i = 0; i < samples; i++) {
      const ts = Math.max(0, t + ((i + .5) / samples - .5) * shutter), a = (i + .5) * 2.39996, r = Math.sqrt((i + .5) / samples) * .5;
      const w = frameAt(ts);
      camera.setViewOffset(W, H, Math.cos(a) * r, Math.sin(a) * r, W, H);
      render(w, ts, mbSub, t);
      mat.uniforms.tSrc.value = mbSub.texture; mat.uniforms.uW.value = 1 / samples;
      mat.blending = THREE.CustomBlending; mat.blendEquation = THREE.AddEquation; mat.blendSrc = THREE.OneFactor; mat.blendDst = THREE.OneFactor;
      const keep = renderer.autoClear; renderer.autoClear = false;     // add onto the accumulator instead of clearing it
      renderer.setRenderTarget(mbAcc); renderer.render(mbScene, postCam); renderer.autoClear = keep;
    }
    camera.clearViewOffset();
    mat.uniforms.tSrc.value = mbAcc.texture; mat.uniforms.uW.value = 1; mat.blending = THREE.NoBlending;
    renderer.setRenderTarget(null); renderer.render(mbScene, postCam);
  }
  // ---------------- player ----------------
  // kit.run({ duration, frame(T), shots?: SHOTS, mood?: 'light'|'tense'|'sad', audio?: url, onTick?(T) }) → { play, pause, toggle, restart, seek(T), get time, get playing }
  //   ?t=12      freeze at 12 s (used by check.py)        ?render=1  no loop, HUD hidden, window.vibe for render.py
  //   ?nodraw=1  logic only, nothing drawn (render.py collects sound cues this way)
  // composition guides: thirds (white) + platform UI zones (red), picked by the viewport's aspect:
  //   tall (< 0.7, 9:16): Shorts/Reels/TikTok, top 108 px, bottom 320 px, right 120 px, left 60 px of 1080×1920
  //   square / 4:5 (0.7–1.4): feed posts, bottom 12% (caption + reactions) and a 5% margin
  //   wide (> 1.4, 16:9): YouTube/TV title-safe, a 5% margin all round and the bottom 15% (player controls)
  function guides() {
    const c = document.createElement('canvas'); c.style.cssText = 'position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:50'; document.body.appendChild(c);
    const draw = () => { const w = c.width = innerWidth, h = c.height = innerHeight, g = c.getContext('2d'), a = w / h, m = Math.round(Math.min(w, h) * .05);
      g.fillStyle = 'rgba(255,40,40,.22)';
      if (a < .7) { const sx = w / 1080, sy = h / 1920; g.fillRect(0, 0, w, 108 * sy); g.fillRect(0, h - 320 * sy, w, 320 * sy); g.fillRect(w - 120 * sx, 0, 120 * sx, h); g.fillRect(0, 0, 60 * sx, h); }
      else { const b = h * (a > 1.4 ? .15 : .12); g.fillRect(0, 0, w, m); g.fillRect(0, h - b, w, b); g.fillRect(0, 0, m, h); g.fillRect(w - m, 0, m, h); }
      if (state.protect && ratio(state.protect) < a) { const pw = h * ratio(state.protect); g.strokeStyle = 'rgba(255,210,63,.9)'; g.lineWidth = 2; g.strokeRect((w - pw) / 2, 1, pw, h - 2); }   // protected (center-safe) strip
      g.strokeStyle = 'rgba(255,255,255,.7)'; g.lineWidth = 1; g.beginPath(); [1, 2].forEach(i => { g.moveTo(w * i / 3, 0); g.lineTo(w * i / 3, h); g.moveTo(0, h * i / 3); g.lineTo(w, h * i / 3); }); g.stroke(); };
    draw(); addEventListener('resize', draw);
  }
  function run(o) {
    const Q = new URLSearchParams(location.search), frozen = Q.get('t'), rendering = Q.get('render') === '1';
    if (Q.get('calm') === '1') state.calm = true;
    if (Q.get('motion') || o.motion) motion.use(Q.get('motion') || o.motion);   // motion personality: playful | premium | corporate | energetic
    state.protect = Q.get('protect') || o.protect || null;          // center-safe: ?protect=9:16 keeps every composed shot inside a 9:16 strip
    if (Q.get('guides') === '1') guides();                         // rule-of-thirds grid + platform safe zones for the current aspect
    if (o.shots && o.lint !== false && !rendering) lintShots(o.shots, o.frame).forEach(w => console.warn('[vibe-lint] ' + w));
    let T = +(frozen || 0), playing = !frozen && !rendering; const audio = o.audio && !rendering ? new Audio(o.audio) : null;
    const nodraw = Q.get('nodraw') === '1';                         // render.py's sound pass: run the clip's logic (cues, footsteps) without drawing
    const MB = Math.min(32, Math.max(1, Math.round(+Q.get('mb') || 1))), SHUTTER = Math.max(0, +Q.get('shutter') || 0);
    const draw = t => {
      let w = warp(t); nowT = w;
      if (!nodraw && MB > 1 && SHUTTER > 0 && !STYLES[state.style].lowRes) {
        const log = logEvents; logEvents = false;          // sub-frames must not log footsteps or impacts twice
        renderBlurred(t, MB, SHUTTER, ts => { const ws = warp(ts); nowT = ws; o.frame(ws); return ws; });
        logEvents = log; w = warp(t); nowT = w; o.frame(w);   // leave the clip's state, events and captions at the centre time
        if (o.captionElement && captions.length) paintCaption(o.captionElement, t);
        o.onTick && o.onTick(t);
        return;
      }
      o.frame(w);
      if (!nodraw) {
        render(w, t);
        if (o.captionElement && captions.length) paintCaption(o.captionElement, t);
      }
      o.onTick && o.onTick(t);
    };
    const ctl = {
      get time() { return T; }, get playing() { return playing; },
      play() { playing = true; if (audio) { audio.currentTime = T; audio.play().catch(() => {}); } }, pause() { playing = false; if (audio) audio.pause(); },
      toggle() { playing ? ctl.pause() : ctl.play(); return playing; }, restart() { T = 0; ctl.play(); }, seek(t) { T = t; if (audio) audio.currentTime = t; draw(T); }
    };
    // cues for scripts/soundtrack.py: shot cuts, whips, caption changes (with speaker), fades, scene
    const cues = [];
    (o.shots || []).forEach((S, i) => {
      cues.push({ t: S.t[0], type: i ? 'cut' : 'start', mood: S.mood, whip: !!S.whip, shake: !!S.shake });
      if (S.fadeIn) cues.push({ t: S.t[0], type: 'fadein', dur: S.fadeIn }); if (S.fadeOut) cues.push({ t: S.t[1] - S.fadeOut, type: 'fadeout', dur: S.fadeOut });
      if (!o.captionElement || !captions.length) (S.caps || []).forEach((c, j, arr) => { const t = S.t[0] + (S.t[1] - S.t[0]) * j / arr.length;
        cues.push({ t, type: 'caption', who: c && typeof c === 'object' ? c.who || null : null, len: (S.t[1] - S.t[0]) / arr.length }); });
    });
    if (o.captionElement) captions.forEach(c => cues.push({t: c.start, type: 'caption',
      who: c.who, len: c.end - c.start, text: c.text, timing: c.timing}));
    logEvents = rendering;
    state.duration = o.duration; planImpacts();
    if (o.lint !== false && !rendering) lintImpacts(o.shots).forEach(w => console.warn('[vibe-lint] ' + w));
    vfxCues.forEach(c => cues.push(c));
    let lost = false;
    renderer.domElement.addEventListener('webglcontextlost', () => { lost = true; });
    window.vibe = { duration: o.duration, fps: o.fps || 30, setTime(t) { T = t; draw(t); return true; }, get ready() { return assetsPending === 0; }, events,
      get contextLost() { return lost || renderer.getContext().isContextLost(); },
      get usesPsx() { return rigs.some(r => r.opts.rig === 'psx'); },
      inspectFrame: () => inspectFrame(o.shots, nowT, o.captionElement), impactPlan,
      get speech() {
        return voices.map(v => {
          const first = v.env.findIndex(level => level > .08);
          const last = v.env.findLastIndex(level => level > .08);
          return {who:v.name, engine:v.engine, t:v.start + Math.max(first,0)/v.fps,
            end:v.start + (last+1)/v.fps, silent:first < 0};
        });
      },
      cues, scene: sceneInfo ? { name: sceneInfo.name, variant: sceneInfo.variant } : null, mood: o.mood || 'light' };
    if (rendering) { document.documentElement.classList.add('render'); draw(T); return ctl; }
    const clock = new THREE.Clock();
    renderer.setAnimationLoop(() => {
      const dt = Math.min(clock.getDelta(), .05);
      if (playing) { T += dt; if (T >= o.duration) { T = 0; if (audio) audio.currentTime = 0; } }
      draw(T);
    });
    return ctl;
  }
  // budget check: live particle buffers / counts (what game-vfx calls the effect budget); check.py prints it
  function vfxStats() { let particles = 0, draws = 0; vfxItems.forEach(it => { if (it.obj) { draws++; particles += it.obj.geometry.attributes.position.count; } }); return { draws, particles, debris: debris.length }; }
  function clearVfx() { mirrorHide.length = 0; vfxItems.length = 0; screenFx.length = 0; vfxCues.length = 0; lights.length = 0; shocks.length = 0; debris.length = 0; orbs.forEach(O => O.g.removeFromParent()); orbs.length = 0; hits.length = 0; hitsDirty = false; scars.forEach(S => { S.d.removeFromParent(); S.hot.removeFromParent(); }); scars.length = 0; bolts.forEach(B => B.obj.removeFromParent()); bolts.length = 0; U.uPLI.value = 0; }
  function clearCast() { cast.clear(); billboards.length = 0; rigs.length = 0; actors.length = 0; voices.length = 0; captions.length = 0; }

  // ---------------- nature (opt-in): noise rocks, procedural PBR maps, instanced plants, falling and still water, light shafts ----------------
  // Nothing here runs unless a page calls it. All randomness is local and seeded, so frames repeat exactly and kit.rnd() is not advanced.
  const mirrorHide = [];
  const seeded = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
  const hash3 = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); };
  function noise3(x, y, z) {
    const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z), f = v => v * v * (3 - 2 * v), u = f(x - xi), v = f(y - yi), w = f(z - zi), L = (a, b, t) => a + (b - a) * t;
    const h = (i, j, k) => hash3(xi + i, yi + j, zi + k);
    return L(L(L(h(0, 0, 0), h(1, 0, 0), u), L(h(0, 1, 0), h(1, 1, 0), u), v), L(L(h(0, 0, 1), h(1, 0, 1), u), L(h(0, 1, 1), h(1, 1, 1), u), v), w);
  }
  // ---------------- subdivision surface (Catmull-Clark) with creases: model from a simple cage, smooth shaded ----------------
  function catmullClark(V, F, C, levels) {                   // V: [x,y,z][], F: index loops (closed mesh), C: Map 'a_b' → crease sharpness
    const key = (a, b) => (a < b ? a + '_' + b : b + '_' + a), add = (o, p, k = 1) => { o[0] += p[0] * k; o[1] += p[1] * k; o[2] += p[2] * k; return o; };
    for (let l = 0; l < levels; l++) {
      const fp = F.map(f => { const c = [0, 0, 0]; f.forEach(i => add(c, V[i], 1 / f.length)); return c; }), E = new Map();
      F.forEach((f, fi) => f.forEach((a, i) => { const b = f[(i + 1) % f.length], k = key(a, b); let e = E.get(k); if (!e) E.set(k, e = { a, b, f: [], s: C.get(k) || 0 }); e.f.push(fi); }));
      const near = V.map(() => ({ F: [], E: [] })); F.forEach((f, fi) => f.forEach(i => near[i].F.push(fi))); E.forEach(e => { near[e.a].E.push(e); near[e.b].E.push(e); });
      const out = V.map((v, i) => {
        const n = near[i].E.length, sharp = near[i].E.filter(e => e.s > 0), q = [0, 0, 0];
        near[i].F.forEach(f => add(q, fp[f], 1 / near[i].F.length / n));
        near[i].E.forEach(e => add(add(q, V[e.a], 1 / n / n), V[e.b], 1 / n / n));
        add(q, v, (n - 3) / n);
        if (sharp.length < 2) return q;
        const t = Math.min(1, sharp.reduce((m, e) => m + e.s, 0) / sharp.length), h = [0, 0, 0];
        if (sharp.length > 2) add(h, v); else { add(h, v, .75); sharp.forEach(e => add(h, V[e.a === i ? e.b : e.a], .125)); }
        return add(add([0, 0, 0], q, 1 - t), h, t);
      });
      const NC = new Map(), fi0 = out.length; fp.forEach(c => out.push(c));
      E.forEach(e => { const mid = add(add([0, 0, 0], V[e.a], .5), V[e.b], .5), sm = add(add(add(add([0, 0, 0], V[e.a], .25), V[e.b], .25), fp[e.f[0]], .25), fp[e.f[1] ?? e.f[0]], .25), t = Math.min(1, e.s);
        e.i = out.length; out.push(add(add([0, 0, 0], sm, 1 - t), mid, t)); if (e.s > 1) { NC.set(key(e.a, e.i), e.s - 1); NC.set(key(e.i, e.b), e.s - 1); } });
      const nf = []; F.forEach((f, fi) => f.forEach((a, i) => { const n = f.length; nf.push([a, E.get(key(a, f[(i + 1) % n])).i, fi0 + fi, E.get(key(f[(i + n - 1) % n], a)).i]); }));
      V = out; F = nf; C = NC;
    }
    return { V, F };
  }
  function boxCage([w, h, d], [nx, ny, nz]) {                // a box as quads with shared vertices; `edge` lists the edges on the box's own edges
    const V = [], F = [], at = new Map(), on = [], N = [nx, ny, nz], size = [w, h, d];
    const vert = c => { const k = c.join(); if (!at.has(k)) { at.set(k, V.length); V.push(c.map((v, a) => (v / N[a] - .5) * size[a])); on.push(c.map((v, a) => (v === 0 || v === N[a]))); } return at.get(k); };
    [0, 1, 2].forEach(a => { const b = (a + 1) % 3, c = (a + 2) % 3; [0, 1].forEach(side => { for (let i = 0; i < N[b]; i++) for (let j = 0; j < N[c]; j++) {
      const q = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(([u, v]) => { const p = [0, 0, 0]; p[a] = side * N[a]; p[b] = u; p[c] = v; return vert(p); }); F.push(side ? q : q.reverse()); } }); });
    const edge = []; F.forEach(f => f.forEach((a, i) => { const b = f[(i + 1) % 4]; if (on[a].filter((x, k) => x && on[b][k] && V[a][k] === V[b][k]).length >= 2) edge.push([a, b]); }));
    return { V, F, edge };
  }
  // kit.subsurf({ size, seg, level, crease, jitter, seed, mat }) or ({ verts, faces, … }) → cage → Catmull-Clark → smooth-shaded mesh.
  //   crease 0 = pebble-round · 1 = soft stone · 2 = plank or frame whose edges stay readable. level 1 for small or far things, 2-3 close up.
  function subsurf(o = {}) {
    const R = seeded(o.seed || 1), level = o.level ?? 2, cage = o.verts ? { V: o.verts, F: o.faces, edge: o.faces.flatMap(f => f.map((a, i) => [a, f[(i + 1) % f.length]])) } : boxCage(o.size || [1, 1, 1], o.seg || [2, 2, 2]);
    const j = o.jitter ?? 0, V = cage.V.map(v => v.map(c => c + (R() - .5) * j * 2)), C = new Map();
    if (o.crease) cage.edge.forEach(([a, b]) => C.set(a < b ? a + '_' + b : b + '_' + a, o.crease));
    const m = catmullClark(V, cage.F, C, level), g = new THREE.BufferGeometry(), idx = [];
    m.F.forEach(f => { for (let i = 1; i < f.length - 1; i++) idx.push(f[0], f[i], f[i + 1]); });
    g.setAttribute('position', new THREE.Float32BufferAttribute(m.V.flat(), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(m.V.length * 2), 2)); g.setIndex(idx); g.computeVertexNormals();
    return new THREE.Mesh(g, o.mat || mat('#8a7a66'));
  }
  // kit.rock({ size: [w, h, d], mat, seed, rough, detail, strata }) → a block pushed out of shape by noise (boulder, cliff chunk, masonry stone)
  function rock(o = {}) {
    const [w, h, d] = o.size || [1, 1, 1], n = o.detail ?? 10, k = o.rough ?? .22, sd = (o.seed || 1) * 13.7;
    const level = o.level ?? (n <= 7 ? 2 : n <= 16 ? 3 : 4), seg = level >= 4 ? 3 : 2;
    const mesh = subsurf({ size: [w * 1.06, h * 1.06, d * 1.06], seg: [seg, seg, seg], level, crease: 1.6 * (1 - (o.round ?? .45)), jitter: Math.min(w, h, d) * k * .45, seed: (o.seed || 1) + 3, mat: o.mat || mat('#77756f') });
    const g = mesh.geometry, P = g.attributes.position;
    for (let i = 0; i < P.count; i++) {
      const x = P.getX(i), y = P.getY(i), z = P.getZ(i), s = 1.6 / Math.max(.4, Math.min(w, h, d));
      let f = noise3(x * s * .6 + sd, y * s * .6, z * s * .6) * .65 + noise3(x * s * 1.7, y * s * 1.7 + sd, z * s * 1.7) * .25 + noise3(x * s * 4, y * s * 4, z * s * 4 + sd) * .1 - .5;
      if (o.strata) f += (noise3(sd, y * 2.4, 0) - .5) * .45;                                                // horizontal rock layers
      P.setXYZ(i, x * (1 + f * k * 2), y * (1 + f * k), z * (1 + f * k * 2));
    }
    g.computeVertexNormals(); return mesh;
  }
  // kit.softBox({ size: [w, h, d], mat, crease, wobble, seed, level }) → plank, post or frame: a creased subdivision cage, slightly uneven
  function softBox(o = {}) {
    const size = o.size || [1, 1, 1];
    return subsurf({ size, seg: [2, 2, 2], level: o.level ?? 2, crease: o.crease ?? 1.6, jitter: o.wobble ?? .012, seed: o.seed, mat: o.mat });
  }
  // kit.pbrProc('rock' | 'wood' | 'slate' | 'moss') → colour texture carrying its own normal + roughness maps: mat('#fff', tex, { triplanar: true })
  const procCache = {};
  function pbrProc(kind, o = {}) {
    const key = kind + (o.scale || '');
    if (procCache[key]) return procCache[key];
    const N = 256, H = new Float32Array(N * N), col = new Uint8Array(N * N * 4), nrm = new Uint8Array(N * N * 4), rgh = new Uint8Array(N * N * 4);
    const pn = (x, y, px, py, s) => { const xi = Math.floor(x), yi = Math.floor(y), u = x - xi, v = y - yi, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);   // tileable value noise
      const h = (i, j) => hash3((xi + i) % px, (yi + j) % py, s);
      return (h(0, 0) * (1 - a) + h(1, 0) * a) * (1 - b) + (h(0, 1) * (1 - a) + h(1, 1) * a) * b; };
    const fbm = (u, v, fx, fy, s) => pn(u * fx, v * fy, fx, fy, s) * .55 + pn(u * fx * 2, v * fy * 2, fx * 2, fy * 2, s + 1) * .28 + pn(u * fx * 4, v * fy * 4, fx * 4, fy * 4, s + 2) * .17;
    const mix = (a, b, t) => a.map((c, i) => c + (b[i] - c) * Math.min(1, Math.max(0, t)));
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const u = x / N, v = y / N, i = y * N + x; let c, h, r;
      if (kind === 'wood') { const plank = Math.floor(u * 5), gap = Math.abs(u * 5 - Math.round(u * 5)) < .035, g = fbm(u, v, 40, 3, 5 + plank);
        h = gap ? 0 : .55 + g * .45; c = mix([72, 45, 26], [152, 103, 62], g * 1.4 - .2 + (hash3(plank, 2, 3) - .5) * .5); if (gap) c = [28, 18, 10]; r = .62 + g * .2; }
      else if (kind === 'slate') { const row = Math.floor(v * 6), su = u * 5 + (row % 2) * .5, edge = Math.abs(su - Math.round(su)) < .03, lip = v * 6 - row, g = fbm(u, v, 14, 14, 9);
        h = edge ? .1 : lip * .7 + g * .3; c = mix([44, 52, 68], [96, 104, 116], g * 1.5 - .3 + (hash3(Math.floor(su) % 5, row, 4) - .5) * .6); if (edge || lip < .08) c = [24, 28, 36]; r = .45 + g * .3; }
      else if (kind === 'sand') { const g = fbm(u, v, 9, 9, 21), f = fbm(u, v, 62, 62, 23), peb = fbm(u, v, 30, 30, 27);                 // silt, plaster, dry earth: no cracks
        h = g * .35 + f * .4 + (peb > .6 ? .3 : 0); c = mix([128, 112, 88], [206, 192, 164], g * 1.2 - .2 + (f - .5) * .9); r = .8 + f * .18; }
      else if (kind === 'bark') { const g = fbm(u, v, 18, 5, 31), f = fbm(u, v, 40, 22, 33), band = fbm(u, v, 3, 26, 35), ring = band > .57 ? 1 : 0;   // cherry bark: grey-brown with raised cross bands
        h = g * .6 + f * .25 + ring * .3; c = mix([70, 58, 52], [142, 122, 108], g * 1.4 - .2 + (f - .5) * .5); if (ring) c = mix(c, [168, 140, 118], .5); r = .7 + f * .25; }
      else if (kind === 'moss') { const g = fbm(u, v, 24, 24, 11); h = g; c = mix([30, 52, 18], [110, 148, 46], g * 1.8 - .45); r = .96; }
      else { const g = fbm(u, v, 6, 6, 1), f = fbm(u, v, 26, 26, 3), crack = Math.abs(fbm(u, v, 5, 5, 7) - .5) < .012;
        h = g * .7 + f * .3 - (crack ? .25 : 0); c = mix([70, 68, 66], [152, 146, 134], g * 1.7 - .4 + (f - .5) * .6); if (crack) c = c.map(k => k * .6); r = .72 + f * .22; }
      H[i] = h; col.set([c[0], c[1], c[2], 255], i * 4); const R = Math.round(Math.min(1, r) * 255); rgh.set([R, R, R, 255], i * 4);
    }
    const at = (x, y) => H[((y + N) % N) * N + ((x + N) % N)];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const n = new THREE.Vector3((at(x - 1, y) - at(x + 1, y)) * 4, (at(x, y - 1) - at(x, y + 1)) * 4, 1).normalize();
      nrm.set([(n.x * .5 + .5) * 255, (n.y * .5 + .5) * 255, (n.z * .5 + .5) * 255, 255], (y * N + x) * 4);
    }
    const make = (data, srgb) => { const t = new THREE.DataTexture(data, N, N, THREE.RGBAFormat); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = maxAniso; t.needsUpdate = true; return t; };
    const t = make(col, true); t.userData.pbr = { normal: make(nrm), rough: make(rgh), scale: o.scale || 1, normalScale: 1 };
    return (procCache[key] = t);
  }
  function joinGeos(list) {                                     // position + normal + uv of several geometries, as one
    const parts = list.map(g => g.index ? g.toNonIndexed() : g), out = new THREE.BufferGeometry();
    [['position', 3], ['normal', 3], ['uv', 2]].forEach(([k, s]) => { const a = []; parts.forEach(g => a.push(...g.attributes[k].array)); out.setAttribute(k, new THREE.Float32BufferAttribute(a, s)); });
    return out;
  }
  // fractal branching: a trunk that forks into smaller, bent, tapering limbs, with leaves at the tips
  function fractalTree(seed, { depth = 4, leaf = .11, leaves = 34 } = {}) {
    const R = seeded(seed), wood = [], green = [], up = new THREE.Vector3(0, 1, 0);
    const limb = (from, dir, len, r, d) => {
      let p = from.clone(), v = dir.clone(); const segs = d === 0 ? 4 : 2;
      for (let i = 0; i < segs; i++) { v.add(new THREE.Vector3(R() - .5, (R() - .2) * .5, R() - .5).multiplyScalar(d ? .45 : .2)).normalize();
        const r0 = r * (1 - i / segs * .35), r1 = r * (1 - (i + 1) / segs * .35), l = len / segs, g = new THREE.CylinderGeometry(r1, r0 * (d === 0 && i === 0 ? 1.45 : 1), l * 1.06, d < 2 ? 9 : 5);
        g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(up, v)); const q = p.clone().addScaledVector(v, l); g.translate((p.x + q.x) / 2, (p.y + q.y) / 2, (p.z + q.z) / 2); wood.push(g);
        if (d > 0 && d < depth - 1 && i === 0 && R() < .5) limb(q, side(v), len * .5, r1 * .5, d + 2);
        p = q; }
      if (d >= depth - 1) { for (let i = 0; i < leaves; i++) { const a = R() * 6.283, u = R() * 2 - 1, k = Math.cbrt(R()) * .42, q = Math.sqrt(1 - u * u);
          green.push(new THREE.CircleGeometry(leaf * (.7 + R() * .6), 5).scale(1, .55, 1).rotateX(R() * 2.4 - 1.2).rotateY(R() * 6.283).translate(p.x + q * Math.cos(a) * k, p.y + u * k * .7, p.z + q * Math.sin(a) * k)); } return; }
      for (let i = 0; i < 3; i++) limb(p, side(v), len * (.68 + R() * .16), r * .55, d + 1);
    };
    const side = v => v.clone().add(new THREE.Vector3(R() - .5, R() * .55 - .12, R() - .5).normalize().multiplyScalar(1.05)).normalize();
    limb(new THREE.Vector3(), up.clone(), 1.7, .17, 0);
    return [joinGeos(wood), joinGeos(green)];
  }
  function pineGeo(seed) {                                    // conifer: drooping whorls of ragged needle sprays round a tapered trunk
    const R = seeded(seed), needles = [];
    for (let w = 0; w < 17; w++) { const y = .8 + w * .17, reach = .95 * (1 - w / 19) + .08;
      for (let b = 0; b < 8; b++) { const a = b * .785 + w * 1.3 + R() * .5, L = reach * (.7 + R() * .5);
        for (let n = 0; n < 9; n++) { const t = (n + .5) / 9, wid = L * .2 * (1 - t * .7);
          const g = new THREE.ConeGeometry(wid * .5, L * .28, 3).scale(1, 1, .25).rotateZ(-1.5708 + (R() - .5) * 1.5).translate(L * t, -L * t * t * .34 + (R() - .5) * .08, (R() - .5) * wid * 2); g.rotateY(a); g.translate(0, y, 0); needles.push(g); } } }
    needles.push(new THREE.ConeGeometry(.09, .5, 5).translate(0, 3.85, 0));
    return joinGeos(needles);
  }
  const PLANTS = {
    pine: sd => [[new THREE.CylinderGeometry(.03, .15, 3.6, 8).translate(0, 1.8, 0), '#4a3424', 0], [pineGeo(sd), '#2c5133', .2, THREE.DoubleSide]],
    tree: sd => { const [wood, green] = fractalTree(sd); return [[wood, '#5a4634', 0], [green, '#4b7d31', .25, THREE.DoubleSide]]; },
    lily: () => [[new THREE.CircleGeometry(.34, 18, .35, 5.9).rotateX(-Math.PI / 2), '#3f6e34', 0, THREE.DoubleSide]],
    reed: () => { const R = seeded(31), g = []; for (let i = 0; i < 16; i++) { const h = .7 + R() * .8; g.push(new THREE.ConeGeometry(.022, h, 4).translate(0, h / 2, 0).rotateZ((R() - .5) * .45).translate((R() - .5) * .4, 0, (R() - .5) * .4)); }
      return [[joinGeos(g), '#718a3c', .7]]; },
    bush: () => { const R = seeded(9), leaves = [];                        // leafy shrub: many small blades, ragged outline
      for (let i = 0; i < 260; i++) { const a = R() * 6.283, u = R(), r = Math.cbrt(R()) * .5;
        leaves.push(new THREE.CircleGeometry(.085, 5).scale(1, .55, 1).rotateX(R() * 2.6 - 1.3).rotateY(R() * 6.283).translate(Math.cos(a) * r, .08 + u * .55 * (1 - r), Math.sin(a) * r)); }
      return [[joinGeos(leaves), '#47772f', .3, THREE.DoubleSide]]; },
    fern: () => [[joinGeos([...Array(9)].map((_, i) => new THREE.ConeGeometry(.09, .85, 3).translate(0, .42, 0).rotateZ(.95).rotateY(i * .7))), '#4f8a36', .7]],
    grass: () => [[joinGeos([...Array(7)].map((_, i) => new THREE.ConeGeometry(.028, .55, 3).translate(0, .27, 0).rotateZ(.15 + (i % 3) * .2).rotateY(i * .9))), '#6d9c3e', .9]]
  };
  // kit.foliage({ kind: 'tree' | 'lily' | 'reed' | 'pine' | 'bush' | 'fern' | 'grass', count, at: (i, rnd) => [x, y, z] | null, scale: [min, max], seed }) → Group of InstancedMesh
  function foliage(o = {}) {
    const R = seeded(o.seed || 41), [s0, s1] = o.scale || [.7, 1.3], spots = [], count = o.count ?? 200;
    for (let i = 0; i < count; i++) { const p = o.at ? o.at(i, R) : [R() * 20 - 10, 0, R() * 20 - 10]; if (p) spots.push([p, s0 + R() * (s1 - s0), R() * 6.283, .78 + R() * .44]); }
    const G = new THREE.Group(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), tint = new THREE.Color();
    PLANTS[o.kind || 'bush'](o.seed || 41).forEach(([geo, color, sway, side]) => {
      const im = new THREE.InstancedMesh(geo, mat(color, null, { sway, side }), spots.length);
      spots.forEach(([p, s, yaw, shade], i) => { m4.compose(new THREE.Vector3(...p), q.setFromAxisAngle(up, yaw), new THREE.Vector3(s, s, s)); im.setMatrixAt(i, m4);
        const dry = hash3(i, o.seed || 41, 3);                                  // no two plants the same green: some yellowed, some deep
        im.setColorAt(i, tint.setRGB(shade * (1 + Math.max(0, dry - .62) * 1.1), shade * (1 + (dry - .5) * .14), shade * (1 - (dry - .5) * .35))); });
      im.frustumCulled = false; G.add(im);
    });
    world.add(G); return G;
  }
  const WATER_NOISE = `float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
      float a = fract(sin(dot(i, vec2(127.1,311.7)))*43758.5), b = fract(sin(dot(i+vec2(1,0), vec2(127.1,311.7)))*43758.5),
            c = fract(sin(dot(i+vec2(0,1), vec2(127.1,311.7)))*43758.5), d = fract(sin(dot(i+vec2(1,1), vec2(127.1,311.7)))*43758.5);
      return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }`;
  // kit.waterfall({ top: [x, y, z], width, height, out, color }) → a curtain of streaked, foaming water from the lip `top` down `height`
  function waterfall(o = {}) {
    const [x, y, z] = o.top || [0, 8, 0], w = o.width ?? 2.4, h = o.height ?? y, out = o.out ?? 1.2;
    const geo = new THREE.PlaneGeometry(w, 1, 24, 48), P = geo.attributes.position;
    for (let i = 0; i < P.count; i++) { const t = .5 - P.getY(i), px = P.getX(i);   // t: 0 at the lip, 1 at the pool; the sheet arcs away from the cliff
      P.setXYZ(i, px * (1 + t * .35), -t * h, out * Math.sqrt(t) + Math.cos(px / w * 3.1) * .18); }
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide,
      uniforms: { uTime: U.uTime, uSky: U.uSky, uSunColor: U.uSunColor, uDiff: U.uDiff, uAmb: U.uAmb, uCol: { value: new THREE.Color(o.color || '#8fc4d8') } },
      vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `uniform float uTime, uDiff, uAmb; uniform vec3 uSky, uSunColor, uCol; varying vec2 vUv; ${WATER_NOISE}
        void main(){ float fall = 1. - vUv.y, speed = uTime*(1.6 + fall);
          float x = vUv.x + (vn(vec2(vUv.y*5. + speed*.6, vUv.x*3.)) - .5)*.07*(.3 + fall);      // strands wander as they fall
          float s = vn(vec2(x*17., vUv.y*.9 + speed*.45))*.45 + vn(vec2(x*43., vUv.y*1.8 + speed*.9))*.35 + vn(vec2(x*95., vUv.y*5. + speed*1.6))*.2;
          float foam = smoothstep(.46, .72, s + fall*fall*.22) + smoothstep(.8, 1., fall)*.9 + smoothstep(.07, 0., fall);
          float side = min(x, 1. - x) - (vn(vec2(vUv.y*7. + speed, vUv.x*2.))*.7 + vn(vec2(vUv.y*23. + speed*2., 4.))*.3)*.17*(.4 + fall);
          float edge = smoothstep(0., .13, side)*(.55 + .45*smoothstep(.25, .6, s + .25*(1. - fall)));
          vec3 light = uSky*(uAmb*1.6 + .12) + uSunColor*(uDiff*.55);
          vec3 c = mix(uCol*.55, vec3(1.), clamp(foam, 0., 1.))*light;
          gl_FragColor = vec4(c, clamp(.12 + s*s*.9 + foam*.6, 0., .95)*edge); }` });
    const mesh = new THREE.Mesh(geo, m); mesh.position.set(x, y, z); world.add(noCast(mesh)); mirrorHide.push(mesh); return mesh;
  }
  // kit.pool({ size: [w, d], at: [x, z], splash: [x, z], color }) → still water at street level: mirrors the scene, ripples out from the splash
  function pool(o = {}) {
    const [w, d] = o.size || [20, 16], [x, z] = o.at || [0, 0], sp = o.splash || [x, z];
    const m = new THREE.ShaderMaterial({
      uniforms: { uTime: U.uTime, uSky: U.uSky, uSunColor: U.uSunColor, uLight: U.uLight, uDiff: U.uDiff, uAmb: U.uAmb, tRefl: U.tRefl, uReflMat: U.uReflMat,
        uLampPos: U.uLampPos, uLampCol: U.uLampCol, uLampN: U.uLampN, uFogColor: U.uFogColor, uFogNear: U.uFogNear, uFogFar: U.uFogFar,
        uSplash: { value: new THREE.Vector2(...sp) }, uCol: { value: new THREE.Color(o.color || '#174a52') } },
      vertexShader: 'varying vec3 vW; varying float vD; void main(){ vec4 p = modelMatrix*vec4(position,1.); vW = p.xyz; vec4 mv = viewMatrix*p; vD = -mv.z; gl_Position = projectionMatrix*mv; }',
      fragmentShader: `uniform float uTime, uDiff, uAmb, uLampN, uFogNear, uFogFar; uniform vec3 uSky, uSunColor, uLight, uCol, uFogColor, uLampCol[8]; uniform vec4 uLampPos[8];
        uniform vec2 uSplash; uniform sampler2D tRefl; uniform mat4 uReflMat; varying vec3 vW; varying float vD; ${WATER_NOISE}
        float height(vec2 p){ float r = length(p - uSplash); return vn(p*1.3 + uTime*.35)*.6 + vn(p*3.1 - uTime*.55)*.3 + sin(r*7. - uTime*6.)*exp(-r*.55)*.35; }
        void main(){ vec2 p = vW.xz; float e = .08, h0 = height(p);
          vec3 N = normalize(vec3((h0 - height(p + vec2(e,0.)))*.9, 1., (h0 - height(p + vec2(0.,e)))*.9)), V = normalize(cameraPosition - vW);
          vec4 rp = uReflMat*vec4(vW,1.); vec3 refl = texture2D(tRefl, rp.xy/rp.w + N.xz*.06).rgb;
          float F = .12 + .88*pow(1. - max(dot(N,V),0.), 4.);
          vec3 c = mix(uCol*(uSky*(uAmb + .15) + uSunColor*uDiff*.4), refl, clamp(F, 0., .9));
          c += uSunColor*pow(max(dot(N, normalize(uLight + V)), 0.), 180.)*uDiff*1.5;
          for(int i=0;i<8;i++){ if(float(i) >= uLampN) break; vec3 L = uLampPos[i].xyz - vW; float d2 = dot(L,L);
            c += uLampCol[i]*pow(max(dot(N, normalize(normalize(L) + V)), 0.), 90.)*4./(d2 + 4.); }
          float r = length(p - uSplash), foam = smoothstep(2.2, .3, r + vn(p*4. - uTime*1.4)*1.1 - .5);
          c = mix(c, vec3(.85,.93,.97)*(uSky*(uAmb*1.6 + .15) + uSunColor*uDiff*.5), foam*.85);
          gl_FragColor = vec4(mix(c, uFogColor, smoothstep(uFogNear, uFogFar, vD)), 1.); }` });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); mesh.rotation.x = -Math.PI / 2; mesh.position.set(x, .006, z);
    world.add(noCast(mesh)); mirrorHide.push(mesh); U.uReflOn.value = 1; return mesh;       // uReflOn alone runs the mirror pass; dry ground is unchanged
  }
  // kit.undergrowth({ area: [x0, z0, x1, z1], y, density, avoid: [[x, z, r]], seed }) → dense ground cover (grass, ferns, bushes, stones) for any map
  function undergrowth(o = {}) {
    const [x0, z0, x1, z1] = o.area || [-10, -10, 10, 10], y = o.y ?? 0, d = o.density ?? 1, sd = o.seed || 7, A = Math.abs((x1 - x0) * (z1 - z0)), G = new THREE.Group();
    const at = (i, R) => { const x = x0 + R() * (x1 - x0), z = z0 + R() * (z1 - z0); return (o.avoid || []).some(([ax, az, r]) => Math.hypot(x - ax, z - az) < r) ? null : [x, y, z]; };
    [['grass', 6, [.5, 1.1]], ['fern', .6, [.5, 1.1]], ['bush', .45, [.45, 1]]].forEach(([kind, per, scale], k) => G.add(foliage({ kind, count: Math.min(4000, Math.round(A * per * d)), at, scale, seed: sd + k })));
    const R = seeded(sd + 9), stones = [...Array(4)].map((_, i) => rock({ size: [.4, .24, .34], seed: sd + i, detail: 4, mat: mat('#8f8b82', pbrProc('rock'), { triplanar: true, uvScale: .8 }) }));
    for (let i = 0; i < Math.round(A * .25 * d); i++) { const p = at(i, R); if (!p) continue; const s = .3 + R(), m = stones[i % 4].clone(); m.position.set(p[0], p[1] + .05 * s, p[2]); m.rotation.y = R() * 6.283; m.scale.setScalar(s); G.add(m); }
    world.add(G); return G;
  }
  // ---------------- air: depth-aware atmosphere (opt-in) — beams, dust, mist and smoke, fireflies, halos ----------------
  // Drawn after the scene into their own buffer (layer 3), where they can read scene depth and fade softly into surfaces.
  // Everything is a pure function of U.uTime. Colours are premultiplied: alpha 0 = pure light, alpha > 0 = covers what is behind.
  const AIR_LAYER = 3, AIR = { depth: { value: null }, res: { value: new THREE.Vector2(1, 1) } };
  const airNoise = `float an(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f);
      float a = fract(sin(dot(i, vec2(127.1,311.7)))*43758.5), b = fract(sin(dot(i+vec2(1,0), vec2(127.1,311.7)))*43758.5),
            c = fract(sin(dot(i+vec2(0,1), vec2(127.1,311.7)))*43758.5), d = fract(sin(dot(i+vec2(1,1), vec2(127.1,311.7)))*43758.5);
      return mix(mix(a,b,f.x), mix(c,d,f.x), f.y); }`;
  const airDepth = `uniform sampler2D tDepth; uniform vec2 uRes; varying float vZ;
    float soft(float dist){ float d = texture2D(tDepth, gl_FragCoord.xy/uRes).r; float n = .05, f = 260.; float z = 2.*n*f/(f + n - (d*2. - 1.)*(f - n)); return clamp((z - vZ)/dist, 0., 1.); }`;
  const airMat = (vs, fs, uniforms) => new THREE.ShaderMaterial({ vertexShader: 'uniform vec2 uRes;\n' + vs, fragmentShader: fs, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: { tDepth: AIR.depth, uRes: AIR.res, uTime: U.uTime, ...uniforms } });
  const airAdd = (obj, G) => { obj.frustumCulled = false; obj.layers.set(AIR_LAYER); G.add(obj); return obj; };
  function airPoints(G, n, fill, mat) {                      // fill(i) → { p, v, size, life, seed }
    const P = [], V = [], A = [];
    for (let i = 0; i < n; i++) { const q = fill(i); P.push(...q.p); V.push(...(q.v || [0, 0, 0])); A.push(q.size, q.life || 1, q.seed); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('aVel', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('aInfo', new THREE.Float32BufferAttribute(A, 3));
    return airAdd(new THREE.Points(g, mat), G);
  }
  // kit.air.beams({ from, to, color, count, spread, width, strength, seed }) → soft-edged, slowly breathing shafts of light
  function beams(o = {}) {
    const from = new THREE.Vector3(...(o.from || [-10, 18, -6])), to = new THREE.Vector3(...(o.to || [0, 0, 0])), R = seeded(o.seed || 17), G = new THREE.Group();
    const spread = o.spread ?? 5, n = o.count ?? 6, col = new THREE.Color(o.color || '#ffe7b0'); G.userData.beams = []; G.userData.color = col;
    for (let i = 0; i < n; i++) {
      const aim = to.clone().add(new THREE.Vector3((i / Math.max(1, n - 1) - .5) * spread * 2 + (R() - .5), 0, (R() - .5) * spread));
      const axis = aim.clone().sub(from), len = axis.length(); axis.normalize(); const w = (o.width ?? 1.1) * (.5 + R());
      G.userData.beams.push({ from: from.clone(), axis, len, w });
      const geo = new THREE.PlaneGeometry(1, 1, 1, 24);
      airAdd(new THREE.Mesh(geo, airMat(`uniform vec3 uFrom, uAxis; uniform float uLen, uW; varying vec2 vQ; varying float vZ;
          void main(){ float t = .5 - position.y; vec3 c = uFrom + uAxis*uLen*t; vec3 side = normalize(cross(uAxis, cameraPosition - c));
            vec3 w = c + side*position.x*uW*(.6 + t*2.2); vQ = vec2(position.x*2., t); vec4 mv = viewMatrix*vec4(w,1.); vZ = -mv.z; gl_Position = projectionMatrix*mv; }`,
        `uniform float uTime, uK, uSeed; uniform vec3 uCol; varying vec2 vQ; ${airNoise} ${airDepth}
          void main(){ float edge = exp(-vQ.x*vQ.x*4.5) - exp(-4.5); float along = smoothstep(.04, .4, vQ.y)*(1. - smoothstep(.8, 1., vQ.y));
            float streak = .55 + .9*an(vec2(vQ.x*5. + uSeed + uTime*.12, uTime*.07 + uSeed)) ;
            float a = max(edge, 0.)*along*streak*uK*soft(2.5)*smoothstep(1., 6., vZ); gl_FragColor = vec4(uCol*a, 0.); }`,
        { uFrom: { value: from.clone() }, uAxis: { value: axis }, uLen: { value: len }, uW: { value: w }, uCol: { value: col }, uK: { value: (o.strength ?? .22) * (.6 + R() * .8) }, uSeed: { value: R() * 40 } })), G);
    }
    world.add(G); return G;
  }
  // kit.air.motes({ beams, count, size, strength }) → fine dust drifting inside those beams, in the beam's colour
  function motes(o = {}) {
    const src = o.beams.userData, R = seeded(o.seed || 53), G = new THREE.Group(), s = o.size ?? .028;
    airPoints(G, o.count ?? 420, i => { const b = src.beams[i % src.beams.length], t = .35 + R() * .62, off = (R() + R() + R() - 1.5) * b.w * (.6 + t * 2.2) * .3;
      const side = new THREE.Vector3(0, 0, 1).cross(b.axis).normalize(), p = b.from.clone().addScaledVector(b.axis, b.len * t).addScaledVector(side, off);
      p.z += (R() - .5) * 1.2; return { p: p.toArray(), v: [R() - .5, R() - .5, R() - .5], size: s * (.5 + R() * R() * 1.6), seed: R() }; },
      airMat(`attribute vec3 aVel, aInfo; uniform float uTime; varying float vSeed, vZ;
          void main(){ vSeed = aInfo.z; float k = uTime*.22 + vSeed*31.;
            vec3 w = position + vec3(sin(k + aVel.x*9.), sin(k*.7 + aVel.y*9.), cos(k*.9 + aVel.z*9.))*.3 + aVel*.05*uTime;
            vec4 mv = viewMatrix*vec4(w,1.); vZ = -mv.z; gl_Position = projectionMatrix*mv; gl_PointSize = max(1.5, aInfo.x*projectionMatrix[1][1]*uRes.y*.5/vZ); }`,
        `uniform float uTime, uK; uniform vec3 uCol; uniform vec2 dummy; varying float vSeed; ${airDepth}
          void main(){ vec2 q = gl_PointCoord - .5; float d = dot(q,q)*4.; float a = max(0., 1. - d)*(.45 + .55*sin(uTime*(.8 + vSeed) + vSeed*40.)*.5 + .275)*uK*soft(.6); gl_FragColor = vec4(uCol*a, 0.); }`,
        { uCol: { value: src.color }, uK: { value: o.strength ?? .8 } }));
    world.add(G); return G;
  }
  // kit.air.puffs({ at, radius, count, rise, drift, size, grow, alpha, life, color }) → mist, spray or smoke lit by sun, sky and lamps
  function puffs(o = {}) {
    const R = seeded(o.seed || 29), G = new THREE.Group(), at = o.at || [0, 0, 0], r = o.radius ?? 1.6, size = o.size ?? 1.2, life = o.life ?? 3.2, rr2 = (a, b) => a + (b - a) * R();
    airPoints(G, o.count ?? 60, i => ({ p: [at[0] + rr2(-r, r), at[1] + rr2(0, .25), at[2] + rr2(-r, r) * .4], v: [rr2(-.2, .2) + (o.drift ?? 0), (o.rise ?? .6) * rr2(.5, 1.2), rr2(0, .25)],
        size: size * rr2(.6, 1.2), life: life * rr2(.75, 1.25), seed: R() }),
      airMat(`attribute vec3 aVel, aInfo; uniform float uTime, uGrow, uAlpha; uniform vec4 uLampPos[8]; uniform vec3 uLampCol[8]; uniform float uLampN; varying float vSeed, vZ, vA; varying vec3 vLamp;
          void main(){ vSeed = aInfo.z; float age = fract(uTime/aInfo.y + vSeed), t = age*aInfo.y; vec3 w = position + aVel*t + vec3(sin(t*1.3 + vSeed*20.), 0., 0.)*.12*age;
            vLamp = vec3(0.); for(int i=0;i<8;i++){ if(float(i) >= uLampN) break; vec3 L = uLampPos[i].xyz - w; vLamp += uLampCol[i]/(dot(L,L) + 3.)*.18; }
            vA = uAlpha*smoothstep(0., .2, age)*(1. - smoothstep(.45, 1., age)); vec4 mv = viewMatrix*vec4(w,1.); vZ = -mv.z; gl_Position = projectionMatrix*mv;
            gl_PointSize = min(512., aInfo.x*(1. + uGrow*age)*projectionMatrix[1][1]*uRes.y*.5/vZ); }`,
        `uniform float uTime, uDiff, uAmb; uniform vec3 uCol, uSky, uSunColor; varying float vSeed, vA; varying vec3 vLamp; ${airNoise} ${airDepth}
          void main(){ vec2 q = gl_PointCoord - .5; float n = an(q*5. + vSeed*30. + vec2(0., uTime*.35))*.65 + an(q*11. - vSeed*17.)*.35;
            float a = smoothstep(.5, .08, length(q) + (n - .5)*.28)*(.45 + n)*vA*soft(1.2);
            vec3 light = uSky*(uAmb*1.5 + .1) + uSunColor*uDiff*(.35 + .5*(.5 - q.y)) + vLamp; gl_FragColor = vec4(uCol*light*a, a); }`,
        { uGrow: { value: o.grow ?? 1.4 }, uAlpha: { value: o.alpha ?? .22 }, uCol: { value: new THREE.Color(o.color || '#dcecf5') }, uSky: U.uSky, uSunColor: U.uSunColor, uDiff: U.uDiff, uAmb: U.uAmb,
          uLampPos: U.uLampPos, uLampCol: U.uLampCol, uLampN: U.uLampN }));
    world.add(G); return G;
  }
  // kit.air.fireflies({ at, radius, height, count, color }) → slow wandering points with a halo, blinking softly
  function fireflies(o = {}) {
    const R = seeded(o.seed || 61), G = new THREE.Group(), at = o.at || [0, 0, 0], r = o.radius ?? 3;
    airPoints(G, o.count ?? 18, () => ({ p: [at[0] + (R() - .5) * 2 * r, at[1] + .2 + R() * (o.height ?? 2), at[2] + (R() - .5) * r], v: [R(), R(), R()], size: .22 + R() * .14, seed: R() }),
      airMat(`attribute vec3 aVel, aInfo; uniform float uTime; varying float vB, vZ;
          void main(){ float s = aInfo.z, k = uTime*(.35 + s*.3) + s*40.;
            vec3 w = position + vec3(sin(k + aVel.x*9.) + .4*sin(k*2.3), .6*sin(k*1.4 + aVel.y*9.), cos(k*.8 + aVel.z*9.))*.45;
            vB = smoothstep(-.4, .7, sin(uTime*(1.1 + s*1.5) + s*60.)); vec4 mv = viewMatrix*vec4(w,1.); vZ = -mv.z; gl_Position = projectionMatrix*mv;
            gl_PointSize = max(3., aInfo.x*projectionMatrix[1][1]*uRes.y*.5/vZ); }`,
        `uniform vec3 uCol; varying float vB; ${airDepth}
          void main(){ float d = length(gl_PointCoord - .5)*2.; float a = (smoothstep(.22, .04, d)*1.6 + exp(-d*d*5.)*.45*step(d, 1.))*(.15 + .85*vB)*soft(.4); gl_FragColor = vec4(uCol*a, 0.); }`,
        { uCol: { value: new THREE.Color(o.color || '#d8ff7a') } }));
    world.add(G); return G;
  }
  // kit.air.halo({ at, radius, color, strength }) → the glow around a lamp, window or moon
  function halo(o = {}) {
    const G = new THREE.Group();
    airPoints(G, 1, () => ({ p: o.at || [0, 0, 0], size: (o.radius ?? 1) * 2, seed: 0 }),
      airMat(`attribute vec3 aInfo; varying float vZ; void main(){ vec4 mv = viewMatrix*vec4(position,1.); vZ = -mv.z - aInfo.x*.35; gl_Position = projectionMatrix*mv; gl_PointSize = min(512., aInfo.x*projectionMatrix[1][1]*uRes.y*.5/-mv.z); }`,
        `uniform vec3 uCol; uniform float uK; ${airDepth} void main(){ float d = length(gl_PointCoord - .5)*2.; float a = max(0., exp(-d*d*4.) - exp(-4.))*uK*soft(.8); gl_FragColor = vec4(uCol*a, 0.); }`,
        { uCol: { value: new THREE.Color(o.color || '#ffb45a') }, uK: { value: o.strength ?? .5 } }));
    world.add(G); return G;
  }
  // ---------------- cine grade (opt-in): wide multi-scale bloom, filmic curve, split tone, vignette, grain — kit.grade({ … }) · kit.grade(null) ----------------
  let gradeOpt = null, gradeRT = null, airRT = null; const mips = [];
  const quad = (fs, uniforms) => { const m = new THREE.ShaderMaterial({ uniforms, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy,0.,1.); }', fragmentShader: fs });
    const sc = new THREE.Scene(); sc.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m)); return { sc, m, u: m.uniforms }; };
  const downQ = quad(`uniform sampler2D tSrc; uniform vec2 uPx; uniform float uThr; varying vec2 vUv;
      void main(){ vec3 c = vec3(0.); for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){ vec3 s = texture2D(tSrc, vUv + vec2(float(i),float(j))*uPx*1.5).rgb;
          if(uThr > 0.) s *= smoothstep(uThr, uThr + .25, max(s.r, max(s.g*.95, s.b*.7))); c += s*(i == 0 ? 2. : 1.)*(j == 0 ? 2. : 1.); }
        gl_FragColor = vec4(c/16., 1.); }`, { tSrc: { value: null }, uPx: { value: new THREE.Vector2() }, uThr: { value: 0 } });
  const gradeQ = quad(`uniform sampler2D tSrc, t0, t1, t2, t3; uniform float uBloom, uExposure, uContrast, uSat, uVig, uGrain, uTime; uniform vec3 uSh, uHi; varying vec2 vUv;
      void main(){ vec3 c = texture2D(tSrc, vUv).rgb;
        c += (texture2D(t0, vUv).rgb*.35 + texture2D(t1, vUv).rgb*.55 + texture2D(t2, vUv).rgb*.75 + texture2D(t3, vUv).rgb*.9)*uBloom;
        c *= uExposure; c = mix(c, (c*(2.51*c + .03))/(c*(2.43*c + .59) + .14), .55);
        float l = dot(c, vec3(.299,.587,.114)); c *= mix(uSh, uHi, smoothstep(.08, .7, l));
        c = mix(vec3(dot(c, vec3(.299,.587,.114))), c, uSat); c = (c - .42)*uContrast + .42;
        c *= 1. - uVig*smoothstep(.35, .95, length((vUv - .5)*vec2(.9, 1.1))*1.15);
        c += (fract(sin(dot(gl_FragCoord.xy + uTime*61., vec2(12.9898,78.233)))*43758.5453) - .5)*uGrain;
        gl_FragColor = vec4(c, 1.); }`,
    { tSrc: { value: null }, t0: { value: null }, t1: { value: null }, t2: { value: null }, t3: { value: null }, uBloom: { value: .8 }, uExposure: { value: 1 }, uContrast: { value: 1.08 },
      uSat: { value: 1.08 }, uVig: { value: .35 }, uGrain: { value: .02 }, uTime: { value: 0 }, uSh: { value: new THREE.Vector3(1, 1, 1) }, uHi: { value: new THREE.Vector3(1, 1, 1) } });
  function grade(o) {
    gradeOpt = o || null; if (!o) return;
    const u = gradeQ.u; u.uBloom.value = o.bloom ?? .8; u.uExposure.value = o.exposure ?? 1; u.uContrast.value = o.contrast ?? 1.08; u.uSat.value = o.sat ?? 1.08;
    u.uVig.value = o.vignette ?? .35; u.uGrain.value = o.grain ?? .02; u.uSh.value.set(...(o.shadows || [1, 1, 1])); u.uHi.value.set(...(o.highlights || [1, 1, 1]));
    downQ.thr = o.threshold ?? .62;
  }
  const HALF = { depthBuffer: false, type: THREE.HalfFloatType };
  function airPass() {                                       // atmosphere over the lit scene, in place in rt's colour (read through airRT)
    let any = false; world.traverseVisible(o => { if (!any && (o.isPoints || o.isMesh) && o.layers.isEnabled(AIR_LAYER)) any = true; });
    if (!any) return false;
    if (!airRT) airRT = new THREE.WebGLRenderTarget(1, 1, HALF);
    if (airRT.width !== rt.width || airRT.height !== rt.height) airRT.setSize(rt.width, rt.height);
    AIR.res.value.set(rt.width, rt.height); AIR.depth.value = rt.depthTexture;
    const bg = scene.background, a = renderer.getClearAlpha(); renderer.getClearColor(_clr); scene.background = null;
    renderer.setRenderTarget(airRT); renderer.setClearColor(0x000000, 0); renderer.clear(true, false, false);
    camera.layers.set(AIR_LAYER); renderer.render(scene, camera); camera.layers.set(0); camera.layers.enable(1);
    scene.background = bg; renderer.setClearColor(_clr, a); AIR.depth.value = null; return true;
  }
  function gradePass(out, time) {
    let w = gradeRT.width, h = gradeRT.height, src = gradeRT;
    for (let i = 0; i < 4; i++) {
      w = Math.max(1, w >> 1); h = Math.max(1, h >> 1);
      if (!mips[i]) mips[i] = new THREE.WebGLRenderTarget(w, h, HALF);
      if (mips[i].width !== w || mips[i].height !== h) mips[i].setSize(w, h);
      downQ.u.tSrc.value = src.texture; downQ.u.uPx.value.set(1 / src.width, 1 / src.height); downQ.u.uThr.value = i ? 0 : downQ.thr;
      renderer.setRenderTarget(mips[i]); renderer.render(downQ.sc, postCam); src = mips[i];
      gradeQ.u['t' + i].value = src.texture;
    }
    gradeQ.u.tSrc.value = gradeRT.texture; gradeQ.u.uTime.value = time % 10; renderer.setRenderTarget(out); renderer.render(gradeQ.sc, postCam);
  }
  // kit.shade({ at: [x, y, z], size: [w, h], flat, strength }) → soft ambient occlusion where surfaces meet (under eaves, stones, plants)
  function shade(o = {}) {
    const [w, h] = o.size || [1, 1], m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uK: { value: o.strength ?? .5 } },
      vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: o.flat ? 'uniform float uK; varying vec2 vUv; void main(){ float d = length(vUv - .5)*2.; gl_FragColor = vec4(0.,0.,0., uK*max(0., 1. - d*d)); }'
        : 'uniform float uK; varying vec2 vUv; void main(){ gl_FragColor = vec4(0.,0.,0., uK*pow(vUv.y, 1.6)*smoothstep(0., .06, min(vUv.x, 1. - vUv.x))); }' });
    const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); if (o.flat) q.rotation.x = -Math.PI / 2; q.position.set(...(o.at || [0, 0, 0])); q.renderOrder = 1; world.add(noCast(q)); return q;
  }
  const air = { beams, motes, puffs, fireflies, halo };

  const motion = createVibeMotion(camera, state);
  // ================= realism kit (opt-in): clear water with refraction and caustics · bounce light · thin translucent leaves and petals · blown petals =================
  // Nothing here runs unless a page calls it. Everything is a pure function of time, so frames repeat exactly in parallel renders.

  // ---- clear water: see the bed, stones and fish through the surface, bent by the waves, with sunlight focused on whatever lies below ----
  // One wave field drives the surface normal, the refraction and the caustics, so they always agree. It repeats every WAVE_TILE metres.
  const WAVE_TILE = 5, WAVES = (() => { const R = seeded(77), w = [];
    for (let i = 0; i < 18; i++) { const k = 3 + 15 * Math.pow(i / 17, 1.1), a = .5 + (R() - .5) * 6.283; let x = Math.round(Math.cos(a) * k), z = Math.round(Math.sin(a) * k); if (!x && !z) x = 2;
      const len = Math.hypot(x, z), kk = len * 2 * Math.PI / WAVE_TILE; w.push({ x: x * 2 * Math.PI / WAVE_TILE, z: z * 2 * Math.PI / WAVE_TILE, om: Math.sqrt(9.8 * kk), ph: R() * 6.283, s: 1 / Math.pow(len, .2) }); }   // s = slope amplitude
    const rms = Math.sqrt(w.reduce((m, q) => m + q.s * q.s / 2, 0)); w.forEach(q => q.s /= rms); return w; })();
  const f4 = v => v.toFixed(5), WAVE_GLSL = `vec2 waveSlope(vec2 p, float t){ vec2 g = vec2(0.); float c;   // surface slope (dh/dx, dh/dz), rms 1
      ${WAVES.map(w => `c = cos(${f4(w.x)}*p.x + ${f4(w.z)}*p.y - ${f4(w.om)}*t + ${f4(w.ph)}); g += c*vec2(${f4(w.x / Math.hypot(w.x, w.z) * w.s)}, ${f4(w.z / Math.hypot(w.x, w.z) * w.s)});`).join('\n      ')}
      return g; }`;
  const ponds = []; let refrRT = null, causRT = null, causScene = null, causU = null;
  // kit.clearWater({ size: [w, d], at: [x, z], depth, color, clarity, waves, caustics, focus, round, bed, bank, seed }) → clear pond at street level (y = 0)
  //   The set must leave the ground open there; bed: false if the page models its own bottom, bank: metres of shore built around it (0 = none).
  //   clarity ≈ how many metres you can see · waves 0..1 calm to choppy · caustics 0..1.5 · focus: sharpness of the light net
  function clearWater(o = {}) {
    const [w, d] = o.size || [8, 6], [x, z] = o.at || [0, 0], depth = o.depth ?? .7, col = new THREE.Color(o.color || '#2f7f78'), clarity = o.clarity ?? 2.6, slope = .02 + .1 * (o.waves ?? .4), sd = o.seed || 5;
    const G = new THREE.Group(); world.add(G);
    // shape: 1 at the shoreline, 0 in the middle, > 1 on land; wobbled so the shore is never an oval
    const shore = (px, pz) => { const a = Math.atan2(pz / d, px / w), r = Math.pow(Math.pow(Math.abs(px / w * 2), 2.4) + Math.pow(Math.abs(pz / d * 2), 2.4), 1 / 2.4); return o.round ? r : r * (1 + .1 * Math.sin(a * 3 + sd) + .06 * Math.sin(a * 5 + sd * 2.3)); };
    const lie = (px, pz) => { const r = shore(px, pz), n = noise3(px * 1.1 + sd, 3, pz * 1.1) - .5, n2 = noise3(px * 4 + sd, 9, pz * 4) - .5;   // height of bed and bank
      const k = r < 1 ? -depth * (1 - r * r * r) : Math.min(.16, (r - 1) * .7); return k + n * .14 * Math.min(1, Math.abs(r - 1) * 5 + .15) + n2 * .035; };
    const smooth = v => { v = Math.min(1, Math.max(0, v)); return v * v * (3 - 2 * v); }, turf = (px, pz) => .1 * smooth((shore(px, pz) - 1 + (noise3(px * 2.3, 5, pz * 2.3 + sd) - .5) * .16) / .13) - .07;   // the turf starts under the bed's rim and climbs over it, so the edge is ragged
    const terrain = (x0, z0, x1, z1, step, keep, m, lift) => { const nx = Math.ceil((x1 - x0) / step), nz = Math.ceil((z1 - z0) / step), P = [], I = [], UV = [];
      for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { const px = x0 + (x1 - x0) * i / nx, pz = z0 + (z1 - z0) * j / nz; P.push(px, lie(px, pz) + (lift ? lift(px, pz) : 0), pz); UV.push(px, pz); }
      for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, e = c + 1; if (keep(P[a * 3], P[a * 3 + 2])) I.push(a, c, b, b, c, e); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2)); g.setIndex(I); g.computeVertexNormals();
      const mesh = new THREE.Mesh(g, m); mesh.position.set(x, 0, z); G.add(mesh); return mesh; };
    if (o.bed !== false) {
      const rk = pbrProc('sand'), R = seeded(sd + 2), b = Math.max(0, o.bank ?? 3), hw = w * .62, hd = d * .62;
      terrain(-hw, -hd, hw, hd, .12, (px, pz) => shore(px, pz) < 1.16, o.bedMat || mat('#c8b690', pbrProc('sand'), { triplanar: true, uvScale: .5, damp: .25 }));
      if (b) terrain(-w / 2 - b, -d / 2 - b, w / 2 + b, d / 2 + b, .2, (px, pz) => shore(px, pz) > .96, o.bankMat || mat(new THREE.Color(1.15, .8, 1.35), pbrProc('moss'), { triplanar: true, uvScale: .45 }), turf);
      const n = Math.round(w * d * (o.pebbles ?? 9)), kinds = [0, 1, 2].map(i => rock({ size: [.2, .11, .16], seed: sd + 60 + i, detail: 5, rough: .16, round: .9 }).geometry), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color();
      kinds.forEach((g, k) => { const list = []; for (let i = 0; i < n / 3; i++) { const px = (R() - .5) * w * 1.1, pz = (R() - .5) * d * 1.1, s = .35 + Math.pow(R(), 3) * 2.2, r = shore(px, pz); if (r < 1.12) list.push([px, lie(px, pz) + .02 * s, pz, s, R() * 6.283, R()]); }
        const im = new THREE.InstancedMesh(g, mat('#ffffff', rk, { triplanar: true, uvScale: 1.1, damp: .25 }), list.length);
        list.forEach(([px, py, pz, s, a, t], i) => { im.setMatrixAt(i, m4.compose(new THREE.Vector3(px, py, pz), q.setFromEuler(e.set((t - .5) * .5, a, 0)), new THREE.Vector3(s, s, s))); im.setColorAt(i, c.set(['#b9ab92', '#8d8a84', '#cfc6b4', '#7a6a58', '#a5795c'][Math.floor(t * 4.99)])); });
        im.position.set(x, 0, z); im.frustumCulled = false; G.add(im); });
    }
    if (!refrRT) { refrRT = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthTexture: new THREE.DepthTexture(4, 4), depthBuffer: true, samples: 4 }); refrRT.scissorTest = true; }
    const abs = [1 - col.r * .8, 1 - col.g * .8, 1 - col.b * .8].map(v => Math.pow(v, 1.6) * 2.4 / clarity);   // the colour that is missing from the tint is absorbed first
    const m = new THREE.ShaderMaterial({
      uniforms: { uTime: U.uTime, uSky: U.uSky, uSunColor: U.uSunColor, uLight: U.uLight, uDiff: U.uDiff, uAmb: U.uAmb, uKey: U.uKey, uFill: U.uFill, tRefl: U.tRefl, uReflMat: U.uReflMat,
        uLampPos: U.uLampPos, uLampCol: U.uLampCol, uLampN: U.uLampN, uFogColor: U.uFogColor, uFogNear: U.uFogNear, uFogFar: U.uFogFar,
        tUnder: { value: null }, tUnderZ: { value: null }, uPx: { value: new THREE.Vector2(1, 1) }, uVP: { value: new THREE.Matrix4() }, uIVP: { value: new THREE.Matrix4() },
        uSlope: { value: slope }, uAbs: { value: new THREE.Vector3(...abs) }, uCol: { value: col }, uBend: { value: o.refraction === false ? 0 : 1 } },
      vertexShader: 'varying vec3 vW; varying float vD; void main(){ vec4 p = modelMatrix*vec4(position,1.); vW = p.xyz; vec4 mv = viewMatrix*p; vD = -mv.z; gl_Position = projectionMatrix*mv; }',
      fragmentShader: `uniform float uTime, uDiff, uAmb, uKey, uFill, uLampN, uFogNear, uFogFar, uSlope, uBend; uniform vec3 uSky, uSunColor, uLight, uCol, uAbs, uFogColor, uLampCol[8]; uniform vec4 uLampPos[8];
        uniform sampler2D tRefl, tUnder, tUnderZ; uniform mat4 uReflMat, uVP, uIVP; uniform vec2 uPx; varying vec3 vW; varying float vD; ${WAVE_GLSL}
        vec3 seen(vec2 uv){ vec4 p = uIVP*vec4(uv*2. - 1., texture2D(tUnderZ, uv).r*2. - 1., 1.); return p.xyz/p.w; }   // world position of what the no-water picture shows there
        void main(){ vec2 uv0 = gl_FragCoord.xy/uPx, uv = uv0; vec3 V = normalize(cameraPosition - vW);
          vec2 g = waveSlope(vW.xz, uTime)*uSlope*mix(1., .35, smoothstep(6., 40., vD)); vec3 N = normalize(vec3(-g.x, 1., -g.y)), R = refract(-V, N, 1./1.33);
          float d0 = max(vW.y - seen(uv0).y, 0.), dep = d0;
          if(uBend > .5) for(int i=0;i<3;i++){ vec4 q = uVP*vec4(vW + R*(dep/max(-R.y, .25)), 1.); vec2 u = q.xy/q.w*.5 + .5; float y = seen(clamp(u, .002, .998)).y;   // follow the bent ray to the bottom, then look there
            if(y > vW.y - .004) break; uv = clamp(u, .002, .998); dep = vW.y - y; }
          else dep = d0;
          vec3 T = exp(-uAbs*(dep/max(-R.y, .25) + dep/max(uLight.y, .35)*.6));                                  // light lost on the way down and back up
          vec3 body = texture2D(tUnder, uv).rgb*T + uCol*uCol*(uSky*uAmb*uFill*.8 + uSunColor*uDiff*uKey*.35)*(1. - T);
          vec4 rp = uReflMat*vec4(vW, 1.); vec3 refl = texture2D(tRefl, rp.xy/rp.w - g*vec2(.55, .9)*.35).rgb;
          float F = .02 + .98*pow(1. - max(dot(N, V), 0.), 5.); vec3 c = mix(body, refl, clamp(F, 0., 1.));
          vec2 fg = (waveSlope(vW.zx*3.7 + 1.3, uTime*1.6) + waveSlope(vW.xz*9.1, uTime*2.3)*.8)*uSlope*.55; vec3 Ng = normalize(N + vec3(-fg.x, 0., -fg.y));   // fine ripples break the sun into small sparks
          c += uSunColor*pow(max(dot(Ng, normalize(uLight + V)), 0.), 2600.)*uDiff*uKey*9.;
          for(int i=0;i<8;i++){ if(float(i) >= uLampN) break; vec3 L = uLampPos[i].xyz - vW; float d2 = dot(L, L); c += uLampCol[i]*pow(max(dot(N, normalize(normalize(L) + V)), 0.), 240.)*3./(d2 + 4.); }
          c = mix(texture2D(tUnder, uv0).rgb, c, smoothstep(.0, .035, d0));                                       // the last centimetres at the shore melt into wet ground
          gl_FragColor = vec4(mix(c, uFogColor, smoothstep(uFogNear, uFogFar, vD)), 1.); }` });
    const top = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.14, d * 1.14), m); top.rotation.x = -Math.PI / 2; top.position.set(x, .006, z); G.add(noCast(top)); mirrorHide.push(top); ponds.push(top); U.uReflOn.value = 1;
    G.userData = { top, heightAt: (wx, wz) => lie(wx - x, wz - z), isWater: (wx, wz) => shore(wx - x, wz - z) < .97 };
    const k = o.caustics ?? 1;
    if (k > 0) {
      if (!causRT) {                                         // light falling through the waves: a fine sheet of rays, each bent by the slope it meets, landing on a flat target; where rays crowd it gets bright
        causRT = new THREE.WebGLRenderTarget(512, 512, { type: THREE.HalfFloatType, depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: maxAniso });
        causU = { uTime: U.uTime, uThrow: { value: 0 } }; causScene = new THREE.Scene();
        const sheet = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.4, 260, 260), new THREE.ShaderMaterial({ uniforms: causU, depthTest: false, depthWrite: false, transparent: true, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
          vertexShader: `uniform float uTime, uThrow; varying vec2 vFrom; ${WAVE_GLSL} void main(){ vFrom = position.xy + .5; vec2 to = vFrom - waveSlope(vFrom*${f4(WAVE_TILE)}, uTime)*uThrow/${f4(WAVE_TILE)}; gl_Position = vec4(to*2. - 1., 0., 1.); }`,
          fragmentShader: 'varying vec2 vFrom; void main(){ vec2 a = dFdx(vFrom), b = dFdy(vFrom); float k = abs(a.x*b.y - a.y*b.x)*262144.; gl_FragColor = vec4(vec3(min(k, 9.)), 1.); }' }));
        sheet.frustumCulled = false; causScene.add(sheet); }
      causU.uThrow.value = slope * (o.focus ?? 1) * 1.45; U.uCausK.value = k; U.uPond.value.set(x - w * .57, z - d * .57, x + w * .57, z + d * .57);
    }
    return G;
  }
  function clearRealism() { ponds.length = 0; U.uCausK.value = 0; giVol = null; U.uGiOn.value = 0; }   // a new set starts without water, light net or probes
  const _pb = new THREE.Vector3(), _pvp = new THREE.Matrix4();
  function clearWaterPass() {                                 // light net first, then the scene without its water (only the part of the frame the water covers)
    const on = ponds.filter(p => { let o = p; while (o) { if (!o.visible) return false; if (o === world) return true; o = o.parent; } return false; }); if (!on.length) return;
    camera.updateMatrixWorld(); _pvp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); const fr = new THREE.Frustum().setFromProjectionMatrix(_pvp); if (!on.some(p => fr.intersectsObject(p))) return;
    if (U.uCausK.value > 0) { const bg = _clr.clone(); renderer.getClearColor(bg); const a = renderer.getClearAlpha(); renderer.setRenderTarget(causRT); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(causScene, postCam); renderer.setClearColor(bg, a); U.tCaus.value = causRT.texture; }
    const W = rt.width, H = rt.height; if (refrRT.width !== W || refrRT.height !== H) refrRT.setSize(W, H);
    let x0 = 1, y0 = 1, x1 = -1, y1 = -1;
    on.forEach(p => { p.updateWorldMatrix(true, false); const s = p.geometry.parameters; for (let i = 0; i <= 8; i++) for (let j = 0; j <= 8; j++) { _pb.set((i / 8 - .5) * s.width, (j / 8 - .5) * s.height, 0).applyMatrix4(p.matrixWorld);
      const q = new THREE.Vector4(_pb.x, _pb.y, _pb.z, 1).applyMatrix4(_pvp); if (q.w < .05) { x0 = y0 = -1; x1 = y1 = 1; return; } x0 = Math.min(x0, q.x / q.w); x1 = Math.max(x1, q.x / q.w); y0 = Math.min(y0, q.y / q.w); y1 = Math.max(y1, q.y / q.w); } });
    const c = v => Math.min(1, Math.max(-1, v)), px = Math.floor((c(x0 - .04) * .5 + .5) * W), py = Math.floor((c(y0 - .04) * .5 + .5) * H), pw = Math.ceil((c(x1 + .04) * .5 + .5) * W) - px, ph = Math.ceil((c(y1 + .04) * .5 + .5) * H) - py;
    if (pw > 0 && ph > 0) { refrRT.scissor.set(px, py, pw, ph); on.forEach(p => p.visible = false); renderer.setRenderTarget(refrRT); renderer.clear(); renderer.render(scene, camera); on.forEach(p => p.visible = true); }
    on.forEach(p => { const u = p.material.uniforms; u.tUnder.value = refrRT.texture; u.tUnderZ.value = refrRT.depthTexture; u.uPx.value.set(W, H); u.uVP.value.copy(_pvp); u.uIVP.value.copy(_pvp).invert(); });
  }

  // ---- bounce light: a grid of light probes, path-traced on the CPU once (no graphics card needed), read by every kit material ----
  // Colour from sunlit things tints what is near them, and places the sky can't reach go dark. The set is baked; moving things receive the light but don't throw any.
  // kit.gi({ min: [x, y, z], max: [x, y, z], step, rays, bounces, strength, saturation }) → { bake(key) } · kit.gi(false)
  //   call it after the set, lamps and style are in place. Light changed (day → night)? G.bake('night') bakes once per key and switches back for free.
  let giVol = null;
  function meanColor(t) {                                      // average colour of a texture, linear
    if (!t || !t.image) return [1, 1, 1]; if (t.userData.mean) return t.userData.mean; let d = null; const im = t.image, lin = v => { v /= 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); };
    try { if (im.data) d = im.data; else { const c = document.createElement('canvas'); c.width = c.height = 16; const g = c.getContext('2d'); g.drawImage(im, 0, 0, 16, 16); d = g.getImageData(0, 0, 16, 16).data; } } catch (e) { return [1, 1, 1]; }
    const s = [0, 0, 0], step = Math.max(1, Math.floor(d.length / 4 / 2048)) * 4; let n = 0; for (let i = 0; i < d.length; i += step) { if (d[i + 3] < 128) continue; for (let k = 0; k < 3; k++) s[k] += lin(d[i + k]); n++; }
    return (t.userData.mean = n ? s.map(v => v / n) : [1, 1, 1]);
  }
  function buildBvh(n, boxOf) {                                // n items with boxes → flat tree; leaves hold up to 4
    const B = new Float32Array(n * 6), ids = new Uint32Array(n), nodes = []; for (let i = 0; i < n; i++) { boxOf(i, B, i * 6); ids[i] = i; }
    const make = (a, b) => { const box = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; let c0 = [1e9, 1e9, 1e9], c1 = [-1e9, -1e9, -1e9];
      for (let i = a; i < b; i++) { const o = ids[i] * 6; for (let k = 0; k < 3; k++) { box[k] = Math.min(box[k], B[o + k]); box[k + 3] = Math.max(box[k + 3], B[o + k + 3]); const c = B[o + k] + B[o + k + 3]; c0[k] = Math.min(c0[k], c); c1[k] = Math.max(c1[k], c); } }
      const N = { box, a, b, l: null, r: null }; nodes.push(N); if (b - a <= 4) return N;
      let ax = 0; for (let k = 1; k < 3; k++) if (c1[k] - c0[k] > c1[ax] - c0[ax]) ax = k; const mid = (c0[ax] + c1[ax]) / 2; let i = a, j = b - 1;
      while (i <= j) { const o = ids[i] * 6; if (B[o + ax] + B[o + ax + 3] < mid) i++; else { const t = ids[i]; ids[i] = ids[j]; ids[j] = t; j--; } }
      if (i === a || i === b) i = (a + b) >> 1; N.l = make(a, i); N.r = make(i, b); return N; };
    return { root: n ? make(0, n) : null, ids };
  }
  const hitBox = (b, ox, oy, oz, ix, iy, iz, t) => { let a = (b[0] - ox) * ix, c = (b[3] - ox) * ix, lo = Math.min(a, c), hi = Math.max(a, c); a = (b[1] - oy) * iy; c = (b[4] - oy) * iy; lo = Math.max(lo, Math.min(a, c)); hi = Math.min(hi, Math.max(a, c));
    a = (b[2] - oz) * iz; c = (b[5] - oz) * iz; lo = Math.max(lo, Math.min(a, c)); hi = Math.min(hi, Math.max(a, c)); return hi >= Math.max(lo, 0) && lo < t; };
  function traceScene(min, max, reach) {                       // the set as triangles: one tree per geometry, one over all the objects (instances included)
    const geos = new Map(), items = [], m4 = new THREE.Matrix4(), ic = new THREE.Color(), bb = new THREE.Box3(), area = new THREE.Box3(new THREE.Vector3(...min), new THREE.Vector3(...max)).expandByScalar(reach); let tris = 0;
    world.updateMatrixWorld(true);
    world.traverseVisible(o => { const u = o.isMesh && !o.isSkinnedMesh && o.material.uniforms; if (!u || !u.color || !u.useMap || o === sky || o.userData.noGi || u.equirect.value > .5 || !o.geometry.attributes.position || o.material.defines?.USE_FLY) return;
      let g = geos.get(o.geometry);
      if (!g) { const P = o.geometry.attributes.position.array, I = o.geometry.index ? o.geometry.index.array : null, n = (I ? I.length : P.length / 3) / 3; if (n > 400000) return; const T = new Float32Array(n * 9);
        for (let i = 0; i < n * 3; i++) { const v = (I ? I[i] : i) * 3; T[i * 3] = P[v]; T[i * 3 + 1] = P[v + 1]; T[i * 3 + 2] = P[v + 2]; }
        g = { T, bvh: buildBvh(n, (i, B, q) => { for (let k = 0; k < 3; k++) { const a = T[i * 9 + k], b = T[i * 9 + 3 + k], c = T[i * 9 + 6 + k]; B[q + k] = Math.min(a, b, c); B[q + 3 + k] = Math.max(a, b, c); } }) }; geos.set(o.geometry, g); tris += n; }
      if (!g.bvh.root) return; const mc = meanColor(u.map.value), moss = Math.min(1, u.mossK.value) * .35, base = u.color.value, col = [base.r * mc[0], base.g * mc[1], base.b * mc[2]].map((v, k) => v * (1 - moss) + [u.mossCol.value.r, u.mossCol.value.g, u.mossCol.value.b][k] * moss), em = u.unlit.value > .5 ? 1 : 0;
      for (let i = 0; i < (o.isInstancedMesh ? o.count : 1); i++) { m4.copy(o.matrixWorld); let c = col; if (o.isInstancedMesh) { const l = new THREE.Matrix4(); o.getMatrixAt(i, l); m4.multiply(l); if (o.instanceColor) { o.getColorAt(i, ic); c = [col[0] * ic.r, col[1] * ic.g, col[2] * ic.b]; } }
        const b = g.bvh.root.box; bb.min.set(b[0], b[1], b[2]); bb.max.set(b[3], b[4], b[5]); bb.applyMatrix4(m4); if (!bb.intersectsBox(area)) continue; if (em && bb.max.distanceTo(bb.min) > 60) continue;
        items.push({ g, inv: m4.clone().invert().elements.slice(), box: [bb.min.x, bb.min.y, bb.min.z, bb.max.x, bb.max.y, bb.max.z], c, em, thin: u.thinK.value }); } });
    const top = buildBvh(items.length, (i, B, q) => { for (let k = 0; k < 6; k++) B[q + k] = items[i].box[k]; }), st = [], st2 = [], H = { t: 0, it: null, nx: 0, ny: 0, nz: 0, back: false };
    function trace(ox, oy, oz, dx, dy, dz, tmax, any) { H.t = tmax; H.it = null; if (!top.root) return false; const ix = 1 / dx, iy = 1 / dy, iz = 1 / dz; st.length = 0; st.push(top.root);
      while (st.length) { const N = st.pop(); if (!hitBox(N.box, ox, oy, oz, ix, iy, iz, H.t)) continue; if (N.l) { st.push(N.l, N.r); continue; }
        for (let q = N.a; q < N.b; q++) { const it = items[top.ids[q]], e = it.inv, T = it.g.T; if (!hitBox(it.box, ox, oy, oz, ix, iy, iz, H.t)) continue;
          const px = e[0] * ox + e[4] * oy + e[8] * oz + e[12], py = e[1] * ox + e[5] * oy + e[9] * oz + e[13], pz = e[2] * ox + e[6] * oy + e[10] * oz + e[14], vx = e[0] * dx + e[4] * dy + e[8] * dz, vy = e[1] * dx + e[5] * dy + e[9] * dz, vz = e[2] * dx + e[6] * dy + e[10] * dz, jx = 1 / vx, jy = 1 / vy, jz = 1 / vz;
          st2.length = 0; st2.push(it.g.bvh.root);
          while (st2.length) { const M = st2.pop(); if (!hitBox(M.box, px, py, pz, jx, jy, jz, H.t)) continue; if (M.l) { st2.push(M.l, M.r); continue; }
            for (let r = M.a; r < M.b; r++) { const k = it.g.bvh.ids[r] * 9, ax = T[k], ay = T[k + 1], az = T[k + 2], e1x = T[k + 3] - ax, e1y = T[k + 4] - ay, e1z = T[k + 5] - az, e2x = T[k + 6] - ax, e2y = T[k + 7] - ay, e2z = T[k + 8] - az;
              const hx = vy * e2z - vz * e2y, hy = vz * e2x - vx * e2z, hz = vx * e2y - vy * e2x, det = e1x * hx + e1y * hy + e1z * hz; if (Math.abs(det) < 1e-12) continue; const f = 1 / det, sx = px - ax, sy = py - ay, sz = pz - az, uu = f * (sx * hx + sy * hy + sz * hz); if (uu < 0 || uu > 1) continue;
              const qx = sy * e1z - sz * e1y, qy = sz * e1x - sx * e1z, qz = sx * e1y - sy * e1x, vv = f * (vx * qx + vy * qy + vz * qz); if (vv < 0 || uu + vv > 1) continue; const t = f * (e2x * qx + e2y * qy + e2z * qz); if (t < 1e-3 || t >= H.t) continue;
              H.t = t; H.it = it; if (any) return true; H.nx = e1y * e2z - e1z * e2y; H.ny = e1z * e2x - e1x * e2z; H.nz = e1x * e2y - e1y * e2x; } } } }
      if (!H.it) return false; const e = H.it.inv, nx = e[0] * H.nx + e[1] * H.ny + e[2] * H.nz, ny = e[4] * H.nx + e[5] * H.ny + e[6] * H.nz, nz = e[8] * H.nx + e[9] * H.ny + e[10] * H.nz, l = 1 / (Math.hypot(nx, ny, nz) || 1);
      H.back = nx * dx + ny * dy + nz * dz > 0; const s = H.back ? -l : l; H.nx = nx * s; H.ny = ny * s; H.nz = nz * s; return true; }
    return { trace, H, items: items.length, tris };
  }
  function gi(o = {}) {
    if (o === false) { giVol = null; U.uGiOn.value = 0; return null; }
    const min = o.min || [-6, 0, -6], max = o.max || [6, 4, 6], step = o.step ?? .8, n = [0, 1, 2].map(k => Math.max(2, Math.min(40, Math.round((max[k] - min[k]) / step) + 1)));
    const V = { o, min, max, n, cache: new Map(), key: null, want: 'default', stats: null, bake(key = 'default') { V.want = key; return V; }, rebake(key = V.want) { V.cache.delete(key); V.key = null; V.want = key; return V; } };
    giVol = V; U.uGiMin.value.set(...min); U.uGiSize.value.set(max[0] - min[0], max[1] - min[1], max[2] - min[2]); U.uGiN.value.set(...n); U.uGiOn.value = o.strength ?? 1; return V;
  }
  function giPass() { if (!giVol || U.uGiOn.value <= 0 || giVol.key === giVol.want) return; if (!giVol.cache.has(giVol.want)) giVol.cache.set(giVol.want, giBake(giVol)); giVol.key = giVol.want; const t = giVol.cache.get(giVol.want); U.tGiR.value = t[0]; U.tGiG.value = t[1]; U.tGiB.value = t[2]; }
  function giBake(V) {
    const t0 = performance.now(), { min, max, n, o } = V, nr = o.rays ?? 128, passes = Math.max(1, o.bounces ?? 2), sat = o.saturation ?? 1, S = traceScene(min, max, o.reach ?? 14), { trace, H } = S, total = n[0] * n[1] * n[2];
    const L = U.uLight.value, kS = U.uDiff.value * U.uKey.value, kA = U.uAmb.value * U.uFill.value, sun = U.uSunColor.value, sk = U.uSky.value, gr = U.uGround.value, lin = c => [c.r, c.g, c.b], Sun = lin(sun).map(v => v * kS), Sk = lin(sk).map(v => v * kA), Gr = lin(gr).map(v => v * kA), dirs = [];
    for (let i = 0; i < nr; i++) { const y = 1 - 2 * (i + .5) / nr, r = Math.sqrt(1 - y * y), a = i * 2.399963 + .37; dirs.push([Math.cos(a) * r || 1e-6, y || 1e-6, Math.sin(a) * r || 1e-6]); }
    let cur = new Float32Array(total * 12), prev = null; const inside = new Uint8Array(total), hits = new Array(total);
    const read = (A, x, y, z, nx, ny, nz, out) => { out[0] = out[1] = out[2] = 0; const g = [(x - min[0]) / (max[0] - min[0]) * (n[0] - 1), (y - min[1]) / (max[1] - min[1]) * (n[1] - 1), (z - min[2]) / (max[2] - min[2]) * (n[2] - 1)].map((v, k) => Math.min(n[k] - 1.001, Math.max(0, v))), i = g.map(Math.floor), f = g.map((v, k) => v - i[k]);
      for (let q = 0; q < 8; q++) { const a = q & 1, b = q >> 1 & 1, c = q >> 2, w = (a ? f[0] : 1 - f[0]) * (b ? f[1] : 1 - f[1]) * (c ? f[2] : 1 - f[2]), p = (((i[2] + c) * n[1] + i[1] + b) * n[0] + i[0] + a) * 12;
        for (let k = 0; k < 3; k++) out[k] += w * Math.max(0, A[p + k * 4] + (A[p + k * 4 + 1] * nx + A[p + k * 4 + 2] * ny + A[p + k * 4 + 3] * nz) * .6667); } };
    // first pass finds what every probe sees and how the sun, sky and lamps light it; later passes only add light already gathered by the probes
    for (let pass = 0; pass < passes; pass++) { prev = pass ? cur : null; cur = new Float32Array(total * 12); const add = [0, 0, 0];
      for (let p = 0; p < total; p++) { const ix = p % n[0], iy = Math.floor(p / n[0]) % n[1], iz = Math.floor(p / n[0] / n[1]), ox = min[0] + (max[0] - min[0]) * ix / (n[0] - 1), oy = min[1] + (max[1] - min[1]) * iy / (n[1] - 1), oz = min[2] + (max[2] - min[2]) * iz / (n[2] - 1);
        if (!pass) { const list = hits[p] = []; let back = 0;
          for (const [dx, dy, dz] of dirs) { if (!trace(ox, oy, oz, dx, dy, dz, 60, false)) { const k = dy * .5 + .5; list.push([0, Gr[0] + (Sk[0] - Gr[0]) * k, Gr[1] + (Sk[1] - Gr[1]) * k, Gr[2] + (Sk[2] - Gr[2]) * k]); continue; }
            const it = H.it, t = H.t, nx = H.nx, ny = H.ny, nz = H.nz; if (H.back && !it.thin && t < 1.5) back++; const x = ox + dx * t + nx * .004, y = oy + dy * t + ny * .004, z = oz + dz * t + nz * .004;
            if (it.em) { list.push([0, it.c[0], it.c[1], it.c[2]]); continue; }
            const E = [0, 0, 0], nl = nx * L.x + ny * L.y + nz * L.z, lit = nl > 0 ? nl : -nl * it.thin * .7; if (lit > 0 && kS > 0) { const s = Math.sign(nl) * .008; if (!trace(x + nx * s, y + ny * s, z + nz * s, L.x, L.y, L.z, 80, true)) for (let k = 0; k < 3; k++) E[k] += Sun[k] * lit; }
            for (const l of lamps) { const vx = l.pos.x - x, vy = l.pos.y - y, vz = l.pos.z - z, d2 = vx * vx + vy * vy + vz * vz, d = Math.sqrt(d2), c = (nx * vx + ny * vy + nz * vz) / d; if (c <= 0 || d > l.range) continue; let k = c * Math.max(0, 1 - Math.pow(d / l.range, 4)) ** 2 / (d2 + .6);
              if (l.dir) { const q = -(l.dir.x * vx + l.dir.y * vy + l.dir.z * vz) / d, e = Math.cos(l.cone * Math.PI / 180), s = Math.min(1, Math.max(0, (q - e) / .14)); k *= s * s * (3 - 2 * s); } if (k > .002 && !trace(x, y, z, vx / d, vy / d, vz / d, Math.max(.01, d - .3), true)) { E[0] += l.color.r * l.intensity * k; E[1] += l.color.g * l.intensity * k; E[2] += l.color.b * l.intensity * k; } }
            list.push([it, E[0], E[1], E[2], x, y, z, nx, ny, nz]); }
          inside[p] = back > nr * .28 ? 1 : 0; }
        const q = p * 12;
        for (let r = 0; r < nr; r++) { const h = hits[p][r], d = dirs[r]; let a = h[1], b = h[2], c = h[3];
          if (h[0]) { if (prev) { read(prev, h[4] + h[7] * step2(V), h[5] + h[8] * step2(V), h[6] + h[9] * step2(V), h[7], h[8], h[9], add); a += add[0]; b += add[1]; c += add[2]; } else { const k = h[8] * .5 + .5; a += (Gr[0] + (Sk[0] - Gr[0]) * k) * .5; b += (Gr[1] + (Sk[1] - Gr[1]) * k) * .5; c += (Gr[2] + (Sk[2] - Gr[2]) * k) * .5; }
            a *= h[0].c[0]; b *= h[0].c[1]; c *= h[0].c[2]; if (sat !== 1) { const m = (a + b + c) / 3; a = Math.max(0, m + (a - m) * sat); b = Math.max(0, m + (b - m) * sat); c = Math.max(0, m + (c - m) * sat); } }
          const v = [a, b, c]; for (let k = 0; k < 3; k++) { cur[q + k * 4] += v[k] / nr; cur[q + k * 4 + 1] += v[k] * d[0] * 3 / nr; cur[q + k * 4 + 2] += v[k] * d[1] * 3 / nr; cur[q + k * 4 + 3] += v[k] * d[2] * 3 / nr; } } }
      for (let turn = 0; turn < 3; turn++) { const src = cur.slice(), done = [];                    // probes buried in rock or walls take their neighbours' light
        for (let p = 0; p < total; p++) { if (!inside[p]) continue; const x = p % n[0], y = Math.floor(p / n[0]) % n[1], z = Math.floor(p / n[0] / n[1]), s = new Float32Array(12); let c = 0;
          for (const [a, b, e] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) { const i = x + a, j = y + b, k = z + e; if (i < 0 || j < 0 || k < 0 || i >= n[0] || j >= n[1] || k >= n[2]) continue; const q = (k * n[1] + j) * n[0] + i; if (inside[q]) continue; for (let m = 0; m < 12; m++) s[m] += src[q * 12 + m]; c++; }
          if (c) { for (let m = 0; m < 12; m++) cur[p * 12 + m] = s[m] / c; done.push(p); } }
        done.forEach(p => { inside[p] = 0; hits[p].buried = 1; }); }
      hits.forEach((h, p) => { if (h.buried) inside[p] = 1; });
    }
    const texs = [0, 1, 2].map(k => { const D = new Uint16Array(total * 4); for (let p = 0; p < total; p++) for (let m = 0; m < 4; m++) D[p * 4 + m] = THREE.DataUtils.toHalfFloat(cur[p * 12 + k * 4 + m]);
      const t = new THREE.Data3DTexture(D, n[0], n[1], n[2]); t.format = THREE.RGBAFormat; t.type = THREE.HalfFloatType; t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; return t; });
    V.stats = { probes: total, rays: total * nr, objects: S.items, triangles: S.tris, ms: Math.round(performance.now() - t0) }; return texs;
  }
  const step2 = V => (V.o.step ?? .8) * .5;

  // ---- thin leaves and petals: mat(color, map, { thin: 0..1, thinColor, flutter }) lets sunlight and lamps glow through from behind ----
  // kit.petalGeo({ size, cup }) → one notched, cupped sakura petal · kit.blossoms({ at: [[x, y, z], …], color, size, thin }) → one flower instanced over every spot
  function petalGeo({ size = .05, cup = .35 } = {}) {
    const P = [], T = [], I = [], nu = 4, nv = 5;                // v: stem → tip, u: across; widest past the middle, a small notch at the tip
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const v = j / nv, u = i / nu * 2 - 1, wid = Math.sin(Math.pow(v, .8) * 2.75 + .12) * .46, x = u * wid, y = v - (1 - Math.abs(u)) * .13 * smooth01((v - .7) / .3), z = cup * (u * u * wid + (v - .5) * (v - .5) * .5);
      P.push(x * size, y * size, z * size); const k = Math.pow(1 - v, 2); T.push(1, 1 - .42 * k, 1 - .28 * k); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; I.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aTint', new THREE.Float32BufferAttribute(T, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(P.length / 3 * 2), 2)); g.setIndex(I); g.computeVertexNormals(); return g;
  }
  const smooth01 = v => { v = Math.min(1, Math.max(0, v)); return v * v * (3 - 2 * v); };
  function joinTinted(list) { const parts = list.map(g => g.index ? g.toNonIndexed() : g), out = new THREE.BufferGeometry(); [['position', 3], ['normal', 3], ['uv', 2], ['aTint', 3]].forEach(([k, s]) => { const a = []; parts.forEach(g => { for (const v of g.attributes[k].array) a.push(v); }); out.setAttribute(k, new THREE.Float32BufferAttribute(a, s)); }); return out; }
  function blossomGeo(size) {
    const tint = (g, c) => { const n = g.attributes.position.count, a = []; for (let i = 0; i < n; i++) a.push(...c); g.setAttribute('aTint', new THREE.Float32BufferAttribute(a, 3)); return g; }, list = [];
    for (let i = 0; i < 5; i++) list.push(petalGeo({ size, cup: .3 }).rotateX(.42).rotateZ(i * 1.2566 + (i % 2) * .06));      // faces +z
    for (let i = 0; i < 7; i++) { const a = i * 2.4, r = size * (.1 + .16 * (i % 3) / 2); list.push(tint(new THREE.CylinderGeometry(size * .012, size * .012, size * .36, 3, 1, true).rotateX(Math.PI / 2).translate(Math.cos(a) * r, Math.sin(a) * r, size * .2), [1, .72, .74]), tint(new THREE.OctahedronGeometry(size * .035).translate(Math.cos(a) * r, Math.sin(a) * r, size * .39), [1, .78, .3])); }
    return joinTinted(list);
  }
  function blossoms(o = {}) {
    const at = o.at || [], R = seeded(o.seed || 19), im = new THREE.InstancedMesh(blossomGeo(o.size ?? .045), tinted(mat(o.color || '#ffd9e4', null, { thin: o.thin ?? .75, thinColor: o.thinColor || '#ff9fbd', flutter: o.flutter ?? 1, sway: o.sway ?? .25, side: THREE.DoubleSide })), at.length);
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), z = new THREE.Vector3(0, 0, 1), c = new THREE.Color();
    at.forEach((p, i) => { const n = p.length > 3 ? new THREE.Vector3(p[3], p[4], p[5]) : new THREE.Vector3(R() - .5, R() - .35, R() - .5); n.x += (R() - .5) * .7; n.y += (R() - .5) * .7; n.z += (R() - .5) * .7; q.setFromUnitVectors(z, n.normalize()); const s = .75 + R() * .5;
      im.setMatrixAt(i, m4.compose(new THREE.Vector3(p[0], p[1], p[2]), q, new THREE.Vector3(s, s, s))); im.setColorAt(i, c.setRGB(1, .86 + R() * .14, .9 + R() * .1)); });
    im.frustumCulled = false; (o.parent || world).add(im); return im;
  }
  const tinted = m => { m.defines = { ...(m.defines || {}), USE_TINT: 1 }; return m; };

  // ---- petals and leaves on the wind: let go from the branches, tumble and side-slip as they fall, gather speed in gusts, land and rest ----
  // kit.petals({ from: [[x, y, z], …] or area: [x0, z0, x1, z1] + height, count, wind: [x, z], floor, size, color, fall, life, thin, kind: 'petal' | 'leaf' })
  function petals(o = {}) {
    const R = seeded(o.seed || 23), n = o.count ?? 160, leaf = o.kind === 'leaf', size = o.size ?? (leaf ? .09 : .045), A = [], B = [], [ax, az, bx, bz] = o.area || [-5, -5, 5, 5], W = o.wind || [.8, .25], life = o.life ?? 14;
    const g = petalGeo({ size, cup: leaf ? .55 : .4 }).translate(0, -size * .5, 0); if (leaf) g.scale(.62, 1.25, 1);
    for (let i = 0; i < n; i++) { const p = o.from ? o.from[Math.floor(R() * o.from.length)] : [ax + R() * (bx - ax), (o.height ?? 4) * (.7 + R() * .5), az + R() * (bz - az)]; A.push(p[0] + (R() - .5) * .1, p[1], p[2] + (R() - .5) * .1, R()); B.push(life * (.75 + R() * .5), (o.fall ?? (leaf ? .75 : .55)) * (.75 + R() * .5), .75 + R() * .5, R()); }
    const ig = new THREE.InstancedBufferGeometry(); ig.index = g.index; Object.entries(g.attributes).forEach(([k, a]) => ig.setAttribute(k, a)); ig.instanceCount = n;
    ig.setAttribute('aFly', new THREE.InstancedBufferAttribute(new Float32Array(A), 4)); ig.setAttribute('aFly2', new THREE.InstancedBufferAttribute(new Float32Array(B), 4));
    const m = tinted(mat(o.color || (leaf ? '#b8752e' : '#ffd3df'), null, { thin: o.thin ?? .7, thinColor: o.thinColor || (leaf ? '#ffb04a' : '#ff9fbd'), side: THREE.DoubleSide })); m.defines.USE_FLY = 1; m.uniforms.uFlyWind = { value: new THREE.Vector3(W[0], o.floor ?? .02, W[1]) };
    const mesh = new THREE.Mesh(ig, m); mesh.frustumCulled = false; world.add(noCast(mesh)); return mesh;
  }
  // ================= end of the realism kit =================

  const kitApi = { motion, captionTrack, paintCaption, detail, dof, THREE, scene, camera, noCast, lightCam, world, cast, STYLES, SCENES: Object.keys(SCENES), RIGS, POSES, REACTIONS: Object.keys(reactions), FACES, MOUTHS, state, rigs, U, TX,
    mat, tex, part, joint, box, cyl, plane, rnd, buildScene, makeCharacter, props, runShots, applyStyle, resize, render, clearCast, sstep, run, voice, post, vfx, mark, textPop, screen, clearVfx, impact, spell, orb, vfxStats, ambience, frameShot, lintShots, keys, walkable, groundAt, lamp, clearLamps, wet, lamps, updateLamps: syncLamps, EASE: Object.keys(EASE), MASS, ratio, mmToFov, environment, surface, pbr, model, actor, get assetsPending() { return assetsPending; }, SIZES: Object.keys(SIZES), ANGLES: Object.keys(ANGLES), light, shockwave, chunks, burst, scar, dress, clearWater, gi, petals, petalGeo, blossoms, impactPlan, impactOn, rock, pbrProc, foliage, waterfall, pool, air, grade, shade, fractalTree, subsurf, softBox, undergrowth, VFX: Object.keys(VFX), MARKS: [...Object.keys(MARKS), 'dizzy'] };
  return kitApi;
}

// Vibe motion presets. Sample from absolute time so frame seeks never accumulate offsets.
function createVibeMotion(camera, state) {
  const clamp = n => Math.max(0, Math.min(1, n));
  const mix = (a, b, k) => a + (b - a) * k;
  const smooth = k => k * k * (3 - 2 * k);
  const lerp3 = (a, b, k) => a.map((x, i) => mix(x, b[i], k));
  function progress(t, start, duration) {
    if (![t, start, duration].every(Number.isFinite) || duration <= 0)
      throw new RangeError('Use finite times in seconds and a positive duration');
    return clamp((t - start) / duration);
  }
  // Motion personality (after LottieFiles motion-design-skill, MIT): one signature entrance easing, a three-step
  // duration palette and an overshoot budget per archetype. Unset (the default) keeps the original curves.
  const outCubic = k => 1 - (1 - k) ** 3;
  const inCubic = k => k ** 3;
  const inOutCubic = k => k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2;
  const outExpo = k => k >= 1 ? 1 : 1 - 2 ** (-10 * k);
  const back = c => k => 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2;
  const peakOf = f => { let p = 0; for (let j = 0; j <= 400; j++) p = Math.max(p, f(j / 400)); return p - 1; };
  function backFor(overshoot) {   // the back() whose peak passes 1 by `overshoot` (.15 = 15 %)
    let lo = 0, hi = 8;
    for (let i = 0; i < 40; i++) { const c = (lo + hi) / 2; if (peakOf(back(c)) < overshoot) lo = c; else hi = c; }
    return back((lo + hi) / 2);
  }
  const PERSONALITIES = {
    playful:   {dur: [.15, .25, .4], overshoot: .15, enter: 'back', pulse: 1},
    premium:   {dur: [.35, .5, .8], overshoot: 0, enter: 'cubic', pulse: .45},
    corporate: {dur: [.2, .3, .45], overshoot: .02, enter: 'cubic', pulse: .7},
    energetic: {dur: [.1, .18, .3], overshoot: .22, enter: 'expo', pulse: 1.25},
  };
  const feels = {};
  function feel() {
    const name = state.motion || null;
    if (name && !Object.hasOwn(PERSONALITIES, name)) throw new Error('Unknown motion personality: ' + name + ' (use ' + Object.keys(PERSONALITIES).join(', ') + ')');
    if (feels[name]) return feels[name];
    if (!name) return feels[name] = {name, quick: .2, standard: .36, slow: .6, overshoot: .09, enter: smooth, exit: smooth, move: smooth, pop: null, pulse: 1};
    const p = PERSONALITIES[name], pop = p.overshoot > 0 ? backFor(p.overshoot) : k => .94 + .06 * outCubic(k);
    return feels[name] = {name, quick: p.dur[0], standard: p.dur[1], slow: p.dur[2], overshoot: p.overshoot,
      enter: p.enter === 'back' ? pop : p.enter === 'expo' ? outExpo : outCubic, exit: inCubic, move: inOutCubic, pop, pulse: p.pulse};
  }
  // Pick the page's personality once: m.use('premium'). m.use(null) goes back to the original curves.
  function use(name) { state.motion = name || undefined; feel(); return personality(); }
  function personality() { const f = feel(); return {name: f.name, quick: f.quick, standard: f.standard, slow: f.slow, overshoot: f.overshoot}; }
  // House-style progress 0..1 for anything else on the overlay: kind enter | exit | move | pop; duration in seconds or quick | standard | slow.
  function ease(kind, t, start = 0, duration = 'standard') {
    const f = feel(), d = typeof duration === 'string' ? f[duration] : duration;
    if (!['enter', 'exit', 'move', 'pop'].includes(kind) || !Number.isFinite(d)) throw new Error('Use ease(enter|exit|move|pop, t, start, seconds or quick|standard|slow)');
    const p = progress(t, start, d);
    if (state.calm) return smooth(p);
    return (kind === 'pop' ? f.pop || f.enter : f[kind])(p);
  }
  const curves = {
    rise: k => [0, 42 * (1 - k), .96 + .04 * k, 0],
    pop: k => [0, 0, 1 + 2.6 * (k - 1) ** 3 + 1.6 * (k - 1) ** 2, 0],
    whip: k => [128 * (1 - k), 0, 1, -7 * (1 - k)],
    stamp: k => [0, 0, 1 + .46 * (1 - k) ** 3, 9 * (1 - k)],
    fade: () => [0, 0, 1, 0],
  };
  function pose(name, t, start = 0, duration) {
    if (!Object.hasOwn(curves, name)) throw new Error('Unknown motion preset: ' + name);
    const f = feel(), p = progress(t, start, duration ?? f.standard);
    if (!f.name || state.calm) {
      const k = smooth(p);
      const [x, y, scale, rotation] = curves[state.calm ? 'fade' : name](k);
      return {x, y, scale, rotation, opacity: name === 'fade' || state.calm ? k : clamp(k * 3)};
    }
    const k = name === 'fade' ? outCubic(p) : f.enter(p);
    const [x, y, scale, rotation] = name === 'pop' ? [0, 0, f.pop(p), 0] : curves[name](k);
    return {x, y, scale, rotation, opacity: name === 'fade' ? k : clamp(p * 3)};
  }
  function move(t, {start = 0, duration, from, to = from, target, endTarget = target, orbit = 0, roll = 0}) {
    const k = state.calm ? 0 : feel().move(progress(t, start, duration));
    const look = lerp3(target, endTarget, k);
    const [x, y, z] = lerp3(from, to, k);
    const a = orbit * k, s = Math.sin(a), c = Math.cos(a);
    camera.position.set(look[0] + (x - look[0]) * c + (z - look[2]) * s, y,
      look[2] + (z - look[2]) * c - (x - look[0]) * s);
    camera.lookAt(...look);
    camera.rotateZ(roll * Math.sin(Math.PI * k));
    camera.updateMatrixWorld();
  }
  // Map a moving object's world position into an overlay's pixel coordinates.
  function project(point, width, height) {
    const p = point.clone().project(camera);
    return {x: (1 + p.x) * width / 2, y: (1 - p.y) * height / 2, visible: Math.max(Math.abs(p.x), Math.abs(p.y), Math.abs(p.z)) <= 1};
  }
  function match(t, {start, duration, from, to, arc = 0}) {
    const k = smooth(progress(t, start, duration));
    const u = state.calm ? Number(k >= .5) : k;
    const rect = {};
    for (const key of ['x','y','width','height','radius','rotation'])
      rect[key] = mix(from[key] ?? 0, to[key] ?? 0, u);
    rect.y -= arc * 4 * u * (1 - u);
    return {...rect, mix: k};
  }
  // Timed words use absolute seconds. The caller owns layout and font choice.
  function caption(element, words, t, {color = '#ffe356', emphasis = [], strength = 1} = {}) {
    if (element._motionWords !== words || element.childElementCount !== words.length) {
      element._motionWords = words;
      element.replaceChildren(...words.map(w => {
        const span = element.ownerDocument.createElement('span');
        span.style.cssText = 'display:inline-block;white-space:pre-wrap;transform-origin:center bottom';
        span.textContent = w.text;
        return span;
      }));
    }
    element.hidden = !words.length || t < words[0].start || t >= words[words.length - 1].end;
    words.forEach((w, i) => {
      const span = element.children[i], on = t >= w.start && t < w.end;
      const weight = emphasis.includes(w.text.trim()) ? 1 : .52;
      const f = feel(), pulse = on && !state.calm ? weight * clamp(strength) * f.pulse *
        Math.sin(Math.PI * clamp((t - w.start) / Math.min(f.name ? f.standard * .8 : .28, w.end - w.start))) : 0;
      span.style.color = on ? color : '';
      span.style.transform = pulse ? 'translateY(' + (-.105 * pulse) + 'em) scale(' + (1 + .13 * pulse) + ')' : '';
    });
  }
  return {pose, move, project, match, caption, use, ease, personality, PERSONALITIES: Object.keys(PERSONALITIES)};
}
