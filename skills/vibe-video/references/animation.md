# Animation: keyframes and weight

Motion in a page is keyed with `kit.keys()`. The 12 principles of animation (Thomas & Johnston, *The Illusion of Life*, 1981) are built into it, so things move as if they have mass instead of sliding between numbers.

## kit.keys

```js
const HERO = kit.keys({
  0:    { pos: [1, 0, -6], yaw: 'path', pose: 'walk' },
  3:    { pos: [1, 0, -1.2], ease: 'cruise' },        // walk at constant speed, stop; the body pitches past and settles
  3.05: { pose: 'idle' },
  6.2:  { pos: [1, 0, -1.2] },
  6.85: { pos: [1, 0, .2], arc: .55 },                 // hop: crouch before, gravity arc, squash on landing
}, { mass: 'normal' });

function frameAt(T) { HERO.apply(hero, T); CRATE.apply(crate, T); … kit.runShots(SHOTS, T); }
```

- **Times are clip seconds.** Channels are sparse: a channel tweens between the keys that set it and holds before the first and after the last.
- **Channels.** `pos: [x,y,z]` (or `x`, `y`, `z`), `yaw` (radians, or `'path'` to face the direction of travel), `rx`, `rz`, `scale` (number or `[x,y,z]`), `visible`; for rigs also `pose`, `face`, `look`; `set` calls a prop's `.set()` (thermometer degrees, sign text). Numbers and arrays tween; strings step at their key.
- **`.apply(obj, T)`** drives a rig (from `makeCharacter`), a prop with `.set()`, or any `THREE.Object3D`. `.at(T)` returns the values without applying them.
- **Per-key options.** `ease` (into this key), `anticipate: 0–1` (wind up the other way first), `arc: metres` (hop or throw), `settle: false` (stop dead, mechanical).
- **Track options.** `mass`, `squash: 0–1`, `lean: 0–1`, `smooth: true` (Catmull-Rom curve through 3+ keys, for camera paths and flight arcs), `ease` (default for every key).
- **Deterministic.** Every value is a pure function of `T` (the springs are re-simulated from the keys), so `check.py`, `render.py` and scrubbing all show the same frame.

### Eases

| ease | use for |
|---|---|
| `inOut` (default) | most moves: slow out of the start, slow into the end (slow in / slow out) |
| `heavy` | heavy things: a long slow build, then a firm stop. Default with `mass: 'heavy'` |
| `light` | light things: snappy start, soft landing. Default with `mass: 'light'` |
| `cruise` | walking, driving: short ramps and constant speed in between, so the walk cycle's feet don't slide |
| `fall` | anything dropped: speeds up all the way down (gravity) and lands with a squash |
| `in` · `out` · `linear` · `back` · `bounce` · `elastic` · `hold` | as named; `hold` jumps at the key |

### Camera keys

A shot can be keyed instead of composed: `{ t: [8, 10], keys: kit.keys({ 8: { pos, look, lens }, 9: { pos }, 10: { pos } }, { smooth: true }) }`. `look` is `[x,y,z]` or a rig name (follows its eyes). Also `lens` (mm), `fov`, `roll` (degrees) and `shake` (key it up at an impact and back to 0). A plain object works too (`keys: { … }`). Depth of field focuses on the keyed `look`.

Use a held or keyed camera, not a composed `shot:`, for jumps, falls and anything whose movement is the point: a composed shot re-frames on its subject every frame and cancels the motion out.

## Procedural walk and run (feet locked to the ground)

**Experimental, off by default.** Turn it on per track with `kit.keys({...}, { gait: true })`; without it rigs use the classic timed `walk` / `run` poses (ease walks with `cruise` to limit foot sliding). Stairs, ramps and `kit.walkable` ground also need `gait: true`, since the gait is what finds the ground.

With `gait: true`, a rig driven by `kit.keys()` (chibi, human, block; not paper) walks by itself: key only where it goes, and the legs follow.

