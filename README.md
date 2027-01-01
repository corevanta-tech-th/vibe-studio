# Vibe Studio by ManaphatDev

Make short 3D story clips entirely in code, from idea to MP4 — no AI image or video generation.

![Five frames made with Vibe Studio: a small country station at sunset, its bell, a bench with a basket and a hat, and a coconut ice-cream cart, wide and close](docs/images/places.jpg)

Every picture on this page is a frame rendered by the plugin.

## What it can do

### A new place for every story

There are no ready-made sets. `/clip` writes the place from the story: smooth shapes, materials that show wear, dense dressing, one clear source of light. It is then checked against [15 realism techniques](skills/vibe-video/references/realism-checklist.md).

### Things have weight

For each event the director works out what follows from it, when, and what stays that way. Below, a stone mortar slips onto a table: the boards give, everything on them jumps, dust creeps out from under it, and the chillies and the spoon end up somewhere else.

![A stone mortar lands on a kitchen table: before, a tenth of a second after, and four tenths after](docs/images/weight.jpg)

None of it is a must. Which scene is quiet, epic or the peak, and what leads the peak (weight, light, camera or sound), is chosen per story: [cause and effect](skills/director/references/cause-and-effect.md).

### Effects that move and take the light

![Dust, smoke, fire, sparks, an explosion and flying leaves in the same yard](docs/images/effects.jpg)

Fire comes from a small fluid simulation, smoke and dust are lit by the sun, sky and lamps of the scene and lean with its wind, sparks arc, bounce and go out, and all of them light what stands near. They work from a cup on a table to a truck.

![Fire, smoke and sparks moving](docs/images/effects.gif)

### Two impact frames, and the director picks

![The same hit with each impact frame: the contact lights the forest, then the picture is thrown outwards; or two drawn black-and-white frames](docs/images/impact-frames.jpg)

| | What it is | When it fits |
|---|---|---|
| `frame: 'light'` | for a moment the contact is the only light, then the picture is thrown outwards | the viewer should believe the hit |
| `frame: 'ink'` | two drawn black-and-white frames with rays from the contact | the story steps outside realism, like a manga blow |

No hit gets one by itself. Flashes stay at least 0.34 s apart, and `?calm=1` renders a version without impact frames for viewers who are sensitive to flashes.

### Recent versions

