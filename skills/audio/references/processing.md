# Processing (process_audio.py)

The order is fixed so results are predictable: **cut → trim silence → high-pass → denoise → normalise → fades → channels/rate**. The source file is never overwritten, and a `<out>.json` sidecar keeps the before/after measurements and the steps.

| need | flags |
|---|---|
| dialogue clean-up | `--trim-silence -50 --highpass 80 --denoise .6 --lufs -17 --fade-in .01 --fade-out .05` |
| SFX one-shot for a game | `--trim-silence -60 --peak -3 --fade-out .02 --mono` (mono if the engine pans it) |
| music bed | `--lufs -22 --fade-out 1.5` |
| cut a section | `--start 12.4 --end 19.0` |
| resample / bit depth | `--rate 44100 --bits 16` |

Denoise is a spectral gate. The noise profile comes from the quietest 0.5 s, or from `--noise-from 0,0.4` if you know where only noise is. `.4–.7` suits room tone and hiss; above `.8` speech starts to sound watery. It does not fix music, clipping or reverb.
Keep `raw/` (untouched sources) and `processed/` apart; timelines point at processed files.
