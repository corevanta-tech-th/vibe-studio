# Local changes to upstream sfxwright v0.6.2

- `scripts/sfx_audio.py`: `read_audio` passes `-protocol_whitelist file` to ffmpeg so a crafted playlist file cannot make it open network URLs.