| Version | What changed |
|---|---|
| 0.20.0 | before a new story the director sends one message with up to three questions, answered with a few digits: which of three stories made from your idea, who tells it, and how it ends. It skips what you already said, recommends an answer to each, and on "you choose" it chooses and says what. It also knows three ways to lay a story out (a strange rule and one tiny move with a huge result, one person stuck in one place for years, and a loop) and picks the first two by itself when the idea calls for them; most ideas call for neither, and the loop is used only when you pick it. Adapted from SoovWrld's guides, see [the list](skills/director/references/story-genres-sources.md) |
| 0.19.0 | the director writes the story itself by genre: comedy, satire, mystery, suspense, horror, drama, romance, warm, science fiction, fantasy and action. Each one settles who knows what, the kind of turn, how the middle gives things away, how people talk and which ending suits it, where before the genre only changed the camera, light and sound. With no genre named it offers three, each with its own story and ending, and two genres can be mixed. Every entry was checked against published writing, and [the list](skills/director/references/story-genres-sources.md) says which works were opened and which are known only through someone else |
| 0.18.0 | hooks for fiction are chosen by the question they open and no longer scored; the scorer reads whole Thai words and marks down two questions in one line. One script check of ten questions, answered with proof, replaces four lists. The guides now agree on when the answer comes (at or after 60 %) and that no line names a feeling; narration length is measured in seconds, not words; the timing numbers say they are starting values |
| 0.17.0 | the director asks how the clip should end before it writes anything: an open question (default), the viewer picks a side, a character's last line, or an invitation to save, follow or comment, which is never added unasked. Before the hook it settles what the character wants, what it costs, what runs out and what the viewer will wrongly assume, and it keeps true stories (nothing invented) apart from fiction. Characters' lines sound like real life and carry a feeling, each in the way that character's temper lets it out. `voices.py --tts paxa` plays that feeling with a Paxa Labs voice (your own key and credits) |
| 0.16.0 | the director plans what comes after the hook: a short setup, rehooks that bring something new (one in a short clip, about every 30 s in a 2-minute story), the payoff, then a close with one ask |
| 0.15.0 | the narrator talks like a friend telling a story: short sentences, nothing the picture already shows, a gap before the point. Characters' lines are written like real talk: unfinished, cutting in, no feeling named, each voice its own; blank fields in a dialogue brief are filled without asking |
| 0.14.0 | six skills instead of nine, one owner per job: `motion-graphics` is now part of `vibe-video`, `cinematic-universe` part of `director`, `sfxwright` part of `audio`. Nothing they did is gone; only the three names are |
| 0.12.2 | the place is written before the shots and the director stages from it; the realism checklist says what each style and an indoor place must show; built-in music for calm, action and fun, changed on the cut where a shot asks for it; the pace check reads times kept in constants; the reviewer looks at the draft, so problems are found before the slow render; the director's guides are about clips built in code only, with one shot length (1.5-3 s) everywhere. A page that asked for `calm` and has no music folder now gets calm music instead of the lo-fi beat |
| 0.12.1 | the narrator gets a real voice in every clip; people are smooth in the realistic style, with drawn faces and cloth, and 1.7 m tall beside real doors; vertical clips open close. Pages that relied on people being 2.5 tall in a `real: true` place look different when built again: pass `height` to keep the old size |
| 0.12.0 | the drawn impact frame is back beside the light one, small smoke and dust hold together up close, this page has pictures |
| 0.11.0 | fire, smoke, dust, sparks, explosions, leaves, rain and lightning rebuilt; impact frames only where the director asks. Pages that relied on an automatic impact frame look different when built again |
| 0.10.0 | every clip gets its own place, the block-style sets are gone; the director plans energy, cause and effect |

## Quick start

**1. Install the plugin** in Claude Code:

```
/plugin marketplace add corevanta-tech-th/vibe-studio
/plugin install vibe-studio@vibe-studio
```

**2. Install what the scripts need** (once per computer): Python 3.10 or newer, Node.js 20 or newer, and FFmpeg with ffprobe on your PATH.

| System | Command |
|---|---|
| Windows | `winget install Python.Python.3.12 OpenJS.NodeJS.LTS Gyan.FFmpeg` (then open a new terminal) |
| macOS | `brew install python node ffmpeg` |
| Ubuntu / Debian | `sudo apt install python3 python3-venv nodejs npm ffmpeg` (Node.js 20+: check `node -v`) |

**3. Set up the plugin folder.** Claude Code keeps an installed plugin in a folder named after its version:

| System | Plugin folder |
|---|---|
| Windows | `%USERPROFILE%\.claude\plugins\cache\vibe-studio\vibe-studio\<version>` |
| macOS / Linux | `~/.claude/plugins/cache/vibe-studio/vibe-studio/<version>` |

`<version>` is the plugin's version, for example `0.16.0`. Open a terminal in that folder and run (on Windows use `.venv\Scripts\python` instead of `.venv/bin/python`; on Linux add `--with-deps` to the Chromium line):

```
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
npm ci --prefix skills/vibe-video/assets/remotion-addon
.venv/bin/python skills/vibe-video/scripts/doctor.py
```

`doctor.py` prints the plugin folder it checks, then OK or FAIL for every part with the command that fixes each FAIL. A plugin update installs into a new version folder, so run this step again after each update (`doctor.py` shows FAIL until you do). If you work from a clone of this repository instead, run it in the clone.

**4. Make your first clip.** In Claude Code type `/clip a 15 second rainy night in a Thai soi, two friends share one umbrella`. Claude writes a new place for every clip, from its story. To test the installation, render one of the demo pages:

```
.venv/bin/python skills/vibe-video/scripts/build.py skills/vibe-video/assets/example-rain.src.html outputs/rain/rain.html
.venv/bin/python skills/vibe-video/scripts/render.py outputs/rain/rain.html outputs/rain/rain.mp4 --sfx --draft
```

The MP4 comes out at 1080×1920 with sound mastered to −14 LUFS, the level YouTube Shorts, TikTok and Reels play at (`--no-loudness` keeps the raw mix). Drop `--draft` for the final quality render. Windows users with a voiced clip can follow the [Windows walkthrough](skills/vibe-video/references/short-form.md).

**Characters.** The kit's own rigs (`human`, `chibi`, `block`, `paper`, `psx`) need nothing extra. For rigged, animated CC0 characters (Quaternius or Kenney packs), see "CC0 characters" in [references/characters.md](skills/vibe-video/references/characters.md).

| Skill | What it does |
|---|---|
| `/clip` | One command: place → direct (three hook options) → build → check → sound → pace check → review of the draft → render → deliver → title/cover/caption package |
| `director` | Stories in eleven genres that differ in what happens and not only in how they look, one short message of questions before it writes (which story, who tells it, how it ends), three optional ways to lay a story out, stakes and a fair false guess, subtext, the energy of each scene and what follows from each event, a required hook for the first 3 seconds (21 hook formulas with Thai examples and a 5-property scorer), body and rehooks that hold viewers to the payoff, beats, director's book, blocking, shot list, continuity, sound and edit plans, optional style of one of 20 directors, then translation into vibe-video shots. Also connected series: recurring characters and places with IDs, clues and payoffs, crossovers and release order, checked by a script |
| `animation-director` | The six-cue direction layer (light, texture, depth, motion, effects, sound): studies a reference, writes a one-page score, checks stills before animating, applies the twelve principles with starting numbers, scores the finished piece on a 10-point delivery check; also routes to Blender or a 2D canvas page and matches actions to a music track's hits |
| `vibe-video` | Three.js clips exported as a playable page and an MP4: characters, a realistic place built from scratch for every clip and checked against [15 techniques](skills/vibe-video/references/realism-checklist.md), 12 looks, film-grammar cameras for 9:16 / 4:5 / 1:1 / 16:9, keyframes with weight, rainy nights with lamps, shadows and wet reflections, fire, smoke, dust, sparks and blasts lit by the scene and moved by physics, two impact frames, Thai captions and voices. Also motion graphics: Thai kinetic captions timed to words, orbit cameras and object-based match cuts (`kit.motion`) |
| `audio` | Music, ambience, SFX, Foley, voices, ducking, loudness-targeted mix and QC. Also single sound effects: planning, 22 code-made recipes (click, rain, beep, footstep, impact…), variation sets, loops, measured checks and per-file provenance, with the bundled sfxwright |
| `shorts` | Around the render: a pace check from the page before the slow final render, a title + cover + caption + hashtag package linted against the clip (Thai width, the promise the first 3 s must keep), a full Instagram caption check that understands Thai hashtags and closing questions, the retention curve read back to the shot people left at, niche outliers ranked by each channel's own median, and a channel audit that ends in one fix. Never uploads or posts |

