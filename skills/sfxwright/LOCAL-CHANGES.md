# Local changes to upstream sfxwright v0.6.2

- `scripts/sfx_audio.py`: `read_audio` passes `-protocol_whitelist file` to ffmpeg so a crafted playlist file cannot make it open network URLs.
- `SKILL.md`: step 0 no longer runs `evergreen-refresh` (not in this plugin; the copy is updated with Vibe Studio), and the closing "capture learnings" and "Maintenance" parts are gone, because an installed plugin's folder is replaced on update. `evergreen.json`, `CHANGELOG.md`, `LEARNINGS.md` and the rest are kept as they came.
- `SKILL.md`: music, voices, mixing and loudness point to this plugin's `audio` skill instead of musicwright, voicewright and cinewright, which it does not include; the askwright and wikiwright mentions are removed. The description says when to use `audio` instead.
