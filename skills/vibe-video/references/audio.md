# Sound

`render.py page.html out.mp4 --sfx [--audio voices.mp3] [--music track.mp3 --music-credit "..."]` makes the whole soundtrack.

## What goes where (all synced from the page itself)

| layer | source | trigger |
|---|---|---|
| music | `--music` file (Openverse), your mood folders (`--music-lib`), or the built-in loops: calm · light · fun · tense · action · sad · epic | `kit.run({mood})` for the clip; a `mood` on a shot changes it on that cut, a shot without one goes back to the clip's; follows fades. A mood with no music is named in the log and plays `light` |
| ambience | by set: soi/city traffic, forest birds, office air-con, canyon/site wind; quieter at night | whole clip |
| swish | earshot `swish/soft` | every plain cut, peak on the cut frame |
| whoosh | earshot `whoosh_fast/whip` (apex 0.3 s) | shots with `whip`, apex on the cut |
| hit | earshot `cut_hit/punch` | shots with `shake` |
| pop | earshot `ui_pop/soft` | narration captions (no `who`) |
| footsteps | sfxwright `footstep` recipe, surface by set (stone · wood · grass · gravel · snow), walk/run | every step a rig takes in `walk`/`run` (logged by kit while rendering) |
| impact | earshot `impact/punch` | a rig's `fall` pose reaching the floor |
| sting | earshot `mallet/flourish` | under the last caption |
| thud, rattle | built-in low landing · small hard things chattering | `kit.sound('thud' \| 'rattle', { t, dur, power })` |
| hush | music and ambience drop out for `dur` (under 1 s to nothing, longer to a low floor), effects and voices stay | `kit.sound('hush', { t, dur })` |
| voices | your recordings / TTS, one file per speaker | `--audio`; music and SFX duck under them; mouths via `kit.voice()` |

Measured: cut swishes and whip whooshes land within 10 ms of the cut; footsteps peak 50–100 ms after foot-down (heel → ball).

## Engines
- **earshot** (code-made SFX bank, 252 sounds, offline): `scripts/setup_audio.sh` or `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"`. Browse: `earshot sfx list`. Change a role in `EAR` inside soundtrack.py.
- **sfxwright** (procedural footsteps, sync check): comes with the plugin (`../audio/sfxwright`), nothing to install; `SFXWRIGHT=/path/to/sfx.py` points to another copy. Check a finished video: `python3 ../audio/sfxwright/scripts/sfx.py avsync --video out.mp4` (heuristic: a music bed hides onsets; trust the measured offsets above).
- **builtin**: numpy synthesis inside soundtrack.py, always available. `--engine builtin` forces it.
Without earshot/sfxwright the clip still gets every layer, just simpler sounds. `<out>.credits.txt` lists what was used.

## Recorded sound effects from your own library
Real recordings sound better than any synthesis. Point the soundtrack at a folder of sound files on your machine (the free
Sonniss GDC Game Audio Bundle, Freesound files filtered to CC0, your own recordings); nothing is downloaded, copied or
committed to this repository.
```
python3 scripts/sfxlib.py scan "D:/SFX/Sonniss GDC 2026" --source "Sonniss GDC 2026 Game Audio Bundle" --licence "<copy the terms from the bundle's licence file>"
python3 scripts/sfxlib.py show "D:/SFX/Sonniss GDC 2026"          # which file each role got, which roles stay synthesized
python3 scripts/render.py page.html out.mp4 --sfx --sfx-lib "D:/SFX/Sonniss GDC 2026"   # or set VIBE_SFX_LIB once
```
- `scan` reads only file and folder names (UCS codes such as `WHSH`, `IMPT`, `FEETConc`, `AMBUrbn` work too) and writes
  `sfx-library.json` in that folder: up to 40 files per role. Edit it to swap files; `scan` never overwrites it without `--force`.
- Roles: `whoosh` `swish` `hit` `impact` `pop` `sting` (cuts, captions, falls), `explosion` `sparks` `fire` `steam` `spray`
  `dust` `thunder` `charge` `release` `rain` (VFX cues), `step` / `step.<surface>` (footsteps by set), `amb.<scene>` (looped
  ambience bed). A role with no file keeps the earshot / sfxwright / built-in sound, so a small library is fine.
- Variety that still fits the moment, game style. Each hit first keeps to the files whose names fit it: `light` / `heavy`
  for an impact's strength (from its tier and power), `walk` / `run` and `wet` (rainy sets) for footsteps, `body` for a
  character falling, `night` for night ambience. Only when no file fits does it widen to the whole role. Within that
  group the files are dealt from a shuffled pool: every file plays once before any repeats, never twice in a row.
- Footsteps: the left and right foot differ slightly in tone, running lands harder than walking, and each step gets its
  own small pitch and level change. Other hits get the same small change (about a third of a semitone and 1 dB, stings
  stay in tune), so even a role with one file never sounds identical twice. A one-file ambience starts at a new point.
- The same page and `--seed` always give the same soundtrack. `show` lists how many files of each role carry each tag;
  naming files with these words (e.g. `Punch Light 03`, `Concrete Run Wet 02`) gives the picks more to work with.
- Several libraries: scan each folder once with its own `--source` and `--licence`, then join them with the path
  separator (`;` on Windows, `:` on macOS/Linux): `--sfx-lib "D:/SFX/Sonniss GDC 2026;D:/SFX/Pixabay"`.
- Licences: set `licence` (and `source`) for the library, or per file under `files` (a Freesound file's own licence and URL).
  `<out>.credits.txt` lists every recorded file used with its licence, `<out>.sfx-files.json` is the same as data for your
  release folder, and a file with no licence shows `LICENCE NOT SET` so it is caught before a commercial release.
- `--sfx-lib` works with `soundtrack.py` (the default); with `--audio-skill` the audio skill picks its own sounds.
- More free libraries for commercial video with no credit required (terms read on each site on 2026-12-16; read them again
  before you rely on them, and keep each download in its own folder with its own `--licence`):
  - Pixabay sound effects: Pixabay Content License, https://pixabay.com/pt/service/terms/ (English text)
  - Mixkit sound effects: Mixkit Sound Effects Free License, https://mixkit.co/terms/
  - BigSoundBank: only files marked "Free and Royalty Free", https://bigsoundbank.com/licenses.html
  - 99Sounds: royalty-free, no redistribution, https://99sounds.org/license/
  - Kenney audio packs: CC0, https://kenney.nl/support
  None of them lets you pass the files on as a sound library, and Sonniss and Pixabay also rule out AI training.

## Openverse music / SFX (needs internet to api.openverse.org)
```
python3 scripts/openverse.py search "lofi chill" --category music --length medium        # commercial-safe licences by default
python3 scripts/openverse.py get <id> audio/                                              # file + .credit.txt + .json
python3 scripts/render.py page.html out.mp4 --sfx --music "audio/<file>.mp3" --music-credit "$(cat 'audio/<file>.mp3.credit.txt')"
```
NC/ND licences are refused unless `--allow-nc/--allow-nd`. For CC BY / BY-SA put the credit line in the video description or end card.


## Separate audio skill (optional)
The `audio` skill does the same job outside vibe-video (for games, podcasts and apps too), and does more: loudness targets per platform, stems, denoise, QC with sync offsets, and credits from licences.
`render.py page.html out.mp4 --sfx --audio-skill <path to the audio skill> [--lines lines.json] [--target shorts|podcast|broadcast]`
vibe-video only sends its cues (cuts, whips, captions, VFX, footsteps, scene, mood) and gets the mastered, checked mix back. Without `--audio-skill`, `soundtrack.py` is used as before.
