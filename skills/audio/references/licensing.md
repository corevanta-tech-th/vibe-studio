# Licensing and attribution

Every asset records `licence` (own, generated, cc0, pdm, cc-by, cc-by-sa, …), `source`, and `attribution` when the licence asks for one. Keep this from the moment of download: openverse.py writes `<file>.credit.txt` and `<file>.json` next to the file, and build_timeline copies them into the asset.

- **CC0 / PDM**: no credit required (crediting is still polite).
- **CC BY / BY-SA**: credit required (title, creator, licence, link), in the video description, show notes or end card. BY-SA also requires that adaptations of the work itself keep the same licence.
- **NC (non-commercial) / ND (no derivatives)**: refused by default (`--allow-nc` / `--allow-nd` only for personal, unmonetised use with no edits). A monetised channel counts as commercial.
- **Generated** (builtin, earshot, sfxwright, eSpeak): yours to use; the credits list the engines for transparency.
- **TTS providers**: follow the provider's terms (some require disclosure or a paid plan for commercial use) and record them in `licence`/`source`.

export_audio.py writes `<out>.credits.txt` from the timeline and stops if a licence needs attribution and none is stored. Check the licence on the source page before publishing: an API listing can be out of date, and the person who uploaded a file is not always its rights holder.
