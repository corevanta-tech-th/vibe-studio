# VFX

All effects are stateless (position = formula of time), so they render identically in the browser, `render.py` and Remotion,
work in every style (PS1 → REAL), and each one adds its own sound under `render.py --sfx`.
Add them in `build()` after `buildScene()` (a new scene clears them). Times are clip seconds.

## How they look and move
Smoke, dust, steam, fire, sparks, blasts, spray, leaves and confetti are physical (`assets/fx.js`), not sprites that fade:
- **Smoke, dust, steam** are pictures of a rolling 3D cloud that swells and frays, lit from six sides by the sun (and its shadows), sky, lamps and any fire nearby. They lean with `ambience({ wind })`, share eddies, fade softly where they meet a surface and throw a soft shadow in sunlight.
- **Fire** is a small fluid simulation: tongues lick, tear off and lean with the wind. Its light flickers on the set, hot air bends what stands behind it, embers and thin smoke rise from it.
- **Sparks, embers, grit, drops, debris, confetti** follow real paths: gravity, air drag, bounces, coming to rest. Sparks cool from white to red and go out.
- **In a wet street** (`kit.wet`) fire and smoke are mirrored.
Judge them in motion: look at 6-10 frames 0.1-0.2 s apart, not at one still.

## Impact — `kit.impact({ t, at, power, beat, frame, color, debris, scar })` ← start here for any hit
One call stacks the layers of a hit: **light** on the set around `at` → **contact flash** (gone in ~4 frames, shown during the hit-stop) → **ripple** in the air + a low sheet of dust → **sparks** that arc and skip → **dust** running out from the contact edge → **debris** (broken stone that flies, spins, bounces, lies still) → **ground scar** (soot thrown out in uneven rays, fine cracks that glow for a second; on by default for `power ≥ .9` near the ground) → a full **explosion** for `power ≥ 1.5`.
`power`: .5 tap · 1 hit · 1.5 crash · 2+ blast. `beat`: `'minor'` · `'hit'` (default) · `'climax'` — how much this hit matters to the story.
Screen treatment (hit-stop, flash, impact frame, punch, shake, colour split) is **not** decided per call: the impact director below plans it for the whole clip.
Pieces on their own: `kit.light({t, dur, at, color, intensity, flicker, follow})`, `kit.burst({t, at, size, color})`, `kit.shockwave({t, at, size, power})`, `kit.chunks({t, at, power, amount, color})`, `kit.scar({t, at, size, glow, life})`. `fire` lights its surroundings and throws embers; `explosion` adds a light + shockwave.
Other options: `fx: false` (only register the hit, no particles), `cue: false` (no sound), `flash: false`, `flashColor`, `flashWide` (whole-frame flash instead of one centred on the hit), `frame` (below), `sparkColor`, `dustColor`, `ringColor` (gives a ring of light, for magic or energy), `debrisColor`.

