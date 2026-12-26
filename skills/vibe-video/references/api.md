# kit API — `const kit = createKit(THREE, renderer)`

Page skeleton (module script):

```js
import * as THREE from 'three';
{
/*@KIT*/                                   // build.py pastes kit.js here
const renderer = new THREE.WebGLRenderer({ antialias: false });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); document.body.prepend(renderer.domElement);
const kit = createKit(THREE, renderer);
kit.buildScene(PLACE, 'night'); kit.applyStyle('real');   // PLACE = (variant, kit) => {…}: references/scenes.md
const hero = kit.makeCharacter({ rig: 'human', top: 'suit' }).at(0, 0);
addEventListener('resize', () => kit.resize());
renderer.setAnimationLoop(now => { const T = now / 1000; hero.pose('walk', T); kit.camera.position.set(2, 2, 5); kit.camera.lookAt(0, 1.3, 0); kit.render(T); });
}
```

## World

| call | does |
|---|---|
| `buildScene(place, variant)` | clears `kit.world`, runs `place(variant, kit)` and sets sky, fog, light, lamps and ambience from what it returns (references/scenes.md). Variants `day` `golden` `night` `rain` `snow`. `'soi'` is the demo street for tests and technique demos; there are no other names |
| `applyStyle(name)` | `kit.STYLES` keys: ps1 n64 gameboy vhs toon anime clean soft pastel clay real noir |
| `render(T)` | billboards paper rigs, renders low-res target + post pass. Call every frame |
| `resize()` | call on window resize |
| `runShots(SHOTS, T)` | moves `kit.camera`; returns `{index, shot, k, caption}` |
| `clearCast()` | removes all characters (and voices) |
| `run({duration, frame, audio?})` | player: loop, `?t=` freeze, `?render=1` + `window.vibe.setTime()` for render.py; returns `{play, pause, toggle, restart, seek, time, playing}` |
| `voice(name, envJson, startSec)` | real-audio lip-sync for the rig with that `name` (JSON from scripts/envelope.py) |
| `noCast(mesh)` | mesh is seen but casts no shadow |
| `U` | live uniforms: `uLight` (sun dir), `uSunColor`, `uSky`, `uGround`, `uDiff`, `uAmb`, `uShadow`, `uFogColor` … |

Keep a walkable lane clear along z near x ≈ 0 when characters walk.

## Real-world CC0 assets (Poly Haven, ambientCG)

Declare them once in the page, as strict JSON; `scripts/build.py` downloads, processes and embeds them (cache: `VIBE_ASSET_CACHE`, else the user cache folder `vibe-studio/assets`):

```js
const ASSETS = /*@ASSETS*/{"sky": "hdri:kloofendal_48d_partly_cloudy_puresky", "road": "tex:asphalt_02", "mud": "tex:ambientcg:Ground054", "plant": "model:potted_plant_04"};
```

Spec: `hdri:<id>` (Poly Haven, default `@2k`), `tex:<id>` (Poly Haven, `@1k`), `tex:ambientcg:<AssetId>`, `model:<id>` (Poly Haven glTF → GLB), `char:<imported name>` (a rigged character, see `kit.actor`), or a local path (`hdri:./sky.hdr`, `tex:./folder-or.zip`, `model:./chair.glb`). Find ids with `python3 scripts/cc0.py search hdri sunny city` (`--ambientcg` for ambientCG textures). An asset that fails (offline, unknown id) becomes `null`: the calls below warn `[vibe-assets]` in the console and keep the kit look. `--offline` uses only the cache.

### Texture library (`tex:lib:<category>/<name>`)

`assets/texture-library.json` lists 50 CC0 textures checked against both sites, a few per category, each with what it suits:

