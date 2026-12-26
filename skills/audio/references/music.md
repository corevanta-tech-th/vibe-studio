# Music direction

- **Pick the mood from the story beat, not the genre.** Builtin moods: `light` (96 bpm, major, drums), `tense` (84, minor, drums), `sad` (72, minor, no drums), `epic` (110, drums), `calm` (68, no drums), `action` (132, minor, running bass, drums on every count), `fun` (118, major, bouncing bass, claps). Override with `tempo`. To change the mood inside a clip give `moods: [{start, mood}]`; each one starts on its second.
- **Energy curve**: `sections: [{start, energy}]`. Low energy (< .3) drops the drums, mid (.3–.5) keeps the kick, high (> .5) adds hats and more melody notes. Raise the energy into the climax and drop it for the punchline or a sad beat.
- **Under dialogue** the music is a bed: the mixer ducks it 10 dB (default) while anyone speaks. Choose sparse, low-mid music when there is a lot of talk.
- **Your own track**: `"music": {"path": "track.mp3", "licence": "own"}`. It is looped to length and faded out at the end (`fade_out`, default 1 s).
- **Openverse**: `"music": {"openverse": {"query": "lofi chill", "category": "music"}}`. This needs network access to api.openverse.org. Licences that allow commercial use are the default, and the attribution line is stored with the file (licensing.md).
- Loops longer than the clip are cut, and shorter ones repeat with a short crossfade at each join. For music with a strong downbeat, set `duration` to whole bars (bar = 240 / bpm seconds) so the end lands on the beat.
