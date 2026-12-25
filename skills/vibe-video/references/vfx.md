# VFX

All effects are stateless (position = formula of time), so they render identically in the browser, `render.py` and Remotion,
work in every style (PS1 → REAL), and each one adds its own sound under `render.py --sfx`.
Add them in `build()` after `buildScene()` (a new scene clears them). Times are clip seconds.

## Impact — `kit.impact({ t, at, power, beat, frame, color, debris, scar })` ← start here for any hit
One call stacks the layers of a hit: **VFX light** that lights the set around `at` → **hit-spark burst** (a sharp star that pops even during hit-stop) → **shockwave** ring + air ripple → **sparks** (speed-scaled streaks with hot heads) → **dust** ring → **debris** (mixed rock/tetra chunks + pebbles that fly, spin and bounce) → **ground scar** (cracks + scorch that glow hot, then stay; on by default for `power ≥ .9` near the ground) → full **explosion** for `power ≥ 1.5`.
`power`: .5 tap · 1 hit · 1.5 crash · 2+ blast. `beat`: `'minor'` · `'hit'` (default) · `'climax'` — how much this hit matters to the story.
Screen treatment (hit-stop, flash, impact frame, punch, shake, colour split) is **not** decided per call: the impact director below plans it for the whole clip.
Pieces on their own: `kit.light({t, dur, at, color, intensity, flicker, follow})`, `kit.burst({t, at, size, color})`, `kit.shockwave({t, at, size, power})`, `kit.chunks({t, at, power, amount, color})`, `kit.scar({t, at, size, glow, life})`. `fire` lights its surroundings and throws embers; `explosion` adds a light + shockwave.
Other options: `fx: false` (only register the hit, no particles), `cue: false` (no sound), `flash: false`, `flashColor`, `flashWide` (whole-frame flash instead of one centred on the hit), `frameStyle: 'ink' | 'invert' | 'tint'`, `sparkColor`, `dustColor`, `ringColor`, `debrisColor`.