| category | names |
|---|---|
| `wood` | planks floor dark_floor rough bark |
| `brick` | red large_red factory stone_blocks |
| `stone` | rock_face boulder mossy pebbles cobblestone |
| `metal` | plate rusty painted_rust shutter |
| `fabric` | denim pattern leather velvet linen carpet |
| `ground` | grass forest mud_leaves dry_mud beach sand_rocks |
| `wall` | beige plaster grey_plaster cracked_concrete concrete |
| `roof` | clay_tiles tiles slates metal_sheet corrugated thatch |
| `floor` | tiles tiles_b granite concrete parquet |
| `road` | asphalt paving gravel brushed |

```js
const ASSETS = /*@ASSETS*/{"wall": "tex:lib:brick/red", "door": "tex:lib:metal/shutter~paint", "yard": "tex:lib:ground/grass@2k"};
k.box(6, 3, .3, kit.pbr(ASSETS.wall, { scale: 2, fallback: '#9c4a36' }), 0, 1.5, -3);   // fallback colour if it isn't cached
kit.surface('grass', ASSETS.yard, { scale: 2 });                                         // or swap a kit texture everywhere
```

- `python3 scripts/cc0.py library [category …]` lists names, Thai labels and uses; `prefetch [category …] [--paint]` downloads them now so later builds work with `--offline`; `sheet out.png [category …] [--paint]` draws every colour map in a grid (2×2 repeats, so bad seams show) to choose by eye.
- `~paint` (textures only, also on plain `tex:<id>`): colour is simplified into flat patches of a few colours, bumps are softened and the surface goes matte, still tiling. Use it with the `toon`, `paper` and painted styles, where photo grain looks out of place.
- Your own entries: point `VIBE_TEXTURE_LIBRARY` at a JSON file of the same shape; its categories and names are added to (or replace) the built-in ones, and local paths in it are relative to that file.
- Entries with a `kit` field match a kit texture name, for `kit.surface(entry.kit, …)`.

| call | does |
|---|---|
| `environment(a, { intensity, sun, ambient, rotate, background, backgroundIntensity, fog })` | HDRI → sun direction/colour/strength (shadows follow it), sky light as spherical harmonics, horizon-coloured fog and, on outdoor sets, the photo as the sky backdrop. `rotate` (degrees) turns the HDRI and its sun together. Stays on through later `buildScene` calls and wins over the variant's light; `environment(null)` + `buildScene` turns it off |
| `surface(name, a, { scale, normalScale })` | swaps a built-in texture (`kit.TX`: asphalt sidewalk tiles wood sand grass dirt rock snow …) for a PBR texture in every set, including materials already built. `scale` = repeats per kit tile |
| `pbr(a, { color, scale, normalScale, amb, side })` | material with colour + normal + roughness maps for your own meshes (falls back to a plain colour) |
| `model(a, { at: [x, z], y, yaw, height, scale, ground, parent, noCast, walkable, amb })` | static glTF model as kit meshes: base colour, normal and roughness maps. Default `scale` 1 in a `real: true` place (models come in metres), 2.5/1.75 in a retro place, where people are 2.5 units; `height` scales to that height; feet on the ground unless `ground: false`. Returns a group (`userData.size`) |
| `assetsPending` | images still decoding; `window.vibe.ready` waits for 0 |

Licence: Poly Haven and ambientCG assets are CC0 (free for any use, no attribution required). Poly Haven's API asks for a unique User-Agent (`VIBE_ASSET_UA`, default `vibe-studio-assets/1.0`) and a "Powered by Poly Haven" credit, which build.py writes to `<out>.credits.txt`.

## Building parts (`kit.parts`)

The tools a realistic place is built from: smooth shapes, one set of PBR materials, and a builder that draws many copies cheaply. Units are metres, y is up; in a place that returns `real: true` people are 1.7 m and CC0 models keep their own size, so everything fits the doors and seats you build. How to use them together: [scenes.md](scenes.md) "Writing the place".

