# Quality control (check_audio.py)

Run it before every export; exit code 1 means a FAIL.

| check | pass | fix |
|---|---|---|
| clipping | 0 samples at 0 dBFS | lower gains / let the limiter work (do not export with `--no-…` hacks) |
| true peak | ≤ ceiling (−1 dBTP) | a re-mix always re-limits; for outside files run `process_audio.py --lufs <t>` |
| loudness | target ±1 LU (WARN ±2, FAIL beyond) | check `target`; very dynamic mixes may need lower music/SFX gains |
| silence | lead ≤ .5 s, tail ≤ 1.5 s, no gap > 2 s below −60 dBFS | trim, add ambience under gaps |
| duration | = timeline ±50 ms, = video ±100 ms | timeline `duration` must match the picture |
| sync | ≤ 20 ms (WARN ≤ 40, FAIL beyond) per measurable synced event | fix `start`/`align` of the named event |
| A/V sync | sfxwright avsync report (when installed) | a constant lag means the audio was offset at mux time |

The numbers cannot hear. Listen at least once on a phone speaker and once on headphones for: TTS mispronunciations (especially Thai tones), music fighting the voice, a sound that is the wrong size for the picture, and repetitive footsteps.

Targets per destination (integrated LUFS / true peak): streaming and social video −14 / −1, podcasts −16 / −1 (Apple), broadcast −23 / −1 (EBU R 128). Platforms turn louder masters down, so mastering hotter than the target gains nothing and costs dynamics.
Sources: [EBU R 128 s2 — Loudness in Streaming](https://knowledgehub.ebu.ch/files/live/sites/tech/files/shared/r/r128s2.pdf) · [Wikipedia — Audio normalization](https://en.wikipedia.org/wiki/Audio_normalization) · [Forasoft — LUFS targets per platform 2026](https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026)
