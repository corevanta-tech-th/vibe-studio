# Sound design

Layer every important moment: **transient** (click, hit) + **body** (thump, whoosh) + **tail** (debris, reverb, rumble). Not every layer every time: one strong sound per beat reads better than five.

| builtin kind | use |
|---|---|
| `swish` · `whoosh` | plain cut · whip-pan, fast move, thrown object (align `peak` on the cut) |
| `hit` · `impact` · `rumble` | punch or slap · heavy hit or crash · explosion tail |
| `pop` · `click` | UI, captions, cartoon marks · button, typing, toggle |
| `sting` | end card, punchline, reveal |
| `sparks` · `fire` · `smoke` · `spray` · `rain` | crackle · roaring loop (`duration`) · soft hiss · burst · wash |
| `thunder` · `charge` | crack + rolling thunder · rising shimmer before a release |
| `footsteps` (foley) | sfxwright takes by surface/gait when installed, else builtin; random take per step so it never machine-guns |

Ambience by place (`ambience.type`): `city` (traffic rumble + scooter passes), `forest` (leaf hiss + birds), `office` (air-con + hum), `rain`, `wind` (canyon, site, field). `variant: night` is 40% quieter. It is stereo-decorrelated, so it sounds wide without hiding the centre (voice).

Engines: `auto` uses earshot for swish/whoosh/hit/pop/impact/sting when installed and falls back to builtin. Force one with `"engine": "builtin" | "earshot"`; earshot ids are passed with `"id"` and `"args"`. Your own files go in as `{"path": ..., "category": "foley"}`.

Games and apps: render each sound as its own asset (`build_timeline.py` with one event per sound, then `process_audio.py --peak -3 --fade-out .02`), and make 3–8 variations of anything that repeats (steps, hits, UI) to avoid repetition fatigue. Keep UI sounds short (< 150 ms) and quieter than gameplay (category `ui` sits 6 dB under `sfx`).
