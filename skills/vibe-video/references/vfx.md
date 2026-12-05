# VFX

All effects are stateless (position = formula of time), so they render identically in the browser, `render.py` and Remotion,
work in every style (PS1 → REAL), and each one adds its own sound under `render.py --sfx`.
Add them in `build()` after `buildScene()` (a new scene clears them). Times are clip seconds.

## Impact — `kit.impact({ t, at, power, color, debris, debrisColor, frame })` ← start here for any hit
One call stacks everything that makes a hit feel heavy: **hit-stop** (action freezes 3–5 frames, shake keeps going) → **flash** → **VFX light** that lights the set and characters around `at` → **shockwave** ring on the ground + air-ripple distortion → **sparks** with long glowing streaks → **dust** ring → **debris chunks** that fly, spin and bounce → **trauma shake** (big hits shake hard, small ones barely) + **punch zoom** + **colour split**; `power ≥ 1.5` adds a full explosion; `frame: true` adds a 2-frame anime black/white impact frame.
`power`: .5 tap · 1 hit · 1.5 crash · 2+ blast. Sound: impact + hit + crackle, peak on the contact frame.
Pieces on their own: `kit.light({t, dur, at, color, intensity, flicker, follow})`, `kit.shockwave({t, at, size, power})`, `kit.chunks({t, at, power, amount, color})`,
`kit.screen('hitstop' | 'impactframe', {t, dur})`. `fire` now lights its surroundings with a flickering warm light and throws embers; `explosion` adds a light + shockwave.

## Spell — `kit.spell({ t, from, to, color, power, charge, travel, debris })` ← magic, energy shots, power-ups
One lifecycle, every layer on the same clock: **charge** (points pulled into `from`, the orb grows, ground dust, rising shimmer sound) → **release** (the orb pulls back a hair, then accelerates on a shallow arc (`arc`), stretched along its speed, lighting the set as it passes; hot trail + smoky wake + sparks that fall off it; speed lines, whoosh) → **impact** at `to` (full `kit.impact`, tinted `color`) → **dissipate** (sparkle + smoke). Returns `{ release, hit }` so poses and reactions can line up: `const s = kit.spell({...}); /* in frameAt: T > s.hit → victim pose('fall') */`. Defaults: `charge .8`, `travel .45`.

The orb is a real object (`kit.orb({ t, t1, path(time, out) | at, size, color, grow: [t0, t1] })`): white-hot core, crackling fresnel shell, outer haze and two spinning rings, all glowing. Use it alone for power-ups or a floating energy ball.

## Lightning — `kit.vfx('lightning', { t, at | to, from, strikes, gap, jag, branches, color, ground })`
Jagged midpoint-displacement bolt from the sky (or `from`) to `at`, bright core and a soft glow drawn as separate layers, 3 re-strikes 0.11 s apart, forked branches, a cold flickering light on the set, a short flash, sparks + smoke where it lands (`ground: false` to skip). Sound: crack + rolling thunder.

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
- Impact: `kit.impact({ t, at, power: 1 })` (one line). Anticipation sells it: a beat of stillness or a wind-up pose 0.2–0.4 s before `t`, lingering smoke after.
- Shock reaction: `mark('!')` + `screen('chroma', {dur: .4})`, then `mark('sweat')` a second later
- Rage: `face('angry')` + `pose('angry')` + `vfx('steam', {follow})` + `mark('anger')`
- Win: `vfx('confetti')` + `vfx('sparkle')` + `pose('cheer')`
- Speed: `pose('run')` + `screen('speed', {dur: 2})` + `shot.shake`
Keep flashes to ≤ 3 per second.

## Readability, budget, safety
- One effect per beat carries the weight; supporting layers stay smaller and dimmer. The hit point and the faces stay visible: aim impacts beside a character, not on the face.
- Put the strongest frame on the event and the sound transient (the kit does this for `impact`, `spell`, `lightning`).
- Budget: `kit.vfxStats()` → `{ draws, particles, debris }` for everything added in `build()`. Keep roughly ≤ 40 draws and ≤ 8k particles per clip for smooth playback on phones; `rain`/`snowfall` are the big ones (`amount: .5` halves them).
- Reduced motion / photosensitive-safe version: open or render with `?calm=1` (`render.py --params calm=1`): flashes capped, no shake, no colour split, no impact frames, softer zooms and speed lines. Offer it for anything with lightning or rapid flashes.
