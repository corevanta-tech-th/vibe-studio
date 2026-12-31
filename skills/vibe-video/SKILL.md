---
name: vibe-video
description: "Make short 3D story clips and motion graphics in code with Three.js, exported as a playable page and an MP4 with sound — no AI video, no Blender. Use for 'make a 3D clip / cartoon explainer / Shorts story', 'ทำคลิป 3D', 'คลิปการ์ตูนสั้น', 'วิดีโอเล่าเรื่องแนวตั้ง': a realistic place built from scratch for each story, characters with lip-sync and poses, retro (PS1, N64, VHS) or modern (soft, toon, clay, anime, noir) looks on request, rainy nights with real lamps and wet reflections, film-grammar camera shots for 9:16, 4:5, 1:1 or 16:9, VFX (impacts, spells, lightning, weather), Thai captions and voice, keyframed motion with real weight. Also 'ทำโมชั่นกราฟิก', 'ซับไทยตามจังหวะ': moving type, Thai kinetic captions, orbit cameras and match cuts for explainers and launches. Not for editing a video the user supplied, AI-generated footage or slide-style videos. For a logo animation, 2D or Blender use animation-director; for sound alone use audio."
---

# Vibe Video

For expressive acting, two-handed props or word highlights, see [the short-form walkthrough](references/short-form.md). Use `scripts/doctor.py` for dependency checks and `scripts/check.py --strict` for sampled visual checks. Render to distinct output paths for simultaneous jobs.

Story clips in the "3D cartoon explainer" format (characters in a set, cameras cutting and whip-panning, word-by-word captions) built entirely from code. All pieces live in one library, `assets/kit.js`, so a new clip = write its place from its story + write a shot list. Never rebuild the engine from scratch, and never reuse a place.

## Files

**The kit and the page** (never rebuild the engine)
| file | use it for |
|---|---|
| `assets/kit.js` | the library: `createKit(THREE, renderer)` → styles, sets, sun + shadows + sky/ground light, characters, poses, faces, props, shot runner, post pass |
| `assets/people.js` | the smooth body, face, hair and cloth of the `human` and `chibi` rigs (references/characters.md "Two looks") |
| `assets/clip-page.html` | **the empty page every clip starts from**: engine, captions, player. No scene, no shots |
| `assets/sets/00-parts.js` | `kit.parts`: rounded shapes, PBR materials, the builder and small things (references/api.md "Building parts") |

**Technique demos.** Each `assets/example-*.src.html` page shows how one feature is called, and doubles as a test. Open one to see a call at work, never as a place, layout, palette or shot list to copy: every clip builds its own place (references/scenes.md).
| page | shows |
|---|---|
| `example-realism` | refraction, caustics, bounce light, light through petals, wind, each before and after (`?tech=gi&off=1`) |
| `example-waterfall` | one scene upgraded in 10 steps (`?stage=4` holds one) |
| `example-shots` | every composed camera shot with `shot: {...}`; `?guides=1` draws the thirds |
| `example-weight` · `example-terrain` | keyframes with mass · procedural walking on stairs and ramps (experimental) |
| `example-spell` | `kit.spell`, `lightning`, poses timed to the hit |
| `example-rain` | lamps, wet ground, reflections at puddle level |
| `example-hdri` · `example-textures` | HDRI light, scanned ground and a CC0 model · the texture library, plain and `~paint` |
| `example-soi` + `example-soi.lines.json` | voiced dialogue with lip-sync, reactions, props held in two hands |
| `example-story` · `example-office` | props animated from the clock · light, screens and windows driven by hand (`kit.U`), a copy block for `copydeck.py` |
| `example-motion` | motion graphics (`kit.motion`) |

| file | use it for |
|---|---|
| `assets/playground.src.html` | look at every rig × pose × face × style in a plain studio or on the demo street × variant (and a 4-rig lineup) |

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
| `scripts/openverse.py`, `setup_audio.sh` | CC music & SFX from Openverse with credits · installs the optional earshot engine (sfxwright comes with the audio skill) |