```js
const P = kit.parts, { R, C, L, S, T, B, M } = P, b = P.builder();
const bench = P.proto('bench', c => {                                   // a thing made of pieces, built once
  for (let i = 0; i < 4; i++) c.put(R(.095, .032, 2, .01), M('wood', '#d8c8ae', { weather: .6 }), -.17 + i * .115, .45, 0);
  [-.8, .8].forEach(z => c.put(B([[-.2, 0, z], [-.18, .42, z], [.2, .42, z], [.3, 0, z]], .02, 20, 8), P.dark(), 0, 0, 0)); });
b.use(bench, 5.6, 0, -1); b.use(bench, 5.6, 0, -6.4, .1);               // and set down as often as needed
b.in(3, 2, 0, Math.PI / 2, () => { b.put(R(1.2, .3, .04, .01), M('metal', '#3f6b57', { peel: .5, peelColor: '#7a4526' }), 0, 0, 0); });   // everything inside is relative to this spot
b.flush({ name: 'place' });                                              // draws it all; call once at the end
```

| shape | makes |
|---|---|
| `R(w, h, d, r)` | block with a rounded edge of radius `r` (boards, slabs, frames). Always give `r`: 5-10 mm on wood, 2-5 cm on masonry |
| `C(rTop, rBottom, h, seg)` · `S(r)` · `T(R, r)` | round bar, drum or disc with eased rims · ball · ring |
| `L(key, [[radius, y], …], seg)` | turned shape from its profile, outside then back along the inside, in either direction: pots, bells, lamps, bottles |
| `B([[x, y, z], …], r, seg, rad)` | bent tube through points: handles, pipes, brackets, legs (`tube` = the same, uncached) |
| `loft(rings, level)` · `blob(w, h, d, square)` | smooth skin through rings of points (car bodies, hulls, cushions) · puffy solid |
| `sheet` · `art(w, h, draw(g, w, h))` | flat unit sheet lying on the ground · canvas picture that stays readable far away (signs, posters, labels): `kit.mat('#fff', art(…))` |

| builder | does |
|---|---|
| `b.put(geo, mat, x, y, z, yaw, scale, rx, rz, tint)` | one piece; `scale` a number or `[x, y, z]` |
| `b.use(proto, x, y, z, yaw, scale, tint, rx, rz)` | a whole thing; `tint` colours the materials made with `{ tint: 1 }` |
| `b.in(x, y, z, yaw, fn, scale, rx, rz)` | moves the origin for what `fn` puts down |
| `b.flush({ name, cell })` | draws: copies are instanced, odd pieces joined per material, small things far away left out |
| `proto(key, build, reach)` · `once(key, make)` | build a thing or a shape one time; `reach` = metres at which it stops being drawn |

**Materials** `M(kind, colour, options)`: `plaster` `concrete` `asphalt` `paver` `brick` `tile` `metal` `rust` `wood` `cloth` `soil` `turf` `rock` `sand` `bark` carry relief and grain in world space (no UVs needed); `paint` `glass` `chrome` `plastic` `rubber` `plain` are smooth.

| option | does |
|---|---|
| `peel: 0..1`, `peelColor` | paint flaking off, with a raised edge, showing what is under it: `.45` a flake here and there, `.7` clearly worn, `.85` most of it gone. Patches are 10-60 cm across |
| `stick: 1` | **for anything that moves** (a cart, a door, a boat): grain and wear stay on the thing. Without it they are laid out in world metres and slide as it travels |
| `weather: 0..1` · `vary: 0..1` · `moss` · `damp` | rain streaks and grime · broad uneven patches · moss on upward faces · dark glossy waterline |
| `gloss: 0..1`, `metal: 0..1` | reflection of the sky and skyline · how much of a mirror; above `.4` the reflection takes the material's colour (brass, copper) |
| `emit` | lit from inside: a window at night, a lamp glass, a sign |
| `uvScale` · `amb` · `sway` · `thin`, `thinColor` | size of the grain (higher = finer; close-up cloth wants 8-14) · less sky light indoors (.6-.8) · bends in the wind · light shines through |

