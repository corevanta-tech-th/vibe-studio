# Scene kits

Built-in: `kit.buildScene('canyon'|'city'|'office'|'forest'|'site', 'day'|'night'|'snow')`. Recipes below describe what each contains and how to add new ones (`SCENES.name` in kit.js). Every set = subdivided ground + 2–4 large set pieces + repeated props in a loop + fog, ~200 long on z.

## soi — Thai shophouse street
Road x −3.6..3.6 (green lanes at ±4.25, kerb ±4.9..6.4), shophouse fronts at x = ±6.4, units 4 m wide along z from −70 to 70, 3–5 floors.
Ground floor = open shop (shelves, goods, rolled shutter), Thai sign at y 3.2–4.1 (12 shop names cycle), balconies + railings + AC units above, poles and wires on the left, parked cars and motorbikes.
Shop at z≈0 on the right sells ข้าวมันไก่. Characters ~1.7 m (`height: 1.7`) read best against 3.1 m floors. Best look: `soft` + `golden` + `paper`.

## Texture recipes (`tex(w, h, draw, repeat)`; built ones are in `kit.TX`)

| surface | size | recipe |
|---|---|---|
| sand / dirt | 64² | base colour + 160 random 1–3 px dots from a 6-colour palette |
| rock strata | 32×64 | 4 px horizontal bands cycling 8 oranges/reds + dark streaks |
| asphalt | 64² | `#3a3a3e` + grey speckles; road lines as separate thin boxes |
| brick | 32² | 8×4 px bricks offset every other row, 1 px mortar |
| grass | 64² | greens + darker 1×2 blades |
| wood floor | 32×64 | vertical planks 8 px, 1 px seams, grain streaks |
| tiles | 32² | 16 px squares, 1 px grout |
| snow | 64² | `#e8eef5` + pale blue dots |
| vest / shirt | 16² | flat colour + 2 px stripes |

Scale UVs on big geometry (`uv.setXY(i, u*10, v*65)`) instead of using big textures.

## Kits

**Desert canyon** (template): sand ground 40×260; two rock-strata walls 6×22×260 at x ±13 tilted ±0.06; pipeline cylinder (8 sides) on box supports every 6; orange joint rings; power poles every 14; box cacti. Variant: snow = swap sand→snow texture + fog `#cfd8e3`, same geometry.

**City street**: asphalt road 12 wide + sidewalks (boxes 0.15 high); buildings = boxes 6–14 wide, heights 8–30, window texture (grid of lit/unlit 2 px squares); street lamps (thin cylinder + box head); cars = 3 boxes (body, cabin, wheels as 8-sided cylinders). Night: fog `#1b2440`, windows emissive.

**Interior / office**: room = 5 inward-facing planes (floor tiles/wood, walls flat colour + baseboard box); desks = box top + 4 legs; chairs = seat + back + 5-star base; monitors = thin box with emissive screen texture; ceiling light panels emissive. Keep the camera inside (near 0.05). Fog off or very far.

**Forest**: grass ground; trees = 6-sided trunk cylinder + 2–3 stacked cones (6 sides) in 2–3 greens, random scale 0.7–1.4; rocks = icosahedron detail 0 scaled; path = dirt strip plane slightly above ground. Fog green-grey near 8.

**Construction site / factory**: dirt ground, steel beams (thin boxes), cranes (box lattice), barrels (8-sided cylinders), hazard stripes texture (yellow/black 4 px diagonals), fences (thin boxes).

**Story props**: `kit.props.sign('RECORD SPEED')`, `kit.props.thermometer()`, `kit.props.pipe()` — animate their values from time so frames stay code-driven.

## Camera shots

| shot | offset from character (x, y, z) | use |
|---|---|---|
| follow ¾ front | (2.2, 1.9, 4.4) | default walking |
| low hero | (-0.4, 0.5, 2.6), look at head | reactions, faces |
| high behind | (5.5, 4.5, -5) | establishing / scale |
| wide establishing | (0, 12, -25) slow dolly forward | open each act |
| macro prop | 0.6 from the prop, fov 35 | detail (thermometer, crack) |
| whip pan | rotate yaw 70–90° in 4–6 frames between two shots | transition |

