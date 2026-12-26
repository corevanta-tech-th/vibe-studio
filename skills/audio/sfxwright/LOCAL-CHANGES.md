# Local changes to upstream sfxwright v0.6.2

- `scripts/sfx_audio.py`: `read_audio` passes `-protocol_whitelist file` to ffmpeg so a crafted playlist file cannot make it open network URLs.
- `GUIDE.md`: step 0 no longer runs `evergreen-refresh` (not in this plugin; the copy is updated with Vibe Studio), and the closing "capture learnings" and "Maintenance" parts are gone, because an installed plugin's folder is replaced on update. `evergreen.json`, `CHANGELOG.md`, `LEARNINGS.md` and the rest are kept as they came.
- `GUIDE.md`: music, voices, mixing and loudness point to this plugin's `audio` skill instead of musicwright, voicewright and cinewright, which it does not include; the askwright and wikiwright mentions are removed. The description says when to use `audio` instead.
- Folder: upstream's `skills/sfxwright` is `skills/audio/sfxwright` here and its `SKILL.md` is `GUIDE.md`, without the frontmatter, because it is a part of the `audio` skill and not a skill of its own. To update, copy upstream's folder over this one, rename the file and make the changes above again.
