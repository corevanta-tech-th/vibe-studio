---
name: audio
description: "All sound for any project — video, games, podcasts, apps. A brief or timeline goes in (music by mood, ambience, SFX, Foley/footsteps, voice lines from recordings or TTS); you get one loudness-targeted mix with ducking, stems, lip-sync data, a QC report (clipping, true peak, LUFS, silence, sync offsets) and credits. Also single sound effects: planned, made from code recipes, varied, looped, checked, and cleared for commercial use with each file's source and licence kept. Use for \"add sound to this\", a soundtrack, a mix, a loudness target, 'I need a door creak', 'sound list for my game', 'footsteps on gravel', 'six variations of this hit', 'why does this loop click', 'can I use this Freesound file commercially', and first for any request to recreate a sound from a named film or a famous trademarked sound. Works on its own or as vibe-video's soundtrack. Engines: builtin synthesis, earshot, sfxwright, eSpeak NG, any TTS CLI, Openverse."
---

# Audio

A sound pipeline that knows nothing about video, Three.js or games. Other tools hand it timing data and get a WAV back.

```
brief.json ─build_timeline.py─▶ timeline.json + assets/*.wav + lipsync/*.json
           ─mix_audio.py────▶ mix.wav (+ stems/, mix.json)
           ─check_audio.py──▶ PASS / FAIL report
           ─export_audio.py─▶ .m4a / .mp3 / .wav / into a video + .credits.txt
```

## One sound or a whole mix

| The user wants | Go to |
|---|---|
| Sound on a picture, a soundtrack, music, voices, a mix, a loudness target | the workflow below |
| One effect made, found, varied, looped, repaired or cleared; a sound list for a game or a film | [the sound-effect guide](sfxwright/GUIDE.md) and its `sfxwright/scripts/sfx.py` |
| A sound from a named film, or a famous sound mark | [rights](sfxwright/references/rights.md) first |

## Files

| file | what it does |
|---|---|
| `scripts/build_timeline.py` | brief → full timeline: generates music, ambience, SFX, footsteps and TTS; measures every asset; writes lip-sync envelopes. `--from-vibe` reads vibe-video cues |
| `scripts/mix_audio.py` | timeline → mastered stereo mix: auto-levels, align by peak or onset, loops, fades, pan, ducking under the voice, loudness target, true-peak limiter; `--stems` |
| `scripts/check_audio.py` | QC: clipping, sample and true peak, LUFS vs target, loudness range, silence, duration (vs the timeline or video), sync offset per event, sfxwright A/V sync |
| `scripts/process_audio.py` | one file → a new file: trim, cut silence, high-pass, denoise, loudness or peak normalisation, fades, resample, mono. Never overwrites the source |
| `scripts/export_audio.py` | encode (wav/flac/mp3/m4a/opus), mux into a video, write credits from the asset licences |
| `scripts/engines.py` | engine adapters + `python3 engines.py` prints what really works on this machine |
| `scripts/from_vibe.py` | vibe-video adapter: cuts, whips, captions, VFX cues, footsteps, fades → brief |
| `scripts/openverse.py` | search and download CC audio with its licence and credit line |
| `scripts/tts_espeak.py`, `scripts/lipsync_envelope.py` | offline draft TTS (Thai and many more); loudness envelope per video frame for mouths |
| `scripts/audiolib.py` | shared I/O, DSP, BS.1770 loudness, limiter, schema validation |
| `examples/basic-mix.json`, `examples/voice-and-sfx.json` | a Shorts mix (music sections, city ambience, whoosh + impact, footsteps), and a Thai two-voice podcast intro with ducking |
| `sfxwright/` | single sound effects: 22 code recipes, variation sets, loops, checks, rights and provenance ([guide](sfxwright/GUIDE.md)); the footsteps in a mix come from it |
| `references/*.md` | music, sound-design, voice-tts, processing, mixing, synchronization (**the schema**), quality-control, licensing |

## Workflow

1. **Check engines**: run `python3 scripts/engines.py`. Builtin always works. Use the others only when they report `true`, and tell the user which engine made each sound.
2. **Write a brief** (start from an example; schema in references/synchronization.md). Ask only what the request leaves open: destination (sets the loudness target), mood, the voice source, and whether outside music may be used.
3. `python3 scripts/build_timeline.py brief.json work/`
4. `python3 scripts/mix_audio.py work/timeline.json work/mix.wav --stems work/stems`
5. `python3 scripts/check_audio.py work/mix.wav --timeline work/timeline.json [--video final.mp4]`. Fix every FAIL before exporting (usually a gain, an offset or the target). Then listen: the numbers cannot hear bad TTS or a wrong mood.
6. `python3 scripts/export_audio.py work/mix.wav out.m4a --timeline work/timeline.json`, or add `--video` to mux into a video. Deliver the file with its `.credits.txt` when it lists third-party assets.

Targets (`target` or `mix.target`): `shorts`/`youtube`/`spotify` −14 LUFS, `podcast`/`apple` −16, `broadcast` −23 (EBU R 128), `game` −18, `master` (no loudness change), or `{"lufs": -15, "true_peak": -1}`. The true-peak ceiling is −1 dBTP by default.

## With vibe-video

`render.py page.html out.mp4 --sfx --audio-skill <path to this skill> [--lines lines.json] [--target shorts]`. vibe-video sends its cues (shot cuts, whips, captions, VFX, footsteps, scene and mood) and receives the mastered, checked mix. The adapter is `from_vibe.py`; only plain cue data crosses. vibe-video in turn runs this skill's `moodloops.py`, `openverse.py`, `tts_espeak.py` and `lipsync_envelope.py`, so the plugin has one copy of each.

## Rules

- Originals are read-only. Processing writes new files with a `.json` sidecar listing the steps.
- Every asset carries `licence`, `source` and, unless the licence is own, generated, CC0 or PDM, an `attribution` line. Export refuses to run when a needed credit is missing.
- Never claim an engine, TTS voice or Openverse download worked unless this run shows it. Without network access, Openverse fails with a clear message: use a local file or builtin music instead.
- TTS is a draft until someone has listened to it. Thai eSpeak is robotic and its tones are often wrong, so say so and swap in a recording or the user's own TTS (`{"engine": "command", "command": "mytts --text {text} --out {out}"}`).