**Small things with nothing of a place in them**: `car('sedan' \| 'hatch' \| 'pickup' \| 'van')` `bike()` `stool()` `table()` `pot()` `crate()` `bin()` `bag()` `cone()` `gas()` `ac()` `tank()` `plant('bush' \| 'fern' \| 'grass' \| 'tree' \| 'pine')` with `green(kind, i)` as its tint; `cables(b, from, to, n, { sag, spread, r, seed })`; `grime(b, 'stain' \| 'crack' \| 'tyre' \| 'run', x, z, w, d, { y, k, yaw })` darkens the floor it lies on; for a wall, wrap it in `b.in(x, y, z, yaw, () => …, 1, Math.PI / 2)`. The things a story is about are modelled for that story.

## Dense nature (opt-in)

Reusable in any place; nothing changes unless called.

| call | does |
|---|---|
| `undergrowth({ area: [x0, z0, x1, z1], y, density, avoid, seed })` | dense ground cover (grass, ferns, bushes, stones); start here for a full-looking map |
| `foliage({ kind, count, at: (i, rnd) => [x, y, z] \| null, scale, seed })` | instanced `tree` (fractal branching, one shape per seed) `pine` `bush` `fern` `grass` `reed` `lily`, swaying with the wind |
| `fractalTree(seed, { depth, leaf, leaves })` (smaller `leaf`, more `leaves` for a tree near the lens) · `shade({ at, size, flat, strength })` · `mat(…, { weather })` | branch and leaf geometry · soft contact shade under eaves, stones and plants · rain streaks, grime and lichen |
| `subsurf({ size, seg, level, crease, jitter, seed, mat })` or `({ verts, faces, … })` | cage → Catmull-Clark subdivision surface, smooth shaded; `crease` 0 pebble, 1 soft stone, 2 readable edges; `level` 1 far or small, 2-3 close |
| `softBox({ size, mat, crease, wobble, seed })` | plank, post, frame or block without hard edges |
| `rock({ size, mat, seed, detail, rough, round, strata })` | subdivided cage pushed out of shape by noise: boulder, cliff, masonry stone |
| `pbrProc('rock' \| 'wood' \| 'slate' \| 'moss' \| 'plaster' \| 'concrete' \| 'asphalt' \| 'paver' \| 'brick' \| 'tile' \| 'metal' \| 'rust' \| 'cloth' \| 'turf' \| 'soil')` | colour + normal + roughness maps made in code (no download); `parts.M` wraps them |
| `mat(color, map, { triplanar, moss, damp })` | maps in world space (no UVs needed) · moss on upward faces · dark glossy waterline |
| `waterfall({ top, width, height, out })` · `pool({ size, at, splash })` | falling water · mirror pool at street level |
| `air.beams({ from, to, color, count, strength })` · `air.motes({ beams })` | soft depth-aware light shafts · dust floating inside them |
| `air.puffs({ at, radius, count, rise, size, alpha })` · `air.fireflies({ at, radius, count })` · `air.halo({ at, radius, color })` | mist, spray and smoke lit by sun, sky and lamps · fireflies · glow around a lamp |
| `air.weather('rain' \| 'snow' \| 'dust', { k, color })` | falling drops with splashes, flakes or fine dust around the camera (a `real` place gets it from its variant) |
| `grade({ bloom, threshold, exposure, contrast, sat, vignette, shadows, highlights })` · `grade(null)` | wide bloom, filmic curve and split tone over the finished frame |

## Realism kit (opt-in)

Clear water, bounce light, light through petals, and petals on the wind. Nothing changes unless called. Each one before and after: `assets/example-realism.src.html` (`?tech=refraction|caustics|gi|sss|wind`, `&off=1`).