**References** (read the one the step needs)
| file | covers |
|---|---|
| `references/api.md` | every kit function and option, and "Extending" |
| `references/camera.md` | `shot: { size, on, angle, side, lens, move, roll }` auto-framing, thirds and look room, 180° rule, lenses, moves, 9:16 safe zones, which shot for which beat |
| `references/realism-checklist.md` | the 15 techniques every new clip is planned against, built with and checked for |
| `references/scenes.md` | the place card, how to write a place from the story, shot-list format |
| `references/styles.md`, `characters.md` | style menu, "Light and shadow", "Night, lamps, rain and wet streets", rig proportions and pose maths, imported CC0 characters (`kit.actor`) |
| `references/animation.md` | `kit.keys()` keyframes (characters, props, camera), eases, `mass` / anticipation / follow-through / squash / lean, the 12 principles, physics timings for falls and bounces |
| `references/motion-graphics.md`, `motion-personality.md` | moving type, Thai kinetic captions, orbit cameras, match cuts; one easing set per video |
| `references/vfx.md` | impact, spell, lightning, glow, particles, cartoon marks, text pops, screen effects, `?calm=1` reduced motion, budgets |
| `references/audio.md` | sound layers, triggers, engines, Openverse licensing |

Also: `assets/fonts/` (Kanit 800 Thai+Latin, OFL) and `assets/remotion-addon/` (optional, see the end).

## Default look for new clips

Unless the person names another look, every **new** clip is realistic. The standard is [the realism checklist](references/realism-checklist.md), 15 techniques that must be visible in the clip's own frames; there is no example scene to match or copy.

- Style `real`; realism wins over stylised choices (true scale, material variation and wear, contact shadows, restrained bloom and grade). If it costs render time, take it and say how long it took.
- **No boxy, hard-edged shapes.** Model with `kit.parts` (rounded shapes, bent tubes, turned profiles, lofted skins) and `kit.subsurf` / `kit.softBox` / `kit.rock` (subdivision surface, smooth shading, creases where wood, stone or frames must stay readable).
- New materials: `kit.parts.M` / `kit.pbrProc` or CC0 PBR from the library, with wear (`peel`, `weather`, `moss`); effects from `kit.vfx`, `kit.impact`, `kit.air` and `kit.grade` (references/vfx.md): lit by the scene and moving by real physics. Never hand-made square, flat or fading sprites.
- Light and water that behave: `kit.gi` for porches, rooms and anything beside a strong colour, `kit.clearWater` for ponds and streams seen from above (`kit.pool` for a far or night mirror), `thin` on leaves, petals and paper with the sun behind them, `kit.petals` when there is wind (references/api.md "Realism kit").
- Dense maps: `kit.undergrowth` / `kit.foliage` (references/api.md "Dense nature").
- Old looks (`ps1`, `n64`, `soft`, `toon` …) stay available when asked for by name. Existing clips are not restyled.

## Workflow

1. **Pick** (ask only what the request leaves open; otherwise choose and say so in one line):
   style — retro (`ps1` `n64` `gameboy` `vhs`) or modern (`soft` `clean` `pastel` `clay` `anime` `toon` `real` `noir`) · place: a **place card** written from the story (references/scenes.md), variant `day` `golden` `night` `rain` `snow`; in the vibe-studio plugin the `set-builder` agent can build and test a large one · rig (`human` `chibi` `block` `paper` `psx` = low-poly GLB body, `body: 'male'|'female'`) · cast looks · story beats.
2. **Direct, then write the shot list.** In the vibe-studio plugin, the `director` skill plans the clip (subtext, beats, staging, shot list, optional director style) and ends with "Translate to vibe-video", which maps every row to the parameters below; use it for anything longer than a single gag, or whenever the user names a director, a genre or a mood. Shot list (scenes.md format): 1.5-3 s a shot, about 6-10 shots in 15-20 s (a quiet scene or a held peak may run to 4 s), every shot = camera from/to + look from/to + caption words + what each character does. Prefer composed shots: `{ t, shot: { size: 'mcu', on: 'hero', angle: 'low', side: 35 }, caps }`. The kit frames the rig live by film rules (references/camera.md). Use raw `cam`/`look` only for shots with no character.
3. **Copy** `assets/clip-page.html` (the empty page) to the working dir as `<clip>.src.html` and write:
   - `PLACE` from the place card, then the cast after `kit.buildScene`, above `/*@VOICES*/`: `kit.makeCharacter({...}).at(x, z)` (1.7 m tall in a `real: true` place, smooth body and face in style `real`)
   - `SHOTS` array (`fadeIn`/`fadeOut` seconds, `fadeColor`, `whip`, `shake`) — a caption `{ who: 'hero', text: '…' }` makes the character named `hero` talk (lip-sync + nod); plain strings are narration
   - pages end with `kit.run({ duration, frame: frameAt, shots: SHOTS, mood })` (loop, `?t=` freeze, `?render=1` for render.py) — keep it
   - Depth of field is on in the modern styles and focuses on each shot's `look` target; per shot `focus: 'name'`, `dof: 0..1`, rack focus `focus: [from, to]` + `rack: [t0, t1]`, animated `dof: [a, b]` (scenes.md).
   - VFX in `build()`: `kit.impact({t, at, power, beat})` for any hit (light, contact flash, air ripple, sparks, dust, debris, ground scar) — mark the story's peak `beat: 'climax'`; the kit spaces hit-stops and flashes (`kit.impactPlan()` says why), the director's plan says which hit gets an impact frame and which kind: `frame: 'light'` or `frame: 'ink'` there, nothing on the rest; `kit.impactOn(track)` for keyed landings, `kit.vfx('sparks', {t, at})`, `kit.mark('!', {follow: rig, t})`, `kit.textPop('ตูม!', {t, at})`, `kit.screen('punch', {t})`, `kit.spell({t, from, to})` for magic (charge → shot → hit), `kit.vfx('lightning', {t, at})`; `?calm=1` = reduced-motion version (references/vfx.md)
   - `frameAt(T)` → per-character pose changes with `rig.act(T, [[t, pose, face?], …], { mass })` (weighted blend, never a bare `if (T > t) pose(...)` snap) / `face(name)`, held props with `rig.carry(prop, { use: 'look' | 'show' | 'call' })` so a phone screen faces its reader, prop animation
   - moves (walks, drops, hops, camera paths): `kit.keys({...}, { mass })` tracks applied in `frameAt` (references/animation.md)
   Need something the kit lacks (a pose, a style, a part)? Write it **in the clip's page** (api.md "Extending in the page"). Never edit `kit.js` or `assets/` of an installed plugin: an update replaces the folder, and the clip would build differently on another computer. To reuse a part, copy it from the earlier clip's page.
