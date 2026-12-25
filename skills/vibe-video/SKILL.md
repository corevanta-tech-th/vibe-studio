---
name: vibe-video
description: "Make short 3D story clips in code with Three.js, exported as a playable page and an MP4 with sound — no AI video, no Blender. Use for 'make a 3D clip / cartoon explainer / Shorts story', 'ทำคลิป 3D', 'คลิปการ์ตูนสั้น', 'วิดีโอเล่าเรื่องแนวตั้ง': characters with lip-sync and poses, sets (Thai shophouse soi, city, office, forest, canyon, site), retro (PS1, N64, VHS) or modern (soft, toon, clay, anime, noir) looks, rainy nights with real lamps, shadows and wet reflective streets, film-grammar camera shots for 9:16, 4:5, 1:1 or 16:9, VFX (impacts, spells, lightning, weather), Thai captions and voice, keyframed motion with real weight (anticipation, follow-through, squash and stretch) (procedural walking is experimental). Not for editing a video the user supplied, AI-generated footage or slide-style videos; for sound alone use the audio skill."
---

# Vibe Video

For expressive acting, two-handed props or word highlights, start with [the short-form walkthrough](references/short-form.md) and `assets/example-soi.src.html`. Use `scripts/doctor.py` for dependency checks and `scripts/check.py --strict` for sampled visual checks. Render to distinct output paths for simultaneous jobs.

Story clips in the "3D cartoon explainer" format (characters in a set, cameras cutting and whip-panning, word-by-word captions) built entirely from code. All pieces live in one library, `assets/kit.js`, so a new clip = pick pieces + write a shot list. Never rebuild the engine from scratch.

## Files

**Start from** (copy, never rebuild the engine)
| file | use it for |
|---|---|
| `assets/kit.js` | the library: `createKit(THREE, renderer)` → styles, sets, sun + shadows + sky/ground light, characters, poses, faces, props, shot runner, post pass |
| `assets/example-story.src.html` | 20 s, 6-shot story (two characters, reshaping pipes, thermometer, Thai captions, rig + style buttons). **Default template for any story clip.** |
| `assets/example-office.src.html` | 22 s, 7-shot chibi office comedy at night: seated poses, power cut (lights/screens/fog animated by hand via `kit.U`), wall-clock sign, fall gag. Indoor or lighting-driven stories. |
| `assets/example-soi.src.html` + `example-soi.lines.json` | 20 s golden-hour Thai shophouse soi comedy (SOFT 3D + paper cut-outs, Thai shop signs, voiced dialogue, fade in/out), the popular Thai 3D-story Shorts look |
| `assets/example-spell.src.html` | 10.5 s magic duel (chibi, forest golden hour): `kit.spell` charge → shot → miss → impact, then `lightning` on the caster; glow, depth of field, VFX-timed poses (`cast.hit`). **Template for action / VFX clips.** |
| `assets/example-weight.src.html` | 10 s weight & keyframes demo: heavy crate vs light ball dropped together, walk-stop lean, crouch-hop-land, keyed camera with impact shake and a smooth crane. **Template for anything that moves with weight.** |
| `assets/example-rain.src.html` | 11 s rainy night in the soi: lamps (one casting shadows), wet street with puddle reflections and rain ripples, puddle-level camera, side-lit close shot, crane. **Template for night and rain.** |
| `assets/example-terrain.src.html` | 12 s experimental procedural walk (`gait: true`) over street, 5 stairs, a landing and a ramp down (only `pos` keyed; feet find the steps). Template for anyone walking on stairs, ramps or platforms. |
| `assets/example-waterfall.src.html` | 23.6 s moonlit waterfall hut built up in 10 labelled steps: noise rocks, instanced plants, procedural PBR, water, light shafts, bloom. **Template for dense natural maps** (`?stage=4` holds one step). |
| `assets/example-realism.src.html` | 17.5 s, five techniques before and after: water refraction, caustics, global illumination, light through petals, petals on the wind. **Template for ponds, blossom trees and bounce light** (`?tech=gi&off=1`). Before and after pictures: the repository README, "Realism examples". |
| `assets/example-shots.src.html` | reel of every composed shot (WS, two-shot, MCU low + push, OTS, Dutch CU 85 mm, worm + orbit, ECU, dolly zoom) with `shot: {...}` and no camera numbers; open with `?guides=1` |
| `assets/example-hdri.src.html` | 8 s real-light demo: a Poly Haven HDRI as sun + sky light + backdrop (`kit.environment`), scanned asphalt (`kit.surface`) and a CC0 model (`kit.model`); `?env=0` compares with the kit's own light. **Template for photoreal skies and CC0 assets.** |
| `assets/example-textures.src.html` + `texture-library.json` | 14 s walk past one panel per texture category (wood, brick, stone, metal, fabric, ground, wall, roof, floor, road) and brick next to its hand-painted `~paint` version. **Template for dressing a set with library textures.** |
| `assets/playground.src.html` | try every scene × variant × rig × pose × face × style (and a 4-rig lineup) |