| Agent | What it does |
|---|---|
| `clip-reviewer` | Reviews a finished clip with fresh eyes (every shot's frame, the realism checklist, lint, the MP4) and reports problems with timestamps and fixes; never edits |
| `set-builder` | Builds the clip's place or a hero prop in code from its place card: smooth shapes, PBR materials with wear, dense dressing, lamps; tests it from every camera and marks it against the realism checklist |

## Realism examples

Same set, same camera, with each technique off and on. All five are in [`example-realism.src.html`](skills/vibe-video/assets/example-realism.src.html); how to call them is in the [API notes](skills/vibe-video/references/api.md) under "Realism kit". The other example pages are listed in [vibe-video](skills/vibe-video/SKILL.md).

| Technique | Before | After |
|---|---|---|
| **Water refraction**<br>`kit.clearWater` | <img src="docs/examples/realism-refraction-before.jpg" width="200" alt="Water refraction, before: the old mirror pool"> | <img src="docs/examples/realism-refraction-after.jpg" width="200" alt="Water refraction, after: see the bed, stones and fish through the ripples"><br>see the bed, stones and fish through the ripples |
| **Caustics**<br>`kit.clearWater({ caustics })` | <img src="docs/examples/realism-caustics-before.jpg" width="200" alt="Caustics, before: clear water, flat light"> | <img src="docs/examples/realism-caustics-after.jpg" width="200" alt="Caustics, after: sunlight focused by the waves dances on the bottom"><br>sunlight focused by the waves dances on the bottom |
| **Global illumination**<br>`kit.gi` | <img src="docs/examples/realism-gi-before.jpg" width="200" alt="Global illumination, before: flat sky light"> | <img src="docs/examples/realism-gi-after.jpg" width="200" alt="Global illumination, after: colour from the red wall reaches the plaster, ceiling and ball"><br>colour from the red wall reaches the plaster, ceiling and ball |
| **Subsurface scattering**<br>`mat({ thin })`, `kit.blossoms` | <img src="docs/examples/realism-sss-before.jpg" width="200" alt="Subsurface scattering, before: petals block the light"> | <img src="docs/examples/realism-sss-after.jpg" width="200" alt="Subsurface scattering, after: the sun behind the petals glows through them"><br>the sun behind the petals glows through them |
| **Wind**<br>`kit.petals`, `mat({ flutter })` | <img src="docs/examples/realism-wind-before.jpg" width="200" alt="Wind, before: nothing falls"> | <img src="docs/examples/realism-wind-after.jpg" width="200" alt="Wind, after: petals let go, tumble, drift and land"><br>petals let go, tumble, drift and land |

Open one yourself: build the page, then add `?tech=caustics` (`refraction`, `caustics`, `gi`, `sss`, `wind`) and `&off=1` for the "before".

```
.venv/bin/python skills/vibe-video/scripts/build.py skills/vibe-video/assets/example-realism.src.html outputs/realism/realism.html
```

## Motion graphics

Part of `vibe-video`: see [the motion guide](skills/vibe-video/references/motion-graphics.md). Render the 6.5-second vertical example from the plugin folder.

```
.venv/bin/python skills/vibe-video/scripts/build.py skills/vibe-video/assets/example-motion.src.html outputs/motion-lab/demo.html
.venv/bin/python skills/vibe-video/scripts/render.py outputs/motion-lab/demo.html outputs/motion-lab/Vibe-Motion.mp4 --aspect 9:16 --draft --sfx
```

## Automatic music (v0.7.0)

Set VIBE_MUSIC_LIB to a directory containing Calm, Tension, Action, Fun and Sad subfolders.
On Windows run `setx VIBE_MUSIC_LIB "C:\music"` and reopen your terminal.
Use `render.py page.html out.mp4 --sfx` with the built-in soundtrack engine.
Use `--music-lib PATH` for a different root or `--music track.mp3` to override the selection.

Set `mood` on each shot, for example `{t:[0,3], mood:'tense', ...}` then
`{t:[3,6], mood:'action', ...}`. Rebuild existing pages with build.py.
Unmarked shots use the clip mood. Supported values are calm, tense/tension, action,
light/fun and sad. Matching consecutive shots share one track. A missing required
folder falls back to synthesized music for the clip. The separate --audio-skill path
uses its own music settings.

Provide your own licensed tracks. Include the filename and credit on one line in
each folder's LICENCES.md for the .music-files.json report. No media library is bundled.

## Connected episodes

For recurring characters, clue reveals or crossovers, use the director's [series plan](skills/director/references/series.md) before storyboarding. Check the release order and hand off the generated beats to the director.

## After installing

Since 0.14.0 there are six skills instead of nine. `motion-graphics` is part of `vibe-video`, `cinematic-universe` is part of `director`, and `sfxwright` is part of `audio`. Ask for the same things as before; only those three names are gone. If you run their scripts yourself, `sfx.py` is now in `skills/audio/sfxwright/scripts/` and `universe.py` in `skills/director/scripts/`.

If you also have `vibe-video` or `audio` as separate skills in your account, turn those off so the plugin's copies are the only ones used.

## Tests

Run `python -m unittest discover -s tests -v` after setup. The browser tests use local Three.js and Playwright Chromium. The eSpeak test skips when its optional package is absent.
`tests/test_examples.py` builds every example page and the playground and opens each at about 20 %, 50 % and 80 % of the clip; GitHub Actions runs the whole suite on every push to `main` and every pull request. Keep production assets and voice profiles outside the plugin directory.

## Credits and licences

vibe-studio is released under the MIT licence (`LICENSE`). Parts adapted from other projects keep their own licences, listed in `THIRD_PARTY_NOTICES.md`.


- `director` is adapted from **DirectorSKILL / cinematic-director v2.1.0** by wangzhang-wu (https://github.com/wuwangzhang1216/DirectorSKILL), MIT licence, included as `skills/director/LICENSE`. The AI-generation parts were removed and a vibe-video translation step was added.
- The hook step in `director` (`skills/director/references/hooks.md`) is adapted from **storytelling-hooks** in *storytelling-skills* by Muhammad Yasin (https://github.com/yaxeen/storytelling-skills), MIT licence, included as `skills/director/LICENSE-storytelling-skills`. Rewritten for vibe-video clips and a Thai audience.
- The story shapes in `director` (`skills/director/references/story-shapes.md`) are adapted from the story recipes in **soovwrld-ultimate-animation-kit** by SoovWrld (https://github.com/Soovier/soovwrld-ultimate-animation-kit), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Rewritten and changed; none of its code, characters or pictures are here.
- The hook formula bank and scorer in `director` and the `shorts` skill (packaging, pace, retention, outlier and audit ideas, channel profile) are adapted from **youtube-agent-skill** by Jake Schincariol (https://github.com/jakeschincariol/youtube-agent-skill), MIT licence, included as `skills/director/LICENSE-youtube-agent-skill` and `skills/shorts/LICENSE-youtube-agent-skill`. Rebuilt for 3D vertical clips and Thai; the comment-reply, upload-planning and chapter skills were left out.
- The Instagram caption linter in `shorts` (`caption.py`) is adapted from **instagram-agent-skill** by Jake Schincariol (https://github.com/Jakeschincariol/instagram-agent-skill), MIT licence, included as `skills/shorts/LICENSE-instagram-agent-skill`. Rebuilt for Thai; the other parts were left out (see `skills/shorts/references/adaptation.md`).
- `vibe-video` and `audio` by ManaphatDev.
- `sfxwright` is bundled from **sfxwright v0.6.2** by Mark Rogers (https://github.com/m4bwav/sfxwright), MIT licence, included as `skills/audio/sfxwright/LICENSE`.
- `skills/vibe-video/assets/models/psx-male.glb` and `psx-female.glb`: "[PS1/PSX] Character Basemesh Male / Female" by Firewarden (https://sketchfab.com/Firewarden), CC BY 4.0 (see `skills/vibe-video/assets/models/LICENSE.txt`). Clips that use the `psx` rig must credit them. Kanit font: SIL Open Font License (see `skills/vibe-video/assets/fonts/`).
- HDRIs, textures and models fetched by `skills/vibe-video/scripts/cc0.py` come from Poly Haven (polyhaven.com) and ambientCG (ambientcg.com), both CC0. `skills/vibe-video/assets/texture-library.json` is a curated list of 50 of their CC0 textures in 10 categories (ids only, no images). Nothing is stored in this repository; each build writes `<clip>.html.credits.txt` with what it used. Powered by Poly Haven.