### Impact director
**Whether a hit gets an impact frame is a directing choice**, made in the plan (director's `references/cause-and-effect.md` "The energy of each scene"): write the kind the plan names on that hit, `frame: 'light'` or `frame: 'ink'`. Without it there is none: every other hit keeps its hit-stop, shake, light and dust.

**What it looks like.** Both kinds work in every style:
- `frame: 'light'`: for one frame the contact is the only light there is. It rakes across everything that faces it, bodies in front become dark shapes, the rest falls to black. Then the picture is thrown outwards from the contact, bleached and hard, and settles within about .1 s. `color` tints the light.
- `frame: 'ink'`: two drawn black-and-white frames, white then its negative, with outlines, hatched shadow sides and rays bursting from the contact. The next frame is the normal picture again. `'tint'` draws it in the hit's `color`, `'invert'` is the negative alone.
- `frame: true` takes the kind that goes with the style: light in the realistic ones (`real`, `soft`, `clean`, `clay`, `pastel`, `noir`), ink in `toon`, `anime` and the pixel styles. Older pages that set `frameStyle` keep working.


Every hit (`kit.impact`, the hit of `kit.spell`, each lightning strike, `kit.impactOn` landings) registers with the director. Before the first frame it plans all of them together, so the clip has rhythm instead of every hit shouting:
- The hit with an impact frame gets a rising swell .4 s before, a longer hit-stop, the impact frame aimed at the hit point and a heavier boom. For a drawn frame, a figure that goes all black has its body turned away from the key (upper left of screen): turn it a little toward camera.
- `frame: 'auto'` (only for a page with no plan) ranks hits by `power × beat` (minor .5, hit 1, climax 2.5) and gives the top one a frame, about 1 per 8 s, never two within 2 s.
- Other hits with `power ≥ 1` or a climax beat are **heavy** (short hit-stop, flash, colour split); the rest are **light** (tiny stop, small shake, no flash).
- Flashes stay ≥ .34 s apart, hit-stops never overlap, and a hit whose point is off screen gets no impact frame.
- `kit.impactPlan()` → `[{ t, power, tier, beat, why }]`: why each hit did or didn't get a frame; `check.py` prints it as `impact:` lines. Two hits with an impact frame within 8 s print a `[vibe-lint]` warning.
- Lint: a hit that lands 0–.1 s after a cut prints a `[vibe-lint]` warning (the eye is still finding the new shot): cut ≥ .15 s earlier, or exactly on the hit.
- Landings: `kit.impactOn(track, { minSpeed, power, at, beat })` puts an impact on every `arc` / `fall` / `bounce` landing of a `kit.keys` track, power from landing speed × mass, capped at 1.4 so a landing never turns into an explosion (`maxPower` to lift it; debris and scar only for `mass ≥ 1.6`). The hit lands exactly when the key lands, so sound, dust and stop stay in sync.

## Spell — `kit.spell({ t, from, to, color, power, charge, travel, debris, beat, frame })` ← magic, energy shots, power-ups
One lifecycle, every layer on the same clock: **charge** (points pulled into `from`, the orb grows, ground dust, rising shimmer sound) → **release** (the orb pulls back a hair, then accelerates on a shallow arc (`arc`), stretched along its speed, lighting the set as it passes; hot trail, stirred-up air and sparks that fall off it; whoosh; manga speed lines in the flat styles only) → **impact** at `to` (full `kit.impact`, tinted `color`) → **dissipate** (sparkle + smoke). Returns `{ release, hit }` so poses and reactions can line up: `const s = kit.spell({...}); /* in frameAt: T > s.hit → victim pose('fall') */`. Defaults: `charge .8`, `travel .45`.

The orb is a real object (`kit.orb({ t, t1, path(time, out) | at, size, color, grow: [t0, t1] })`): white-hot core, crackling fresnel shell, outer haze and two spinning rings, all glowing. Use it alone for power-ups or a floating energy ball.

## Lightning — `kit.vfx('lightning', { t, at | to, from, strikes, gap, jag, branches, color, ground })`
One jagged channel from the sky (or `from`) to `at`. Like the real thing, every re-strike (3, 0.11 s apart) runs down the same path and only the first fills the forks; a cold flickering light on the set, sparks + smoke + a ground scar where it lands (`ground: false` to skip). Each strike registers a hit with the impact director (whole-frame flash, `beat` / `frame` pass through). Sound: crack + rolling thunder.

## Glow (selective bloom)
Things that give light (sparks, fire, embers, blasts, sparkle, spell orbs, lightning) glow; walls, sky and smoke do not. They are drawn again into a half-res buffer, depth-tested so nothing glows through walls, and blurred into the frame. Strength per style `glow` (default .8, `0` off). 

## Particles — `kit.vfx(name, { t, at:[x,y,z] | follow: rig, dur, scale, amount, color, dir })`

| name | look | typical use |
|---|---|---|
| `sparks` | white-hot streaks that arc, skip off the ground, cool to red; some burst at the end | metal hits, short circuits, welding |
| `smoke` | leaves the source dense, slows, swells, leans with the wind, frays away | heat, fires, aftermath (`color` darkens it, `alpha` thins it) |
| `dust` | a thin low skirt running out from the contact edge, hanging and settling, with grit. `at` = the surface that was hit, `radius` = the foot of the thing that landed | falls, landings, cars, impacts |
| `spray` | a jet that breaks into drops along `dir`, with mist | oil/water leaks, bursting pipes (`color`) |
| `fire` | simulated flames, embers, thin smoke, moving light, hot air. Catches over .6 s, dies over .8 s after `dur`. `spread: metres` lets it creep outwards; `smoke: 0` for none | campfires, burning things (put real fuel under it) |
| `explosion` | flash, a ball of fire that turns over and burns out into its own smoke, burning bits trailing smoke, dust skirt; smoke hangs 3-4 s | the big moment (pair with `screen('punch')`) |
| `leaves` | folded leaves that rock, slide and turn over on the wind around the camera, land and lie still (`colors`) | autumn, a gust, a garden |
| `wisps` | ground mist or blown dust sliding past the camera (`color`) | dry plains, cold mornings |
| `rain`, `snowfall`, `motes`, `fireflies` | the realistic `kit.air` weather around the camera, for the whole clip | mood; a `real` place gets rain and snow from its variant |
| `confetti` | curled slips of paper: thrown, they stall, flutter and come to rest | wins, reveals, celebrations |
| `steam` | thin jets from both sides of the head (`follow` a rig) or a pipe (`at`) | angry, overheated characters |
| `sparkle` | twinkling glints (stylised) | "clean!", magic, smug endings |

`scale` sizes the whole effect, `amount` multiplies particle count.

## Cartoon marks — `kit.mark(kind, { follow: rig | at, t, dur })`
`!` (shock) · `?` (confused) · `anger` (red vein mark) · `sweat` (drop slides down) · `heart` · `star` · `dizzy` (3 stars orbit the head). Pop-in with overshoot, bob, fade.

## Text pops — `kit.textPop('ตูม!', { at | follow, t, dur, color, stroke, px, size, spin })`
Big outlined Kanit word that pops, wobbles and drifts up (Thai works).

## Screen effects — `kit.screen(type, { t, dur, amount, color })`
`flash` (white or `color`) · `punch` (quick zoom-in) · `chroma` (colour split) · `speed` (manga speed lines) · `shake`.

## Recipes
- Impact: `kit.impact({ t, at, power: 1, beat: 'climax' })` for the story's big hit, plain `kit.impact({ t, at, power })` for the rest; `frame: 'light'` or `'ink'` only where the plan asks for an impact frame. Anticipation sells it: a beat of stillness or a wind-up pose 0.2–0.4 s before `t`, lingering smoke after.
- Shock reaction: `mark('!')` + `screen('chroma', {dur: .4})`, then `mark('sweat')` a second later
- Rage: `face('angry')` + `pose('angry')` + `vfx('steam', {follow})` + `mark('anger')`
- Win: `vfx('confetti')` + `vfx('sparkle')` + `pose('cheer')`
- Speed: `pose('run')` + `screen('speed', {dur: 2})` + `shot.shake`
Keep flashes to ≤ 3 per second.

## Readability, budget, safety
- Hit, contact and sound share one time: drive `kit.impact` `t` from the same number (or the key / `spell().hit`) that drives the pose, never a second hand-typed time.
- Match the scale to the thing: `scale: .15` for something put down on a table, 1 for a crate or a campfire, 2 for a car. A cup raises no dust.
- Dust, smoke and debris take the colour of **this** place's ground (`color`, `dustColor`, `debrisColor`).
- One effect per beat carries the weight; supporting layers stay smaller and dimmer. The hit point and the faces stay visible: aim impacts beside a character, not on the face.
- Put the strongest frame on the event and the sound transient (the kit does this for `impact`, `spell`, `lightning`).
- Budget: `kit.vfxStats()` → `{ draws, particles, debris }` for everything added in `build()`. All physical effects share one draw. Keep roughly ≤ 40 draws and ≤ 8k particles per clip for phones; `rain`/`snowfall` are the big ones (`amount: .5` halves them). Cost without a graphics card (4 cores, 540×960, `ss` 1): fire, smoke and dust about the same as a frame without them (up to +0.3 s), a full impact +1.3 s, an explosion filling the frame +2 s; the first effect of a page adds 1-3 s once.
- Reduced motion / photosensitive-safe version: open or render with `?calm=1` (`render.py --params calm=1`): flashes capped, no shake, no colour split, no impact frames, softer zooms and speed lines. Offer it for anything with lightning or rapid flashes.