**Scripts**
| file | what it does |
|---|---|
| `scripts/build.py` | pastes kit.js (`/*@KIT*/`), the Kanit font (`/*@FONTS*/`) and CC0 assets (`/*@ASSETS*/`) into a page → one self-contained HTML (`--voices voices.js`, `--copy copy.json`, `--offline`) + `<out>.credits.txt` |
| `scripts/cc0.py` | CC0 assets from Poly Haven and ambientCG: `search hdri sunny`, `fetch hdri:<id>`; downloads once into a cache, turns an HDRI into sun + sky light + backdrop, textures into colour/normal/roughness, models into one GLB. Curated library: `library [wood …]` lists 50 CC0 textures in 10 categories (`tex:lib:<category>/<name>`), `prefetch` downloads them for offline builds, `sheet out.png` draws a contact sheet to pick by eye; `~paint` makes any texture hand-painted |
| `scripts/check.py` | headless render; `--views "t=2|t=8&style=toon"` → screenshots + `sheet.png` contact sheet + `measurements.json` (SHA-256, luma, renderer); `--passes wire,normals` adds bare-structure views, `--repeat` requires a frozen frame to draw identically twice |
| `scripts/copydeck.py` | the clip's words as one JSON block (`const COPY = /*@COPY*/{…}/*@END*/`): `--dump` → edit → `build.py --copy`; refuses a replacement with other keys, types or list lengths (`assets/example-office.src.html` shows it) |
| `scripts/verify_mp4.py` | after every render: frame count, fps, size, h264 / yuv420p / bt709, stereo audio of matching length; `render.py` calls it and exits nonzero on a mismatch |
| `scripts/pack_preview.py` | built page → one offline HTML with Play / timeline (audio is the clock, Three.js inlined); `--audio track.wav` embeds a small MP3 |
| `scripts/render.py` | **MP4 export, Remotion only**: builds the soundtrack from the page's cues, then Remotion draws every frame on the GPU (H.264 1080×1920, `--ss 2`, + `--audio`, `--sfx`, `--draft`, `--mb 4` motion blur, `--overwrite`; refuses an existing output name) |
| `scripts/soundtrack.py` | soundtrack from page cues + logged events (engines: earshot, sfxwright, builtin); `render.py --sfx --audio-skill <path>` uses the audio skill instead (in the vibe-studio plugin it sits next to this skill: `../audio`) (loudness target, QC, stems) |
| `scripts/voices.py`, `thai_tts.py`, `envelope.py` | recordings, Windows voices, eSpeak NG or a local adapter → lip-sync JSON, `voices.js`, optional word highlights, `timeline.json` and one mix |
| `scripts/musiclib.py` | With --sfx, VIBE_MUSIC_LIB or --music-lib selects music by shot mood (calm, tense, action, fun/light, sad), falling back to kit.run mood. Adjacent equal moods continue. --music overrides. See .music-files.json for sources. Rebuild older HTML for shot moods. |
| `scripts/sfxlib.py` | real recorded SFX from a local folder (Sonniss GDC bundle, Freesound CC0, your own): `scan <folder>` maps file names to sound roles in `sfx-library.json`; `render.py --sfx --sfx-lib <folder>` uses them, synthesis fills gaps, credits list each file's licence |
| `scripts/openverse.py`, `setup_audio.sh` | CC music & SFX from Openverse with credits · installs the optional earshot + sfxwright engines |