4. **Build + verify**: `python3 scripts/build.py page.src.html page.html` then `python3 scripts/check.py page.html out --views "t=<mid of each shot>" [--aspect 16:9]` and Read `out/sheet.png`. Fix every `errors:` and `framing:` line, then go through references/realism-checklist.md: "Look at the shots", then the 15 techniques. Fix what is missing and re-check.
5. **Deliver** the MP4 (next step). The built page plays in a browser too: offer it as an artifact when the person wants to tweak the clip, and publish it only when they say yes.
6. **MP4 with sound**
   - Draft: `python3 scripts/render.py page.html draft.mp4 --sfx --draft` (full size, `--ss 1`, CRF 23, JPEG q90 frames; `--from 4 --to 8` renders one part).
   - Other ratios: add `--aspect 4:5 | 1:1 | 16:9` (1080×1350, 1080×1080, 1920×1080). For one page that serves both 16:9 and 9:16, compose with `?protect=9:16` (references/camera.md "Aspect ratios").
   - Final: `python3 scripts/render.py page.html out.mp4 --sfx [--audio voices.mp3] [--music track.mp3 --music-credit "…"] [--fps 60] [--params "style=soft"]` → Remotion on the GPU, `--ss 2`, raw frames (JPEG q100 fallback), x264 CRF 14 `medium`, bt709, tabs `--concurrency auto` (section "Final master"). There is no other MP4 path: never record the screen or pipe screenshots into ffmpeg. Before a long render, look at one full-size still (`npx remotion still`).
   - `--sfx` adds music, ambience, cut swishes, whip whooshes, footsteps, fall impacts and a closing sting, synced to the page (references/audio.md). Better sounds: `scripts/setup_audio.sh`. Real recordings: `--sfx-lib <folder>` after `scripts/sfxlib.py scan <folder>` (references/audio.md "Recorded sound effects"). Music: `scripts/openverse.py`.
   - Send the MP4 with the file tool, plus `<out>.credits.txt` when it lists third-party music.