| call | does |
|---|---|
| `clearWater({ size: [w, d], at: [x, z], depth, color, clarity, waves, caustics, focus, bed, bank, seed })` | pond you can see into: bed, stones and fish bend with the ripples (refraction), sky and shore mirror at a low angle, sunlight nets dance on whatever is under water (caustics). Surface at y = 0; leave the set's ground open there. `bed: false` to model your own bottom, `bank` = metres of shore built around it |
| `clearWater(…).userData.heightAt(x, z)` · `.isWater(x, z)` | height of bed and bank, to stand stones and plants on · true over water |
| `G = gi({ min, max, step, rays, bounces, strength, saturation })` · `gi(false)` | bounce light inside a box: colour from sunlit things tints what is near, covered places go dark. Call after the set, style and lamps are ready |
| `G.bake('night')` · `G.rebake()` | light changed: bake once per name and switch back for free · set changed: bake again |
| `mat(color, map, { thin: 0..1, thinColor, side: THREE.DoubleSide })` | thin leaf, petal, paper or cloth: sun and lamps behind it glow through. For skin and wax keep `wrap` + `sss` |
| `mat(…, { flutter })` | each leaf trembles in the wind, on top of `sway` |
| `blossoms({ at: [[x, y, z, nx, ny, nz], …], color, size, thin, parent })` · `petalGeo({ size, cup })` | one sakura flower instanced over every spot · a single petal |
| `petals({ from: spots, count, wind: [x, z], floor, size, fall, life, kind: 'petal' \| 'leaf', geo, wrap })` or `area` + `height` | petals let go, tumble and side-slip, drift further in gusts, land and rest; `wrap: metres` keeps them falling around the camera, `geo` = a shape of your own |
| `pbrProc('sand' \| 'bark')` | silt, plaster or dry earth with no cracks · cherry bark |

What they are, and are not:

- **Refraction** is screen-space: the scene is drawn once more without the water and looked up along the bent ray. Something outside the frame or hidden behind a stone can't show through the water.
- **Caustics** come from the same waves as the surface (a sheet of 68,000 bent rays), sharpest at one depth set by `focus`, not at every depth. They follow the sun or moon, not lamps. One pond box per scene gets them.
- **Global illumination** is a grid of light probes path-traced on the CPU once, then read by every kit material. It is not real-time: the set is frozen into it, characters and swaying plants receive the light but don't throw any, detail smaller than `step` is lost and light can leak through walls thinner than `step`. No mirror-like bounces.
- **Petals** cast no shadow, and gusts do not follow `ambience({ wind })`; set `wind` to match.