**References** (read the one the step needs)
| file | covers |
|---|---|
| `references/api.md` | every kit function and option, and "Extending" |
| `references/camera.md` | `shot: { size, on, angle, side, lens, move, roll }` auto-framing, thirds and look room, 180° rule, lenses, moves, 9:16 safe zones, which shot for which beat |
| `references/styles.md`, `characters.md`, `scenes.md` | style menu, "Light and shadow", "Night, lamps, rain and wet streets", rig proportions and pose maths, imported CC0 characters (`kit.actor`), set recipes and the shot-list format |
| `references/animation.md` | `kit.keys()` keyframes (characters, props, camera), eases, `mass` / anticipation / follow-through / squash / lean, the 12 principles, physics timings for falls and bounces |
| `references/vfx.md` | impact, spell, lightning, glow, particles, cartoon marks, text pops, screen effects, `?calm=1` reduced motion, budgets |
| `references/audio.md` | sound layers, triggers, engines, Openverse licensing |

Also: `assets/fonts/` (Kanit 500 and 800 Thai+Latin, OFL) and `assets/remotion-addon/` (optional, see the end).

## Default look for new clips

Unless the person names another look, every **new** clip and set is realistic. Template: `assets/example-waterfall.src.html`.

- Style `real`; realism wins over stylised choices (true scale, material variation and wear, contact shadows, restrained bloom and grade). If it costs render time, take it and say how long it took.
- **No boxy, hard-edged shapes.** Model from a simple cage with `kit.subsurf` / `kit.softBox` / `kit.rock` (subdivision surface, smooth shading, creases where wood, stone or frames must stay readable).
- New materials: `kit.pbrProc` or CC0 PBR from the library; effects from `kit.air` + `kit.grade` (not the older beam, particle and bloom effects).
- Light and water that behave: `kit.gi` for porches, rooms and anything beside a strong colour, `kit.clearWater` for ponds and streams seen from above (`kit.pool` for a far or night mirror), `thin` on leaves, petals and paper with the sun behind them, `kit.petals` when there is wind (references/api.md "Realism kit").
- Dense maps: `kit.undergrowth` / `kit.foliage` (references/api.md "Dense nature").
- Old looks (`ps1`, `n64`, `soft`, `toon` …) stay available when asked for by name. Existing clips and examples are not restyled.

## Workflow

1. **Pick** (ask only what the request leaves open; otherwise choose and say so in one line):
   style — retro (`ps1` `n64` `gameboy` `vhs`) or modern (`soft` `clean` `pastel` `clay` `anime` `toon` `real` `noir`) · set (`soi` `canyon` `city` `office` `forest` `site`, variant `day` `golden` `night` `rain` `snow`) — or a custom set (`kit.buildScene(fn, variant)`, references/scenes.md "Custom sets"; in the vibe-studio plugin the `set-builder` agent builds and tests one)
   For the bright "Thai 3D story Shorts" look (sunset street, soft shadows, 2D characters): `soft` + `golden` + `paper` rig. · rig (`human` `chibi` `block` `paper` `psx` = low-poly GLB body, `body: 'male'|'female'`) · cast looks · story beats.