- **Phase from distance, not time.** Speed = step length × cadence, so the legs advance exactly as far as the body travels. A planted foot doesn't slide (measured: under 0.05 m/s while planted, against 1.9 m/s with the old timed cycle).
- **Step length and cadence from speed and leg length** (Froude number `F = v² / (g·L)`). Short legs take short quick steps; long legs long ones. Below F ≈ 0.4 it walks (stance ≈ 60% of the cycle, double support, no flight); above 0.6 it runs (stance ≈ 36%, a flight phase with both feet off the ground); in between it blends.
- **Footprints and IK.** Each foot lands ahead of the body, stays planted (exact 2-bone IK: hip → knee → ankle, knee forward) while the body passes over it, then swings to the next footprint. **Soft IK** eases the leg into full extension, so the knee never snaps straight and pops back.
- **The swing.** The heel peels up and the knee folds first (lift peaks about a third of the way), the foot reaches forward later and lands softly; going up a step the foot rises before it reaches over the edge.
- **Ankles and feet.** Every rig (except paper) has an ankle joint: a planted foot stays flat on the ground (tilted to a ramp's slope) while the shin rolls over it; the heel peels off at the end of stance, the toe points down after push-off and lifts slightly before the heel lands.
- **Pelvis.** A smooth bob locked to the gait phase: full height over the planted foot (knee nearly straight), lowest in double support, about 4 cm for an adult (`0.5 × (L − √(L² − (step/2)²))`); runners rise in flight. It never comes from a per-frame maximum, so it can't jump.
- **Starts and stops.** The first step swings from where the foot stood; on a stop the trailing foot takes a finishing step under the body, and footprints never land beyond where the body comes to rest.
- **Arms and chest.** Arms counter-swing the legs (wider with speed, shorter with bent elbows in a run), the chest twists against the hips.
- **What you key.** `pos` (and `yaw: 'path'`), plus `pose: 'walk'` or `'run'` as a hint for the arms; an upper-body pose (`wave`, `point`, `laugh`…) keeps its arms while the legs walk. `sit`, `type` and `fall` switch the gait off; `{ gait: false }` on the track turns it off entirely.
- **Stairs, ramps and platforms.** Build them with `kit.props.stairs({ x, z, yaw, steps, rise, run, width, landing })` and `kit.props.ramp({ x, z, yaw, length, height, width })`, or pass any mesh or group to `kit.walkable(obj)`. Key the path at ground level (no `y`); the body rises with the ground (smoothed over ±0.3 m, so stairs feel like a slope to the pelvis), each foot lands on the surface under it, footprints slide off step edges onto the tread, and a swing going up lifts first and clears the next step. `kit.groundAt(x, z)` reads the height. Measured on 15 cm steps and a 25% ramp: planted feet don't slide; the deepest a foot grazes a step while lifting off is 1.7 cm; a stance ankle rises at most 5 cm where the leg can't reach (heel-off). On stairs the step length becomes the tread depth (one tread per step, as people climb), so **key the climb slower: about 0.5 m/s** — the page warns (`[vibe-lint] … climbs stairs at … m/s`) above 2.6 steps a second. Chibi legs climb 15 cm steps with deep knee bends; use 10–12 cm rises for chibis.
- **Walk speeds that read well:** stroll 0.8–1.2 m/s, walk 1.3–1.6, brisk 1.8, jog 2.5–3, run 4+ (chibi legs are short, so a chibi starts to run near 1.6 m/s).

## Weight

Weight is not one setting. It comes from timing, slow in and out, arcs, anticipation and follow-through working together. Two identical objects read as different weights through timing alone. `mass` sets all of them at once:

| | `light` (0.4) | `normal` (1) | `heavy` (2.5) |
|---|---|---|---|
| default ease | `light`: snappy | `inOut` | `heavy`: slow to get going, firm stop |
| follow-through after a 2 m move | small, quick (settles in ~0.3 s) | medium | damped: one push past, no wobble (a thud) |
| squash / stretch | strong (0.8) | 0.4 | almost none (0.12): rigid |
| rig lean | on | on | on, slower spring |

A number works too (`mass: 1.6`).

**Rules that make it read:**

1. **Heavy is slow to start and slow to stop, light is quick.** A heavy thing needs more force to move and more time to change direction. Give a crate twice the time a ball gets for the same distance.
2. **Gravity does not care about mass.** Dropped from the same height, a crate and a ball land together. Fall time from `h` metres: `t = √(2h / 9.8)`; 1 m ≈ 0.45 s, 2 m ≈ 0.64 s, 4 m ≈ 0.9 s. Use `ease: 'fall'`. What differs is the landing: the crate thuds and stays (camera `shake`), the ball squashes and bounces.
3. **Bounces get lower and shorter.** The air time of a hop of height `h` is `2√(2h / 9.8)`: 1.1 m ≈ 0.95 s, 0.5 m ≈ 0.64 s, 0.2 m ≈ 0.4 s, 0.06 m ≈ 0.22 s. Key each landing with `arc: height` at those gaps.
4. **Anticipation before the action.** A muscle extends before it contracts: crouch before a jump (automatic before an `arc` that starts from standing), pull back before a throw (`anticipate: .5`). More anticipation reads as more effort and more weight.
5. **Nothing stops dead (follow-through).** When a move ends, the thing carries past and settles. With `mass` set this is automatic for position, yaw, rotation and scale; heavy settles damped, light springs. `settle: false` is for machines.
6. **Overlapping action and drag.** Parts of the body don't start and stop together. A keyed rig keeps its feet planted and bends up the spine: the waist first, the head later and looser (successive breaking of joints). It drags back as it sets off, leans into a walk, pitches forward when it brakes (about 12° at the head), then settles without snapping. In turns it banks into the curve while the head leads the turn and stays nearly level (`lean`, 0 to switch off).
10. **`yaw: 'path'` follows the keyed path,** not the settle wobble, so a character never spins round when it stops.
7. **Arcs, not straight lines.** Living things and thrown things move in arcs: `arc` for hops and throws, `smooth: true` for paths through 3+ points.
8. **Squash and stretch, volume kept.** Stretch along fast motion, squash on contact; the kit keeps the volume (wider when squashed). The softer the object, the more of it.
9. **Constant speed for walks.** The classic walk pose steps at a fixed rate, so ease a walk with `cruise` or the feet slide (with the experimental `gait: true` the legs follow the real speed instead).

## Pose changes with weight (no snapping)

A rig that jumps from `idle` to `cheer` in one frame reads as a puppet. Pose changes now blend: over ~.2 s (light) to ~.45 s (heavy), with a small overshoot that settles, and the joints don't all move together: hips and legs lead, the torso follows (+.03 s), the shoulders (+.05 s), the head (+.07 s) and last the elbows (+.09 s). Stateless, so every frame renders the same on its own.
- **Keyed rigs:** a `pose` channel in `kit.keys` blends with the track's `mass` automatically (`{ blend: false }` on the track snaps, for gags that should pop).
- **Rigs posed by hand in `frameAt`:** use `hero.act(T, [[0, 'idle'], [2.1, 'point', 'happy'], [3.4, 'cheer']], { mass: 1 })` instead of `if (T > 2.1) hero.pose('point', T)`. Each beat is `[time, pose, face?]`; `'fall'` gets its own clock from its beat.
- `idle` is no longer a statue: weight on one leg (contrapposto), slow breathing in the chest and a little sway. Keep a character in `idle` between actions rather than freezing a pose.
- Hold a pose long enough to read (≥ .4 s), and give a big pose change an anticipation beat (a small dip the other way) — e.g. `[[1.8, 'crouch'], [2.0, 'cheer']]`.

## Held props face the right way (`R.carry`)

A prop parented to a hand keeps whatever rotation it had, so a phone often ends up with its screen facing out. Use `hero.carry(prop, { hand: 'R', use, at })` every frame after the pose instead: it places the prop relative to the head and shoulder, turns its front (local **+z**) the way the action needs, keeps it within arm's reach, and reaches the hand to its grip.
`use`: `look` (in front of the face, front to the eyes — reading a phone or a letter) · `show` (held out at chest height, front away from the holder, towards `at` — showing a screen to someone) · `call` (at the ear) · `side` (hanging by the hip).
`kit.props.phone({ screen: 'chat' | 'map' | 'off' | (g, w, h) => draw })` has its screen on +z and grips set. Build your own props with their front on +z and `prop.grips = { R: [x, y, z], L: [...] }`, the grip where the fist closes (a phone's lower third, a bag's handle) at the prop's depth centre, so the fist wraps the prop instead of sitting beside it. The hand reaches its palm centre to the grip on every rig. `inspectFrame` warns "held screen faces away from <name>" when a held screen points away from its own reader.

## The 12 principles in this kit

| principle | how |
|---|---|
| Squash and stretch | `squash` (automatic with `mass`) |
| Anticipation | `anticipate` on a key; crouch before `arc` jumps |
| Staging | composed `shot:` and references/camera.md |
| Straight ahead / pose to pose | keyframes are pose to pose; procedural VFX are straight ahead |
| Follow through and overlapping action | settle after moves; `lean` on rigs; pose changes blend joint by joint (`act`, keyed `pose`) |
| Slow in and slow out | eases, `inOut` by default |
| Arcs | `arc`, `smooth: true` |
| Secondary action | idle breathing, blinks, talking mouths in the rigs; add your own with a second track |
| Timing | `mass`, the physics timings above |
| Exaggeration | raise `squash`, `anticipate`, `arc`; push poses |
| Solid drawing | 3D rigs, light and shadow (references/styles.md) |
| Appeal | rig proportions and faces (references/characters.md) |

## Motion blur and loops

- **Motion blur**: `render.py --mb 4` (4–8 for a final) draws each frame as N sub-frames over a 180° shutter (half a frame) and averages them; the kit's poses are pure functions of time, so every sub-frame is exact. Whip pans, falls and fast arms soften; slow shots gain only cleaner edges (each sub-frame is offset by a fraction of a pixel). It costs N× the render time, is off in `--draft`, and skips the pixel styles (`ps1`, `n64`, `gameboy`) on purpose. Preview with `?mb=4&shutter=0.0167` (seconds).
- **Loops (Shorts replay)**: compute every pose from `T`, never from the last frame, so scrubbing backward gives the same picture; end on the camera, light and cast positions of shot 1 (or a match cut onto them) and the clip loops with no jump. Check with `check.py --views "t=0|t=<DUR - 0.05>"`.
- **Bones from boxes**: a limb can be one unit cylinder stretched and oriented between two joints each frame; keep a held prop upright by counter-rotating it against its parent's rotation.

Example: `assets/example-weight.src.html` (crate vs ball drop, walk-stop lean, crouch-hop-land, keyed camera with shake and a smooth crane).

Sources: [Wikipedia: Twelve basic principles of animation](https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation) · [UW CSE 457: animation principles](https://courses.cs.washington.edu/courses/cse457/02sp/lectures/animation-principles.pdf) · [SIGGRAPH: timing and motion](https://education.siggraph.org/static/HyperGraph/animation/character_animation/principles/timing.htm) · [UIC: follow through and overlapping action](https://www.evl.uic.edu/ralph/508S99/follow.html) · [AnimSchool: animating force](https://blog.animschool.edu/tag/animating-force/) · [Animation Mentor: weight and force](https://www.animationmentor.com/?p=89314)
