# Synchronization and the timeline schema

## Brief (input to build_timeline.py)
Sugar over the timeline; every key optional except `duration`.

| key | shape |
|---|---|
| `duration` | seconds |
| `target` | `shorts` `youtube` `spotify` `podcast` `apple` `broadcast` `game` `master`, or `{"lufs": -15, "true_peak": -1}` |
| `music` | `{mood, moods: [{start, mood}], tempo, sections: [{start, energy 0..1}], gain_db, fade_in, fade_out}`, a file (`{path, licence, attribution, source}`) or `{openverse: {query, category}}` |
| `ambience` | `{type: city/forest/office/rain/wind, variant: day/night, gain_db}` or a file |
| `voice` | `[{speaker, start, text, language, audio?, tts?: {engine, …}, gain_db}]`. A recording (`audio`) wins over TTS |
| `sfx` | `[{kind | path, start, align: start/peak/onset, gain_db, pan -1..1, category, duration, sync}]` |
| `footsteps` | `[{start, gait: walk/run, surface: stone/wood/grass/gravel/snow, gain_db}]` |
| `fades` | `[{type: in/out, start, dur}]` (master fades) · `{type: hush, start, dur}`: music and ambience drop out for that long, effects and voices stay |
| `mix` | `{target, ducking: {amount_db, attack, release, threshold_db}}` |
| `assets`, `events` | raw timeline entries are copied through as they are |

## Timeline (output; input to mix/check/export)
```json
{"version": 1, "duration": 12, "sample_rate": 48000,
 "assets": {"sfx004": {"path": "work/assets/sfx004.wav", "engine": "earshot", "source": "...", "licence": "generated",
                       "attribution": null, "info": {"duration": .6, "sample_rate": 48000, "channels": 2, "lufs": -19.2, "peak_db": -0.9}}},
 "events": [{"asset": "sfx004", "start": 6.0, "end": null, "category": "sfx", "gain_db": -3, "align": "peak", "pan": -0.4,
             "fade_in": 0, "fade_out": 0, "loop": false, "sync": true}],
 "voice": [{"speaker": "host", "text": "...", "language": "th", "start": .6, "asset": "vo_host_005", "audio": "...", "lipsync": "work/lipsync/vo_host_005.json"}],
 "fades": [], "mix": {"target": "shorts", "ducking": {"amount_db": -10}}}
```
Categories: `voice` `music` `ambience` `sfx` `foley` `ui`. Alignment: with `start` the file's first sample lands on `start`; with `peak` its loudest sample does (hits, whooshes, impacts); with `onset` its audible start does (footsteps, door knocks). `sync: true` puts the event into the sync check.

## Lining sound up with picture and events
- Hits and impacts: use `align: peak`, so the transient lands on the contact frame, not the file start. A whoosh peaks on the cut or whip.
- Footsteps: use `align: onset`, at the frame the heel touches the ground.
- Voices: `start` = when the line should be heard. The lip-sync envelope (30 fps, 0..1) starts at the same second; in vibe-video it becomes `kit.voice(name, env, start)`, and in a game it drives a mouth blendshape.
- Music sections: put energy changes on story beats (`sections`). Keep fades on whole beats where the music has a pulse.
- Tolerance: people notice sound that arrives early sooner than sound that arrives late. check_audio fails anything more than 40 ms off, warns above 20 ms, and skips sounds stacked within 100 ms of another (it cannot separate them).
- Video: `check_audio.py mix.wav --video final.mp4` compares durations and, with sfxwright installed, runs its picture-motion vs sound-onset sync check.