### Impact director
**Whether a hit gets an impact frame is a directing choice**, made in the plan (director's `references/cause-and-effect.md` "The energy of each scene"): write `frame: true` on that hit and `frame: false` on every other. `'auto'`, described below, is only for a page that has no plan.

Every hit (`kit.impact`, the hit of `kit.spell`, each lightning strike, `kit.impactOn` landings) registers with the director. Before the first frame it plans all of them together, so the clip has rhythm instead of every hit shouting:
- **Score** = `power × beat` (minor .5, hit 1, climax 2.5). Budget: **1 impact frame per ~8 s** of clip (at least 1), the top scores win, never two within 2 s. Those hits get the **frame** tier: converging lines into the hit point and a rising swell sound .4 s before, a longer hit-stop, then 2 frames of anime impact frame (radial rays from the hit point, then the negative), a heavier boom. The ink follows the form like a hand-inked key: outline, inner lines at folds and colour borders, the side turned away from the key solid black, hatching that wraps the half-tone, the light side left clean; floor seen at a grazing angle stays clean so the figure reads. If a figure goes all black in the frame, its body faces away from the key (upper left of screen): turn it a little toward camera, or give it `frameStyle: 'tint'`.
- Other hits with `power ≥ 1` or a climax beat are **heavy** (short hit-stop, flash, colour split); the rest are **light** (tiny stop, small shake, no flash).
- Flashes stay ≥ .34 s apart, hit-stops never overlap, and a hit whose point is off screen gets no impact frame.
- Override per hit: `frame: true` (always) / `false` (never) / `'auto'` (default). `frameStyle`: `ink` (default), `invert`, `tint` (default when `color` is set — the tint colour fills the first frame).
- `kit.impactPlan()` → `[{ t, power, tier, beat, why }]`: why each hit did or didn't get a frame; `check.py` prints it as `impact:` lines. Read it when the wrong hit got the frame; fix it with `beat: 'climax'` on the story's hit, not by raising `power` everywhere.
- Lint: a hit that lands 0–.1 s after a cut prints a `[vibe-lint]` warning (the eye is still finding the new shot): cut ≥ .15 s earlier, or exactly on the hit.
- Landings: `kit.impactOn(track, { minSpeed, power, at, beat })` puts an impact on every `arc` / `fall` / `bounce` landing of a `kit.keys` track, power from landing speed × mass, capped at 1.4 so a landing never turns into an explosion (`maxPower` to lift it; debris and scar only for `mass ≥ 1.6`). The hit lands exactly when the key lands, so sound, dust and stop stay in sync.

## Spell — `kit.spell({ t, from, to, color, power, charge, travel, debris, beat, frame })` ← magic, energy shots, power-ups
One lifecycle, every layer on the same clock: **charge** (points pulled into `from`, the orb grows, ground dust, rising shimmer sound) → **release** (the orb pulls back a hair, then accelerates on a shallow arc (`arc`), stretched along its speed, lighting the set as it passes; hot trail + smoky wake + sparks that fall off it; speed lines, whoosh) → **impact** at `to` (full `kit.impact`, tinted `color`) → **dissipate** (sparkle + smoke). Returns `{ release, hit }` so poses and reactions can line up: `const s = kit.spell({...}); /* in frameAt: T > s.hit → victim pose('fall') */`. Defaults: `charge .8`, `travel .45`.

The orb is a real object (`kit.orb({ t, t1, path(time, out) | at, size, color, grow: [t0, t1] })`): white-hot core, crackling fresnel shell, outer haze and two spinning rings, all glowing. Use it alone for power-ups or a floating energy ball.

## Lightning — `kit.vfx('lightning', { t, at | to, from, strikes, gap, jag, branches, color, ground })`
Jagged midpoint-displacement bolt from the sky (or `from`) to `at`, bright core and a soft glow drawn as separate layers, 3 re-strikes 0.11 s apart, forked branches, a crisp 1-px core line over the glow (so the bolt reads as a line, not a smear), a cold flickering light on the set, sparks + smoke + a ground scar where it lands (`ground: false` to skip). Each strike registers a hit with the impact director (whole-frame flash, `beat` / `frame` pass through). Sound: crack + rolling thunder.

## Glow (selective bloom)
Additive VFX (sparks, fire, embers, explosions, sparkle, spell orbs, lightning) glow; walls and sky do not. They are drawn again into a half-res buffer, depth-tested so nothing glows through walls, and blurred into the frame. Strength per style `glow` (default .8, `0` off). Any `emit({..., add: 1})` or `glow: 1` joins in.

## Particles — `kit.vfx(name, { t, at:[x,y,z] | follow: rig, dur, scale, amount, color, dir })`

| name | look | typical use |
|---|---|---|
| `sparks` | glowing streaks + hot heads, gravity, flicker | metal hits, short circuits, welding |
| `smoke` | soft noisy puffs, rise and spread, lit by the scene's sun/sky | heat, fires, aftermath (`color` darkens it) |
| `dust` | low ring of puffs kicked out along the ground | falls, landings, cars, impacts (`at` y = 0) |
| `spray` | liquid jet along `dir` with gravity | oil/water leaks, bursting pipes (`color`) |
| `fire` | flame sprites, white→orange→red, flicker | campfires, burning things (`dur` = how long it burns) |
| `explosion` | flash glow + fireball + sparks + dust + dark smoke | the big moment (pair with `screen('punch')`) |
| `rain`, `snowfall` | looping weather box 30×20×30 around `at` | mood; leave `at` at the camera area |
| `confetti` | coloured squares burst, flutter down | wins, reveals, celebrations |
| `steam` | puffs from both sides of the head (`follow` a rig) | angry, overheated characters |
| `sparkle` | twinkling glints | "clean!", magic, smug endings |

`scale` sizes the whole effect, `amount` multiplies particle count.

## Cartoon marks — `kit.mark(kind, { follow: rig | at, t, dur })`
`!` (shock) · `?` (confused) · `anger` (red vein mark) · `sweat` (drop slides down) · `heart` · `star` · `dizzy` (3 stars orbit the head). Pop-in with overshoot, bob, fade.

## Text pops — `kit.textPop('ตูม!', { at | follow, t, dur, color, stroke, px, size, spin })`
Big outlined Kanit word that pops, wobbles and drifts up (Thai works).

## Screen effects — `kit.screen(type, { t, dur, amount, color })`
`flash` (white or `color`) · `punch` (quick zoom-in) · `chroma` (colour split) · `speed` (manga speed lines) · `shake`.

## Recipes
- Impact: `kit.impact({ t, at, power: 1, beat: 'climax' })` for the story's big hit, plain `kit.impact({ t, at, power })` for the rest; `frame: true` only where the plan asks for an impact frame, `frame: false` elsewhere. Anticipation sells it: a beat of stillness or a wind-up pose 0.2–0.4 s before `t`, lingering smoke after.
- Shock reaction: `mark('!')` + `screen('chroma', {dur: .4})`, then `mark('sweat')` a second later
- Rage: `face('angry')` + `pose('angry')` + `vfx('steam', {follow})` + `mark('anger')`
- Win: `vfx('confetti')` + `vfx('sparkle')` + `pose('cheer')`
- Speed: `pose('run')` + `screen('speed', {dur: 2})` + `shot.shake`
Keep flashes to ≤ 3 per second.

## Readability, budget, safety
- Hit, contact and sound share one time: drive `kit.impact` `t` from the same number (or the key / `spell().hit`) that drives the pose, never a second hand-typed time.
- One effect per beat carries the weight; supporting layers stay smaller and dimmer. The hit point and the faces stay visible: aim impacts beside a character, not on the face.
- Put the strongest frame on the event and the sound transient (the kit does this for `impact`, `spell`, `lightning`).
- Budget: `kit.vfxStats()` → `{ draws, particles, debris }` for everything added in `build()`. Keep roughly ≤ 40 draws and ≤ 8k particles per clip for smooth playback on phones; `rain`/`snowfall` are the big ones (`amount: .5` halves them).
- Reduced motion / photosensitive-safe version: open or render with `?calm=1` (`render.py --params calm=1`): flashes capped, no shake, no colour split, no impact frames, softer zooms and speed lines. Offer it for anything with lightning or rapid flashes.