2. **Direct, then write the shot list.** In the vibe-studio plugin, the `director` skill plans the clip (subtext, beats, staging, shot list, optional director style) and ends with "Translate to vibe-video", which maps every row to the parameters below; use it for anything longer than a single gag, or whenever the user names a director, a genre or a mood. Shot list (scenes.md format): 4–8 shots, 2–4 s each, every shot = camera from/to + look from/to + caption words + what each character does. Prefer composed shots: `{ t, shot: { size: 'mcu', on: 'hero', angle: 'low', side: 35 }, caps }`. The kit frames the rig live by film rules (references/camera.md). Use raw `cam`/`look` only for shots with no character.
3. **Copy** `assets/example-story.src.html` to the working dir and edit only:
   - `build()` → `kit.buildScene(set, variant)`, props, `kit.makeCharacter({...}).at(x, z)`
   - `SHOTS` array (`fadeIn`/`fadeOut` seconds, `fadeColor`, `whip`, `shake`) — a caption `{ who: 'hero', text: '…' }` makes the character named `hero` talk (lip-sync + nod); plain strings are narration
   - pages end with `kit.run({ duration, frame: frameAt, shots: SHOTS, mood })` (loop, `?t=` freeze, `?render=1` for render.py) — keep it
   - Depth of field is on in the modern styles and focuses on each shot's `look` target; per shot `focus: 'name'`, `dof: 0..1`, rack focus `focus: [from, to]` + `rack: [t0, t1]`, animated `dof: [a, b]` (scenes.md).
   - VFX in `build()`: `kit.impact({t, at, power, beat})` for any hit (light, hit-spark, shockwave, sparks, debris, ground scar) — mark the story's big hit `beat: 'climax'` and let the kit choose which hits get the impact frame, hit-stop and flash (`kit.impactPlan()` says why); `kit.impactOn(track)` for keyed landings, `kit.vfx('sparks', {t, at})`, `kit.mark('!', {follow: rig, t})`, `kit.textPop('ตูม!', {t, at})`, `kit.screen('punch', {t})`, `kit.spell({t, from, to})` for magic (charge → shot → hit), `kit.vfx('lightning', {t, at})`; `?calm=1` = reduced-motion version (references/vfx.md)
   - `frameAt(T)` → per-character pose changes with `rig.act(T, [[t, pose, face?], …], { mass })` (weighted blend, never a bare `if (T > t) pose(...)` snap) / `face(name)`, held props with `rig.carry(prop, { use: 'look' | 'show' | 'call' })` so a phone screen faces its reader, prop animation
   - moves (walks, drops, hops, camera paths): `kit.keys({...}, { mass })` tracks applied in `frameAt` (references/animation.md; `assets/example-weight.src.html`)
   Need something the kit lacks (a new set, prop, pose, style)? Add it **to kit.js** in the same pattern (see api.md "Extending"), so the next clip has it too.
4. **Build + verify**: `python3 scripts/build.py page.src.html page.html` then `python3 scripts/check.py page.html out --views "t=<mid of each shot>" [--aspect 16:9]` and Read `out/sheet.png`. Check: no errors, `framing: ok` (or fix the 30° / 180° / eyeline warnings it lists), subject framed, captions not over faces, nothing black or missing. Fix once, re-check.
5. **Deliver** the built page as a published artifact (it plays in the browser, buttons switch style/rig).
6. **MP4 with sound**
   - Draft: `python3 scripts/render.py page.html draft.mp4 --sfx --draft` (full size, `--ss 1`, CRF 23, JPEG q90 frames; `--from 4 --to 8` renders one part).
   - Other ratios: add `--aspect 4:5 | 1:1 | 16:9` (1080×1350, 1080×1080, 1920×1080). For one page that serves both 16:9 and 9:16, compose with `?protect=9:16` (references/camera.md "Aspect ratios").
   - Final: `python3 scripts/render.py page.html out.mp4 --sfx [--audio voices.mp3] [--music track.mp3 --music-credit "…"] [--fps 60] [--params "style=soft"]` → Remotion on the GPU, `--ss 2`, raw frames (JPEG q100 fallback), x264 CRF 14 `medium`, bt709, tabs `--concurrency auto` (section "Final master"). There is no other MP4 path: never record the screen or pipe screenshots into ffmpeg. Before a long render, look at one full-size still (`npx remotion still`).
   - `--sfx` adds music, ambience, cut swishes, whip whooshes, footsteps, fall impacts and a closing sting, synced to the page (references/audio.md). Better sounds: `scripts/setup_audio.sh`. Real recordings: `--sfx-lib <folder>` after `scripts/sfxlib.py scan <folder>` (references/audio.md "Recorded sound effects"). Music: `scripts/openverse.py`.
   - Send the MP4 with the file tool, plus `<out>.credits.txt` when it lists third-party music.
7. **Voice and lip-sync** (only when characters speak)
   - Write `lines.json` (who, t, text, optional audio); example `assets/example-soi.lines.json`.
   - `python3 scripts/voices.py lines.json voices/` (draft Thai TTS offline: `pip install espeakng-loader`; real recordings win).
   - `python3 scripts/build.py page.src.html page.html --voices voices/voices.js` → `render.py … --audio voices/mix.wav --sfx`.
   - Manual route: `scripts/envelope.py` → `kit.voice('hero', env, startSec)` in `build()`, mix the files yourself, pass `--audio`.
   - Lip-sync is checked on recorded Thai narration (mouth wide on the loudest frame, closed in pauses), English TTS and the Thai draft TTS.

