# Vibe Studio by ManaphatDev

Make short 3D story clips entirely in code, from idea to MP4 — no AI image or video generation.

| Skill | What it does |
|---|---|
| `/clip` | One command: direct (three scored hook options) → build → check → sound → pace check → render → deliver → title/cover/caption package |
| `director` | Subtext, a required hook for the first 3 seconds (21 hook formulas with Thai examples and a 5-property scorer), beats, director's book, blocking, shot list, continuity, sound and edit plans, optional style of one of 20 directors, then translation into vibe-video shots |
| `animation-director` | The six-cue direction layer (light, texture, depth, motion, effects, sound): studies a reference, writes a one-page score, checks stills before animating, applies the twelve principles; also routes to Blender or a 2D canvas page and matches actions to a music track's hits |
| `vibe-video` | Three.js clips exported as a playable page and an MP4: characters, sets (Thai soi, city, office, forest, canyon, site), 12 looks, film-grammar cameras for 9:16 / 4:5 / 1:1 / 16:9, keyframes with weight, rainy nights with lamps, shadows and wet reflections, VFX, Thai captions and voices |
| `audio` | Music, ambience, SFX, Foley, voices, ducking, loudness-targeted mix and QC |
| `sfxwright` | Sound-effect planning with 22 code-made recipes (click, rain, beep, footstep, impact…), variation sets, loops, measured checks and per-file provenance; `audio` uses it as an engine automatically |
| `shorts` | Around the render: a pace check from the page before the slow final render, a title + cover + caption + hashtag package linted against the clip (Thai width, the promise the first 3 s must keep), the retention curve read back to the shot people left at, niche outliers ranked by each channel's own median, and a channel audit that ends in one fix. Never uploads or posts |

| Agent | What it does |
|---|---|
| `clip-reviewer` | Reviews a finished clip with fresh eyes (every shot's frame, lint, the MP4) and reports problems with timestamps and fixes; never edits |
| `set-builder` | Builds a missing location or prop in code (custom scene function), lights it for night and rain, tests it from several angles |

## After installing

If you also have `vibe-video` or `audio` as separate skills in your account, turn those off so the plugin's copies are the only ones used.

## Local setup

Follow the [Windows walkthrough](skills/vibe-video/references/short-form.md) to check dependencies and render the sample with timed dialogue. Keep production assets and voice profiles outside the plugin directory.

Run `python -m unittest discover -s tests -v` after setup. The browser tests use local Three.js and Playwright Chromium. The eSpeak test skips when its optional package is absent.
`tests/test_examples.py` builds every example page and the playground and opens each at about 20 %, 50 % and 80 % of the clip; GitHub Actions runs the whole suite on every push to `main` and every pull request.

## Credits and licences

- `director` is adapted from **DirectorSKILL / cinematic-director v2.1.0** by wangzhang-wu (https://github.com/wuwangzhang1216/DirectorSKILL), MIT licence, included as `skills/director/LICENSE`. The AI-generation parts were removed and a vibe-video translation step was added.
- The hook step in `director` (`skills/director/references/hooks.md`) is adapted from **storytelling-hooks** in *storytelling-skills* by Muhammad Yasin (https://github.com/yaxeen/storytelling-skills), MIT licence, included as `skills/director/LICENSE-storytelling-skills`. Rewritten for vibe-video clips and a Thai audience.
- The hook formula bank and scorer in `director` and the `shorts` skill (packaging, pace, retention, outlier and audit ideas, channel profile) are adapted from **youtube-agent-skill** by Jake Schincariol (https://github.com/jakeschincariol/youtube-agent-skill), MIT licence, included as `skills/director/LICENSE-youtube-agent-skill` and `skills/shorts/LICENSE-youtube-agent-skill`. Rebuilt for 3D vertical clips and Thai; the comment-reply, upload-planning and chapter skills were left out.
- `vibe-video` and `audio` by ManaphatDev.
- `sfxwright` is bundled from **sfxwright v0.6.2** by Mark Rogers (https://github.com/m4bwav/sfxwright), MIT licence, included as `skills/sfxwright/LICENSE`.
- `skills/vibe-video/assets/models/psx-male.glb` and `psx-female.glb`: "[PS1/PSX] Character Basemesh Male / Female" by Firewarden (https://sketchfab.com/Firewarden), CC BY 4.0 (see `skills/vibe-video/assets/models/LICENSE.txt`). Clips that use the `psx` rig must credit them. Kanit font: SIL Open Font License (see `skills/vibe-video/assets/fonts/`).
- HDRIs, textures and models fetched by `skills/vibe-video/scripts/cc0.py` come from Poly Haven (polyhaven.com) and ambientCG (ambientcg.com), both CC0. `skills/vibe-video/assets/texture-library.json` is a curated list of 50 of their CC0 textures in 10 categories (ids only, no images). Nothing is stored in this repository; each build writes `<clip>.html.credits.txt` with what it used. Powered by Poly Haven.


## Motion graphics

See [motion-graphics](skills/motion-graphics/SKILL.md) and the [kit.motion API](skills/vibe-video/references/motion-graphics.md). Render the 6.5-second vertical example from the repository root.

```powershell
python skills/vibe-video/scripts/build.py skills/vibe-video/assets/example-motion.src.html outputs/motion-lab/demo.html
python skills/vibe-video/scripts/render.py outputs/motion-lab/demo.html outputs/motion-lab/Vibe-Motion.mp4 --aspect 9:16 --draft --sfx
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