Camera lerp 0.08 per frame for smooth follow; hard switch for cuts.

## Shot list format (write before building)

```
#  sec   shot            action                         caption words
1  0–3   wide establish  canyon, pipe, hero walks in    "This engineer..."
2  3–5   low hero        smug face                      "...builds it crooked"
3  5–7   whip → rival    rival angry face, steam         "His rival laughs"
```

Each row → one entry in `SHOTS` (`{t:[a,b], cam:[from,to], look:[from,to], whip, shake, caps:[…]}`) and the matching branch in `frameAt(T)`.

Depth of field follows each shot's `look` target automatically. Per shot: `focus: 'aunt'` (rig name → its head), `focus: [x, y, z]` or `focus: 6` (distance), and `dof: 0` (sharp, e.g. wide establishing shots or signs to read) up to `dof: 1` (strong close-up). Whole clip: `kit.dof({ amount, focus })`; `null` clears a field. Per-shot animation: `focus: [from, to]` racks focus over the shot (each end a rig name, a point or a distance), `dof: [a, b]` opens/closes the blur, and `rack: [t0, t1]` (clip seconds) times both — e.g. `{ focus: ['rival', [0, 1, 7.5]], rack: [4.0, 4.2], dof: 1 }` pulls focus to the hit as it lands.


## Environment life (automatic)
Every set comes alive without code: wind sways trees, bushes, cacti and overhead wires in gusts; clouds drift across the sky and their shadows slide over the ground; dust and pollen float in the light; birds glide and flap overhead; leaves fall in the forest, fireflies come out at night, dust or snow blows along the ground in the canyon and on the site; the `snow` variant snows. Everything is a function of time, so renders are repeatable.
Tune it with `kit.ambience({ wind: 1.5, clouds: .5, birds: 8, motes: 1, leaves: 1, fireflies: 1, wisps: 1, snow: 1, rain: 1 })` (0 = off). It can be called after `buildScene` (it replaces the current ambience) or before it (it applies to the next set). `kit.ambience(false)` before `buildScene` turns the whole system off. Materials take `mat(color, map, { sway: 0..1 })` to bend in the wind.

## Dress pass (automatic) — ground breakup and edge dressing
A set built from big flat planes reads as a placeholder however good its buildings are. Every built-in set now gets a seeded **dress pass** on top: worn patches, stains, cracks and litter on the ground (decals), pebbles, grass tufts along every edge, and mid-size anchors (forest: ferns, shrubs, logs, stumps, flowers, path stones and leaf litter · canyon: talus, rock clusters, dry shrubs, cracks · city / soi: manholes, grates, road patches, gutter litter, kerb bins, hydrants, benches, planters, cones · site: rubble, pallets, rebar, tyre tracks · office: keyboards, papers, mugs, books, bins, posters, whiteboard, rug). It is merged into a few draw calls and kept off the paths where characters walk.
- Level: `kit.buildScene(name, variant, { detail: 0 | 1 | 2 })` (default 1; 2 ≈ double density). Open the page with `?detail=0` to compare before / after. What it added: `kit.sceneInfo().dress`.
- Custom sets get the same layer with `kit.dress({ ground: '#hex', area: [x0, z0, x1, z1], avoid: [[x, z, r], …], kinds: ['stains', 'cracks', 'litter', 'pebbles', 'tufts'], detail })` at the end of the set function. Put every walk line and standing mark in `avoid`.
- Where a hit lands, give the ground something to break: `kit.impact` leaves a scar (cracks + scorch) and kicks debris, which only read on a ground that already has some texture.

Rubric for any set (the clip-reviewer checks it): **ground breakup** (no flat colour wider than ~3 m in shot) · **edge dressing** (tufts / litter / kerb wear where ground meets walls, paths and kerbs) · **mid-size anchors** every few metres (things knee-to-waist high that give scale) · **depth layers** (something near the camera, the action, and a busy background) · **story props** where the characters stand · paths and marks kept clear.

## Custom sets

`kit.buildScene` also takes a function, so a new location can live in the page without touching `kit.js`:

```js
const CAFE = (variant, k) => {                 // k is the kit (box, cyl, plane, part, mat, tex, TX, world, walkable, props, rnd, detail…)
  k.plane(30, 30, k.mat('#6b5a4a', k.TX.tiles), 0, 0, 0, [8, 8]);
  k.box(12, 4, .3, k.mat('#d8cfc0'), 0, 2, 6);
  return { fog: '#b9b0a4', outdoor: false, lamps: [{ pos: [-1, 3.2, 1.5], dir: [0, -1, 0], cone: 50, intensity: 14, range: 9 }], shadowLamp: 0,
           spots: { table: [-1.2, 2] } };
};
kit.buildScene(CAFE, 'night');
```

Everything a built-in set gets works the same: variants (`day` `golden` `night` `rain` `snow`), returned `light`, `lamps` (lit at night and in rain, `shadowLamp` casts shadows), wet ground in rain, ambience. In the vibe-studio plugin the `set-builder` agent builds and tests these for you.

### Detail pass (`kit.detail`)

A set of plain boxes reads as a placeholder. Build it in layers and finish each one: structure → architectural trim → furniture from parts → story props → surface wear → practical lights. `kit.detail` has a helper for each layer. Every call takes `{ x, y, z, yaw, parent }` (default parent `world`) and returns what it built.

| call | builds |
|---|---|
| `box(w, h, d, mat, { r })` | box with chamfered edges (`r` = chamfer, default 12 % of the smallest side): counters, tables, shelves, frames |
| `bevelGeo(w, h, d, r)` | the chamfered geometry alone |
| `wallTex(color, { damp, stains, cracks, repeat })` | worn wall texture: mottled base, damp band at the bottom, stains, hairline cracks |
| `window({ w, h, panes, frame, frameColor, glass, transom, sill, lit, daylight })` | frame, mullions, transom, recessed glass and sill, facing +z; `lit` glows at night, `daylight` shows a bright sky |
| `door({ w, h, color, frameColor, handle })` | frame, panelled slab and handle, facing +z, standing on y = 0 |
| `trimRoom({ w, d, h, x, z, color, cornice })` | skirting board and cornice around the inside of a room |
| `wire(a, b, { sag, r, color })` | cable between two points, sagging by `sag` (pendant lamps, power lines) |
| `prop(name, o)` | story props (seeded): `books` `bottles` (`n`), `plant` (`size`, `pot`), `crates` `boxes` (`n`), `poster` `frame` (`w`, `h`), `bin`, `mug` (`color`) |
| `scatter({ area: [x0, z0, x1, z1], n, make(i), gap, avoid: [[x, z, r]], y, yaw, parent })` | places `n` objects from `make(i)` at random, `gap` apart and clear of `avoid` |
| `merge(group)` | joins every static mesh under `group` into one mesh per material: same picture, far fewer draw calls (60 café chairs and tables → 11). Keep anything that moves out of the group |

```js
const D = k.detail, IN = { amb: .7 };
const wallM = k.mat('#fff', D.wallTex('#e9dcc3', { repeat: true }), IN);
D.trimRoom({ w: 7.8, d: 9.8, h: 3.2, color: '#5a4030' });
D.window({ x: -3.88, y: 1.6, z: 0, yaw: Math.PI / 2, w: 1.5, h: 1.9, panes: 3, lit: variant === 'night', daylight: variant !== 'night' });
D.door({ x: 2.6, z: -4.88, color: '#6b4a32' });
const deco = new THREE.Group(); k.world.add(deco);
D.box(3.6, 1, .7, k.mat('#fff', k.TX.wood, IN), { parent: deco, y: .5, r: .03 });        // counter
D.prop('bottles', { x: -2, y: 1.62, z: -4.75, n: 6 }); D.prop('plant', { x: -3.5, z: 4.4, size: 1.6 });
D.scatter({ area: [-3, 2, 3, 4], n: 6, gap: 1.2, make: () => D.prop('boxes', { n: 2, parent: deco }) });
D.wire([-2, 3.2, -3.4], [-2, 2.25, -3.4], { sag: 0 });
D.merge(deco);
```

Density check before you test: skirting and cornice · framed windows and doors · chamfered furniture built from parts · something on every visible surface · props in the corners · worn walls · a floor texture at real scale (planks 15–20 cm) with a rug or mat · visible light fixtures · a Thai sign or menu · cables where a real place has them.