Cost without a graphics card (4 cores, 540×960, `ss` 1, the example's sets): clear water about +1.8 s a frame over `pool`, caustics about +1.5 s (fixed, does not grow with frame size), `gi` about 1 s once per page load and nothing measurable per frame, `thin` about +2 s with 5,000 flowers in view, 2,200 petals about +1 s.

## Characters — `makeCharacter(opts)` → rig

| option | values (default) |
|---|---|
| `rig` | `human` `chibi` `block` `paper` `psx` (human) |
| `body` | `psx` only: `male` `female` (male) |
| `skin` `hair` | colours (`#dca47c`, `#3a2618`) |
| `top` / `topColor` | `vest` `shirt` `suit` `hoodie` / colour (`vest`, `#1fa89a`) |
| `sleeve` `pants` `shoes` | colours |
| `hat` / `hatColor` | `hard` `cowboy` `cap` `none` / colour |
| `moustache` `belly` | booleans |
| `height` `scale` | height in world units, hat included: default 1.7 in a `real: true` place, 2.5 in a retro one; extra multiplier 1 |
| `look` | `smooth` or `pixel` (`human` and `chibi`): fixes the body and face drawing. Default: the style decides (characters.md "Two looks") |
| `sleeves` | `long` or `short`, smooth `human` only (long for `suit` and `hoodie`) |
| `eyes` | eye colour of the smooth face (`#4a2c1a`) |

Every rig also gets a soft contact-shadow blob under its feet. Rig methods: `.at(x, z, yaw)` · `.pose(name, t)` · `.face(kind)` · `.talk(bool)` · `.look(-1|0|1|[x, y, z]|null)` (eye direction, or the side a world point is on; null = expression default) · `.act(T, [[t, pose, face?], …], { mass })` (weighted pose changes) · `.carry(prop, { hand, use, at })` (held prop faces the right way) · `.reach(hand, point)` (IK). Option `name: 'hero'` lets captions drive talking. Joints for custom moves: `rig.hips, torso, headPivot, L/R.arm.sh/el, L/R.leg.hp/kn` (set rotations after `pose()`).

Poses `kit.POSES`: idle walk run point wave laugh shocked smug angry sad sit type cheer fall (`fall`: t = seconds since it started).
Faces `kit.FACES`: idle smug happy laugh shocked angry sad think wink. Faces animate by themselves in `render(T)`: blink every ~3.3 s; while `talking`, the mouth cycles through `kit.MOUTHS` (closed small open wide oo) ~10×/s and the head nods.

### Imported characters — `kit.actor(ASSETS.x, opts)` → actor
Rigged, animated GLB characters from `char:` assets (`scripts/cc0.py import-character`). Options: `anims` (more `char:` assets whose clips drive it by bone name) · `clips` ({ idle, walk, talk, … } → clip names) · `act` ([[t, key], …], posed every frame) · `at` `yaw` `height` (1.7 in a `real: true` place, else 2.5) `name` `blend` (0.25 s) `inPlace` (true) `color`. Methods: `.act(T, steps)` · `.pose(T, key, t0)` · `.root` · `.clips`. Details: "CC0 characters" in characters.md.

### Dialogue → lip-sync
Caption entries in `SHOTS[].caps` can be a string (narration, nobody talks) or `{ who: 'hero', text: '…' }`. `runShots()` sets `talking` on the rig whose `name` matches, for the first 85 % of that caption's slot, and returns `{ caption, who }`. With real voice audio, set `rig.talk(amplitude > threshold)` yourself each frame instead.

## Props (`kit.props`)

| call | returns |
|---|---|
| `pipe(segments, color, radius)` | `.setPath([[x,y,z], …])` (segments+1 points) every frame; `.m` material (tint via `.m.uniforms.color.value`) |
| `sign(text, {w,h,bg,fg,post,y})` | group; `.set(text)` redraws |
| `thermometer({start,min,max,unit})` | group; `.set(deg)` |
| `phone({size, color, screen})` | group, screen on local +z, `grips`; hold it with `rig.carry(phone, { use: 'look' })` |

## Helpers

`mat(color, map, {unlit, glow, side, amb})` (`amb` < 1: less sky light, for interiors) · `tex(w, h, draw(g,w,h), repeat)` · `box(w,h,d,m,x,y,z,parent)` · `cyl(rTop,rBot,h,sides,m,x,y,z,parent)` · `plane(w,d,m,x,y,z,[repU,repV],[segX,segZ])` · `part(geo,m,x,y,z,parent,{noOutline,smooth})` (faceted + toon outline) · `joint(x,y,z,parent)` · `rnd()` · `sstep(a,b,x)` · `TX` (sand snow grass dirt asphalt rock tiles wood sidewalk windows windows2 hazard screen sky).

`detail` — set-dressing helpers for the old looks (chamfered `box`, `wallTex`, `window`, `door`, `trimRoom`, `wire`, `prop`, `scatter`, `merge`); see scenes.md "Old looks".

`glow: true` makes yellow texture pixels (windows) ignore light and fog — night cities.

`dof({ amount, focus })` — depth of field override for the whole clip (`amount` 0..1, `focus` rig name | `[x,y,z]` | distance; `null` clears). Without it each shot focuses on its `look` target at the style's `dof` strength; shots can set `focus` / `dof` themselves. Gather blur in the post pass: sharp subject edges, no halo, skipped in pixel styles.

## Extending in the page

New things live in the clip's own page, so the clip builds the same on every computer and after every update.

```js
// a style: start from the nearest one, then kit.applyStyle('dusk')
kit.STYLES.dusk = { ...kit.STYLES.real, label: 'DUSK', sat: .95, shTint: [.8, .85, 1.15] };
// a pose: the nearest one, then turn the joints, in frameAt after rig.act() / rig.pose()
hero.act(T, [[0, 'idle']]); hero.L.arm.sh.rotation.x = -1.2; hero.L.arm.el.rotation.x = -1.4;
// a part or a prop: kit.parts.proto('crate', c => { … }) set down with b.use(…) in PLACE ("Building parts" above)
```

Joints: `hips`, `torso`, `headPivot`, `L`/`R` `.arm.sh` (shoulder), `.arm.el` (elbow), `.leg.hp` (hip), `.leg.kn` (knee). A pose resets them all, so set yours after it, every frame.

## Extending the kit (only in a clone of the repository, when the task is to change Vibe Studio itself)

- **Place**: not in the kit. It belongs to its clip's page (references/scenes.md). A part that is useful anywhere goes into `assets/sets/00-parts.js`.
- **Prop**: add to `props`, build into `world`, return a group with a `.set()` if it animates.
- **Pose**: add a `case` in `pose()`; reset is automatic; use `h = r.hipY` for heights.
- **Face**: add an entry to `EXPR` `{ brow, eyes, mouth, look?, flush? }`; new layer shapes go in the brow/eyes/mouth tables of `drawFace()` (16×16 grid; brows row 2–5, eyes ~row 5, mouth ~row 12–15).
- **Lighting for a place**: return `light: { sun:[x,y,z], sunColor, sky, ground }` from its function.
- **Style**: add a row to `STYLES` (incl. shadow/pcf/spec/smoothN/key/fill); for a new colour treatment add a `post` id and a branch in the post fragment shader.
- **Rig**: add a branch in `makeCharacter` that creates the same joint names.

## Aspect, center-safe and lint
- `kit.run({ …, protect: '9:16', lint: false })`: `protect` composes every `shot:` inside that ratio's middle strip (also `?protect=9:16`, or per shot `shot.protect`); `lint: false` turns off the `[vibe-lint]` warnings.
- `kit.lintShots(SHOTS)` → array of warning strings (30° rule, 180° line, eyeline match) for composed shots; silenced per shot by `jump`, `cross`, or `scene: true` (180° check restarts).
- `kit.ratio('16:9')` → 1.777…; `shot.eyes` (eye line from the top), `shot.room: 'short'` (short-sided), see camera.md.

## Keyframes (`kit.keys`)
- `kit.keys({ t: { channel: value, ease, anticipate, arc, settle }, … }, { mass, squash, lean, smooth, ease })` → track with `.apply(obj, T)`, `.at(T)`, `.value(channel, T)`, `.pos(T)`. Channels: `pos` / `x y z`, `yaw` (or `'path'`), `rx rz scale visible`, rigs: `pose face look`, props: `set`.
- Shot entry `keys: track | { t: { pos, look: [x,y,z] | 'rig', lens, fov, roll, shake } }` keys the camera for that shot.
- `kit.EASE` (names), `kit.MASS` (`light` .4, `normal` 1, `heavy` 2.5). Full guide: references/animation.md.
- `kit.walkable(obj)` marks a mesh or group as ground for procedural feet; `kit.groundAt(x, z)` → its height (street = 0). `kit.props.stairs({...})`, `kit.props.ramp({...})` build walkable ones (references/animation.md).
- Night light: `kit.lamp({ pos, color, intensity, range, dir, cone, shadow, bulb, beam })` → lamp (max 8), `kit.lamps`, `kit.updateLamps()`, `kit.clearLamps()`; `kit.wet({ amount, puddles, ripples })` / `kit.wet(false)`; variants `'rain'` (rainy night) and `'night'` light the place's lamps (references/styles.md "Night, lamps, rain and wet streets").
