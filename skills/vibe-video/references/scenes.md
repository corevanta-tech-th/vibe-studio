# Places

The kit ships no ready-made locations. Every clip builds its own place from its story, so two clips never share a street. What they share is the standard: [realism-checklist.md](realism-checklist.md). (`kit.buildScene('soi')` still exists as the stage for the technique demos and the tests. Don't start a clip from it, and don't copy a place out of an `example-*` page.)

## Place card

Write this before any code, next to the clip as `<clip>.place.md`. Fifteen lines are enough. Every answer comes from the story: who lives or works here, what just happened, what the light has to say.

```
# Place card: <name>
- Where: <the exact spot, not the category: "the loading dock behind a closed ice factory in Mahachai", not "a factory">
- Era, wealth: <when it was built, who pays for repairs>
- Time, weather: <clock time, sun direction, air>
- Palette: <4-5 hex colours with a name each; one is the accent>
- Materials: <what the big surfaces are made of, and their condition>
- Three landmark things: <things only this place has; at least one is in every wide shot>
- Near / middle / far: <what stands at each depth>
- Worn: <where paint, metal and floor are worn, and by what>
- Moves: <what the wind, water or machines move>
- Techniques to show: <checklist number → shot; filled in once the shot list exists>
- Checked: <after the contact sheet: seen / not here / missing, with times>
```

**Not the same as last time.** Read the earlier cards in the working folder first. The new place differs from each of the last five in at least three of: kind of place, time or weather, palette, layout (what the camera looks along), landmark things. A second market is fine when it is a floating one at dawn; a second market with the same row of stalls and new signs is not.

## Writing the place

A place is a function in the page. `assets/clip-page.html` is an empty page to write it in.

```js
const PLACE = (variant, k) => {                      // k is the kit; variant 'day' | 'golden' | 'night' | 'rain' | 'snow'
  const P = k.parts, { R, C, L, B, M } = P, b = P.builder();
  // …ground, structure, things, plants, air (the order below)…
  b.flush({ name: 'place' });                         // draws everything that was put into b
  return { real: true, fog: '#d3dce4', outdoor: true, light: { sun: [-.3, .8, .5], sunColor: '#fff0d8', sky: '#c3d6f2', ground: '#8f8578' },
           lamps: [{ pos: [x, y, z], dir: [0, -1, 0], cone: 70, intensity: 6, range: 7, color: '#ffc98a', bulb: false }], shadowLamp: 0, spots: { bench: [5.6, -1] } };
};
PLACE.setName = 'forest';                             // nearest kind, for wind, birds, footsteps and ambience sound: city | office | forest | canyon | site
kit.buildScene(PLACE, 'golden'); kit.applyStyle('real');
```

`real: true` is what makes it look real: graded sky with a sun and layered cloud, real falling rain and snow, light balance and colour grade for each variant, street lamps with a soft halo. Leave it out only for a place drawn in an old look. `kit.grade({...})` in the page overrides the automatic grade.

**Order of work.** Finish each layer before the next one, and look at a still after 2, 4 and 6.

1. **Ground.** `kit.plane(w, d, M('soil' | 'turf' | 'asphalt' | 'paver' …), x, y, z, [1, 1], [segX, segZ])`, then move its vertices: camber, ruts, a dip towards the ditch. The edge of a path or a field is never a ruler line. Big rock: `kit.rock({ size, strata: true })`.
2. **Structure** at true size (door 2.1 m, storey 3 m, step 17 cm, seat 45 cm; people come out 1.7 m by themselves in a `real: true` place, `height` for a child or a tall one), put together the way it is built: boards nailed one by one, sheets of iron overlapping on rafters, posts on footings. Cut the openings out; don't paint windows on a wall.
3. **Trim and joints**: frames, sills, skirting, brackets, bolts, pipes, cables. This is where a rounded edge catches light.
4. **The three landmark things**, modelled with the most care. They carry the close shots.
5. **Things people use and leave behind**, in depth: near the lens, around the action, along the back. Repeat small things with a loop and vary turn, size and tint.
6. **Wear**: `peel`, `weather`, `moss` on the materials; `P.grime` under and around everything that stands on the floor.
7. **Plants**: `kit.foliage` with several seeds, `kit.undergrowth` for cover; keep walk lines in `avoid`.
8. **Light and air**: lamps as visible objects, `kit.air.beams` through the gap that is there, `kit.gi` around the place where the action is (call it in the page after `applyStyle`).

**Things that go wrong**