## Rules that bite

- New maps follow "Default look for new clips"; existing built-in sets stay as they are.

- Everything goes through `kit.mat()` (one shader). A MeshStandardMaterial ignores every style switch. Real-world assets too: `kit.environment` / `kit.surface` / `kit.pbr` / `kit.model` feed the same shader (references/api.md "Real-world CC0 assets"); never add GLTFLoader, RGBELoader or PMREM.
- Need a material (wood, brick, rusty metal, cloth, roof tiles…)? Take it from the library first: `python3 scripts/cc0.py library` → `"wall": "tex:lib:brick/red"` in `/*@ASSETS*/` → `kit.pbr(ASSETS.wall, { fallback: '#9c4a36' })` or `kit.surface('wood', …)`. For toon, paper or painted styles (Arcane-like) add `~paint` so a photo texture doesn't fight the drawn look.
- CC0 assets are fetched at build time, never committed and never loaded at play time (render.py blocks the network). If one can't be fetched the page still builds and keeps the kit look; ship `<out>.credits.txt` with the clip (Poly Haven asks for "Powered by Poly Haven").
- Characters face **+z**; joint `rotation.x` negative = swing forward, positive = backward (knee bend).
- All randomness through `kit.rnd()` (seeded) — needed for repeatable frames in render.py.
- Characters are auto-scaled to 2.5 units tall (`height` option), so camera numbers transfer between rigs.
- `paper` rig always turns to the camera and converts swings to in-plane swings: side-on shots read as 2D cut-outs, which is the point.
- Light is part of the story: set sun direction/colour per shot or beat via `kit.U` (styles.md "Light and shadow"); `kit.noCast()` ceilings and glass.
- Crisp, not hazy: keep `crispTex` styles for small textures; paper rigs cast only a contact blob (no streaky sun shadow); AO ignores big depth jumps (no halos).
- Animate with `kit.keys()` and a `mass`, not hand-written `lerp`: it gives slow in / out, anticipation, follow-through and squash for free (references/animation.md). Drops take `√(2h/9.8)` s whatever the mass; hold the camera still for jumps. Walks use the classic pose with `ease: 'cruise'`. Experimental (off by default): `{ gait: true }` on a track gives procedural walks and runs with feet locked to the ground, and is needed for stairs and ramps (`kit.props.stairs` / `ramp` / `kit.walkable`).
- Film grammar is checked on real camera positions: 30° rule, 180° line (buffer shot on the line to cross), eyeline match in shot / reverse shot. `side` is relative to each character's facing: two characters facing each other take mirrored values (35 / −35), not the same sign. Mark deliberate breaks `jump`, `cross` or `scene: true` instead of ignoring the warning.
- Cameras must stay outside buildings: shophouse fronts are at x = ±6.4 in `soi`.
- Close-ups: frame the face from the front ¾ and keep monitors/props out of the line of sight; put captions at ~70% height so they sit under faces.
- Thai text: captions in HTML (Kanit embedded); shop signs in `soi` render Thai too (Kanit, wait for `document.fonts.load` before `build()`).
- Keep ≤ ~3k meshes; reuse geometry/material inside loops.
- Hits: one `t` drives the pose, the VFX and the sound (from a key, `spell().hit` or `impactOn`). Don't add `screen('flash'|'hitstop'|'impactframe')` by hand for a hit: the impact director spaces flashes ≥ .34 s, gives ~1 impact frame per 8 s to the highest `power × beat`, and the sound follows its tier.
- Sets: every built-in set gets a dress pass (ground breakup, edge tufts and litter, mid-size anchors; `?detail=0` to compare). A custom set ends with `kit.dress({ ground, area, avoid, kinds })` and passes the density check in references/scenes.md; an empty flat ground wider than ~3 m in shot is a bug.
- Held props: front on local +z, held with `rig.carry`. A screen, book or sign facing away from the person using it is a bug (`check.py` warns).