7. **Voice** (every clip has a narrator unless the person wants it silent; characters speak too when the brief gives them lines or asks for dialogue; write narration and lines with [director's rules](../director/references/dialogue.md))
   - Write `lines.json`: `[{ "who": "narrator", "t": 0.2, "text": "…" }, …]`, one line per caption in `SHOTS`, same words, `t` = when it starts. `narrator` needs no rig. A line with `who` = a rig's `name` moves that rig's lips. Both kinds go in the same file, in time order, without overlapping. `"audio": "file.wav"` uses a recording. Example with characters: `assets/example-soi.lines.json`.
   - `python3 scripts/voices.py lines.json voices --captions --duration <DUR>` makes `voices.js`, `timeline.json` and `mix.wav`. Voice, best first: the person's recordings, Paxa Labs (`--tts paxa`, the only one here that plays a line's `feeling`; needs their key and credits, `references/short-form.md` "Paxa voices"), their own TTS through `--provider`, a Windows voice (`--tts windows`), and `--tts thai`, a robotic offline draft (`pip install espeakng-loader`) that is for timing only: say so and don't call the clip final with it.
   - `python3 scripts/build.py page.src.html page.html --voices voices/voices.js` → `render.py … --audio voices/mix.wav --sfx`.
   - Manual route: `scripts/envelope.py` → `kit.voice('hero', env, startSec)` in `build()`, mix the files yourself, pass `--audio`.
   - Lip-sync is checked on recorded Thai narration (mouth wide on the loudest frame, closed in pauses), English TTS and the Thai draft TTS.

## Rules that bite

- There are no ready-made sets. `kit.buildScene('forest')` and the like throw; `'soi'` is only the demo and test street.

- Everything goes through `kit.mat()` (one shader). A MeshStandardMaterial ignores every style switch. Real-world assets too: `kit.environment` / `kit.surface` / `kit.pbr` / `kit.model` feed the same shader (references/api.md "Real-world CC0 assets"); never add GLTFLoader, RGBELoader or PMREM.
- Need a material (wood, brick, rusty metal, cloth, roof tiles…)? Take it from the library first: `python3 scripts/cc0.py library` → `"wall": "tex:lib:brick/red"` in `/*@ASSETS*/` → `kit.pbr(ASSETS.wall, { fallback: '#9c4a36' })` or `kit.surface('wood', …)`. For toon, paper or painted styles (Arcane-like) add `~paint` so a photo texture doesn't fight the drawn look.
- CC0 assets are fetched at build time, never committed and never loaded at play time (render.py blocks the network). If one can't be fetched the page still builds and keeps the kit look; ship `<out>.credits.txt` with the clip (Poly Haven asks for "Powered by Poly Haven").
- Characters face **+z**; joint `rotation.x` negative = swing forward, positive = backward (knee bend).
- All randomness through `kit.rnd()` (seeded) — needed for repeatable frames in render.py.
- Characters are scaled to one height whatever the rig: 1.7 m in a place that returns `real: true`, 2.5 units in a retro one (`height` changes it). Build doors, seats and steps at true size and don't scale people to fit.
- `paper` rig always turns to the camera and converts swings to in-plane swings: side-on shots read as 2D cut-outs, which is the point.
- Light is part of the story: set sun direction/colour per shot or beat via `kit.U` (styles.md "Light and shadow"); `kit.noCast()` ceilings and glass.
- Crisp, not hazy: keep `crispTex` styles for small textures; paper rigs cast only a contact blob (no streaky sun shadow); AO ignores big depth jumps (no halos).
- Animate with `kit.keys()` and a `mass`, not hand-written `lerp`: it gives slow in / out, anticipation, follow-through and squash for free (references/animation.md). Drops take `√(2h/9.8)` s whatever the mass; hold the camera still for jumps. Walks use the classic pose with `ease: 'cruise'`. Experimental (off by default): `{ gait: true }` on a track gives procedural walks and runs with feet locked to the ground, and is needed for stairs and ramps (`kit.props.stairs` / `ramp` / `kit.walkable`).
- Film grammar is checked on real camera positions: 30° rule, 180° line (buffer shot on the line to cross), eyeline match in shot / reverse shot. `side` is relative to each character's facing: two characters facing each other take mirrored values (35 / −35), not the same sign. Mark deliberate breaks `jump`, `cross` or `scene: true` instead of ignoring the warning.
- Cameras must stay outside buildings and trees: note the clear lanes in the place's `spots`.
- Close-ups: frame the face from the front ¾ and keep monitors/props out of the line of sight; put captions at ~70% height so they sit under faces.
- Thai text: captions in HTML (Kanit embedded); signs drawn with `parts.art` render Thai too (Kanit; the page waits for `document.fonts.load` before it builds).
- Build repeated things with `parts.proto` + `builder().use`; keep a place under about 1.5 million triangles and 900 draws.
- Hits: one `t` drives the pose, the VFX and the sound (from a key, `spell().hit` or `impactOn`). Don't add `screen('flash'|'hitstop'|'impactframe')` by hand for a hit: the impact director spaces flashes ≥ .34 s, an impact frame comes from `frame: 'light'` or `'ink'` on the hit the plan names (none is needed, and none comes by itself), and the sound follows its tier.
- An empty flat ground wider than ~3 m in shot is a bug, and so is anything with a hard square edge (references/realism-checklist.md "Faults").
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

For timed type, Thai kinetic captions, orbital cameras and object-based transitions, follow [the motion guide](references/motion-graphics.md) (`kit.motion`) and [example-motion.src.html](assets/example-motion.src.html). Existing clips opt in per shot. Pick one [motion personality](references/motion-personality.md) per video (`kit.run({motion:'premium'})`) so every entrance, pop and caption shares one easing set.