- Painted wood: use `M('plaster', colour, { peel, peelColor: <wood colour> })`. `M('wood', …)` brings its own brown, so a cream or green on it turns nearly black; keep it for bare wood and give it a light colour (`#d8c8ae`). It is drawn as planks about 29 cm wide with dark gaps: raise `uvScale` on narrow staves, or draw them with `P.art`.
- `M('rust', …)` is strongly red on small round things. Use `P.dark()` for bolts and brackets.
- Put a bracket or a leg 1-2 cm into what it is fixed to, or it floats.
- A close shot needs something behind it 3-8 m away, or depth of field has nothing to soften.
- `golden`, `night` and `rain` set their own sun; the `sun` and `sunColor` a place returns count for `day`. Change it afterwards with `kit.U.uLight` and `kit.U.uSunColor`.
- Anything that moves in the clip goes into its own group, `b.flush({ parent: group })`, with `stick: 1` on its materials.
- Look along the place, not at it: a line that runs away from the camera (rail, eave, canal, shelf) gives depth in 9:16.
- Up to about 1.5 million triangles and 900 draws stay workable without a graphics card (3-5 s a frame at 540×960).

The parts, materials and their options are listed in [api.md](api.md) "Building parts".

## Camera shots

For raw `cam`/`look` shots around a 1.7 m person (the default in a `real: true` place). For the 2.5-unit people of a retro place multiply by 1.5. Composed `shot: {...}` frames need none of this: they measure the rig.

| shot | offset from character (x, y, z), metres | use |
|---|---|---|
| follow ¾ front | (1.5, 1.3, 3.0) | default walking |
| low hero | (-0.3, 0.35, 1.8), look at head | reactions, faces |
| high behind | (3.7, 3.1, -3.4) | where we are, scale; second shot or later |
| wide establishing | (0, 8, -17) slow dolly forward | shows the place once the hook has landed; never the first shot of a vertical clip |
| macro prop | 0.4 from the prop, fov 35 | detail (thermometer, crack) |
| whip pan | rotate yaw 70–90° in 4–6 frames between two shots | transition |

A camera that follows is a `keys` track, or a point computed from `T` (the rig's position a moment ago), never "a bit closer every frame": each frame is drawn on its own, so a per-frame lerp gives a different picture in every render. Cuts are shot boundaries.

## Shot list format (write before building)

```
#  sec   shot            action                         caption words
1  0–2   cu, low         smug face, wrench in hand      "This engineer..."
2  2–5   wide            canyon, the pipe is crooked    "...builds it crooked"
3  5–7   whip → rival    rival angry face, steam        "His rival laughs"
```

Each row → one entry in `SHOTS` (`{t:[a,b], cam:[from,to], look:[from,to], whip, shake, caps:[…]}`) and the matching branch in `frameAt(T)`.

Depth of field follows each shot's `look` target automatically. Per shot: `focus: 'aunt'` (rig name → its head), `focus: [x, y, z]` or `focus: 6` (distance), and `dof: 0` (sharp, e.g. wide establishing shots or signs to read) up to `dof: 1` (strong close-up). Whole clip: `kit.dof({ amount, focus })`; `null` clears a field. Per-shot animation: `focus: [from, to]` racks focus over the shot (each end a rig name, a point or a distance), `dof: [a, b]` opens/closes the blur, and `rack: [t0, t1]` (clip seconds) times both — e.g. `{ focus: ['rival', [0, 1, 7.5]], rack: [4.0, 4.2], dof: 1 }` pulls focus to the hit as it lands.


## Environment life (automatic)

The wind sways plants, cloth and cables in gusts; clouds drift and their shadows cross the ground; dust floats in the light; birds pass; the `snow` and `rain` variants snow and rain. `setName` picks the mix: `forest` adds falling leaves and, at night, fireflies; `canyon` and `site` add blowing dust; `office` is still air. Everything is a function of time, so renders are repeatable.

Tune it with `kit.ambience({ wind: 1.5, clouds: .5, birds: 8, motes: 1, leaves: 1, fireflies: 1, wisps: 1, snow: 1, rain: 1 })` (0 = off). It can be called after `buildScene` (it replaces the current ambience) or before it (it applies to the next place). `kit.ambience(false)` before `buildScene` turns the whole system off. Materials take `mat(color, map, { sway: 0..1 })` to bend in the wind.

Where a hit lands, give the ground something to break: `kit.impact` leaves a scar (soot + cracks), runs dust along the ground and kicks up broken stone, which only read on a ground that already has some texture.

## Old looks (only when asked for by name)

For a clip in `ps1`, `n64`, `toon` and the like, the older helpers still work: `kit.box`, `kit.cyl`, `kit.TX` pixel textures, `kit.dress({ ground, area, avoid, kinds: ['stains', 'cracks', 'litter', 'pebbles', 'tufts'] })` and `kit.detail`. Don't use them in a realistic place.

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