## Final master: Remotion + GPU (`assets/remotion-addon/`)
The page runs in Remotion's Chrome on the GPU (WebGL through ANGLE / Direct3D 11) and Remotion steps `window.vibe.setTime(frame / fps)` frame by frame. Defaults in `remotion.config.ts` are for a master: raw frames from Remotion's own Chrome (no image encoding; JPEG q100 when a browser can't do raw), H.264 CRF 14 `medium`, yuv420p, bt709, concurrency 2 (`render.py` uses half the CPU threads, 2 to 4, and drops back to 2 if a tab loses WebGL).
```
cd assets/remotion-addon && npm install                     # once (the lockfile lists the encoder binaries for Windows, macOS and Linux)
python3 prepare.py ../../out/page.html --audio ../../out/prev.mix.wav --ss 2 [--fps 60] [--aspect 16:9] [--query "style=soft&rig=psx"]
npx remotion still src/index.ts Vibe out/check.png --frame=150   # one full-quality frame: look at it before the long render
npx remotion render src/index.ts Vibe out/clip.mp4               # master (config defaults)
npx remotion render src/index.ts Vibe out/draft.mp4 --crf=23 --x264-preset=veryfast --image-format=jpeg   # quick full-size draft
npx remotion studio src/index.ts                                 # timeline preview
```
- **Check the GPU** in the log: the first frames print `[vibe] WebGL renderer: …`. `SwiftShader` / `Basic Render Driver` means CPU rendering. On a laptop with two GPUs Windows hands Remotion's `chrome-headless-shell.exe` to the integrated one: in Settings › System › Display › Graphics add that exe (under `node_modules/.remotion/chrome-headless-shell/…`) and set *High performance* (ask the user first: it is a Windows setting). Linux with a GPU: `--gl=angle-egl`. No GPU: `--gl=swangle`, `--ss 1` and expect it to be slow.
- **Render speed** (what costs what): on the GPU most of a frame's time is WebGL at `--ss 2` (4× the pixels of `--ss 1`), then the H.264 encoder, then the wait per tab. `render.py` prints `frames + encode: N s for F frames with T tabs`. To go faster without changing the picture: check the GPU line first (a CPU renderer is 10-100× slower and `render.py` warns), try `--concurrency 4` on a GPU with ≥ 6 GB of VRAM, and use `--draft` or `--from/--to` while iterating. Use `--browser <chrome>` (or `VIBE_BROWSER`) where Remotion can't download its browser; that browser can't hand over raw frames, so frames go through JPEG q100.
- **Anti-aliasing**: smooth styles always draw with 4× MSAA (browser and render), and `render.py` adds `--ss 2` on top. **Sharpness**: `--ss 2` renders smooth styles at 2× each way and averages 2×2 texels per pixel (clean edges, no shimmer on thin lines). Pixel styles (`ps1`, `n64`, `gameboy`, `vhs`) keep their low resolution on purpose. `--ss 3` costs 2.25× more for little gain; `--ss 1` is for drafts.
- **Light and shadow**: the sun's shadow map covers 60 m ahead of the camera at 4096² and fades out at its edge (no hard line where shadows stop); soft styles filter it with bilinear PCF (no stair-steps); AO radius follows the resolution and skips things standing off a wall (no dark halos). Rooms and shop interiors: give their materials `mat(color, map, { amb: .45 })` so they get less sky light than the street.
- **What makes it look professional, not generated**: one style per clip, held; motion with weight (`kit.keys`, references/animation.md), not constant-speed slides; cuts on action and film-grammar framing (`framing: ok`); captions short and timed to the voice; a real mix (the `audio` skill, loudness-checked); 30 fps for talk, 60 fps only for fast action; check one still at full size before every long render.
- Resolution: Remotion renders at 1× device pixels, so `--ss` is the only supersampling; don't raise `scale` instead (it also scales captions and the canvas size).


## Motion graphics

For timed type, orbital cameras and object-based transitions, use [kit.motion](references/motion-graphics.md) and [example-motion.src.html](assets/example-motion.src.html). Existing clips opt in per shot. Pick one [motion personality](references/motion-personality.md) per video (`kit.run({motion:'premium'})`) so every entrance, pop and caption shares one easing set.


## Connected episodes

For recurring characters, clue reveals or crossovers, use [cinematic-universe](../cinematic-universe/SKILL.md) before storyboarding. Check the release order and hand off the generated beats to the director.
