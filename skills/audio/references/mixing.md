# Mixing (mix_audio.py)

1. **Auto-level** (on by default): each event's source is brought to its category reference first, then `gain_db` is applied, so gains mean "relative to a normal level" whatever the source loudness.
   voice −17 LUFS · music −22 LUFS · ambience −30 LUFS · sfx peak −10 dBFS · foley −14 dBFS · ui −16 dBFS. Turn it off per event with `"autolevel": false`, or for everything with `--no-autolevel`.
2. **Placement**: align, loop, fades (equal-power curves) and constant-power pan.
3. **Ducking** under the voice bus: music −10 dB (`mix.ducking.amount_db`), ambience −6, sfx −3; 15 ms attack, 350 ms release, so the music comes back in the gaps.
4. **Master**: timeline fades → DC block → loudness to the target. A very peaky mix first gets a gentle 3:1 glue compressor, then a look-ahead true-peak limiter at the ceiling (−1 dBTP).
5. Report `<out>.mix.json`: LUFS/peak per bus, gain per event, final LUFS and true peak. `--stems dir` writes one WAV per bus for editing elsewhere.

Balance rules of thumb: dialogue is always the clearest thing. Music under speech should be felt, not followed. Ambience you only miss when it stops. Pan Foley and SFX to where the action is on screen (±.3–.6), and keep voices centred unless the scene stages them.
