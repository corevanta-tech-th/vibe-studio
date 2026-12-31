# Short-form walkthrough

The commands below run a dialogue demo (`example-soi`) to check the installation, voices and render. It shows how the tools are called. A clip of your own starts from the empty page and builds its own place ([scenes.md](scenes.md)).

Run these PowerShell commands at the repository root with Node.js, FFmpeg and ffprobe on PATH. Skip installation steps for an existing environment.

```powershell
python -m venv .venv
$py = '.venv/Scripts/python.exe'
$s = 'skills/vibe-video/scripts'
$a = 'skills/vibe-video/assets'
$out = 'outputs/soi'
& $py -m pip install -r requirements.txt
& $py -m playwright install chromium
npm ci --prefix "$a/remotion-addon"
& $py "$s/doctor.py"
```

The example uses an installed Windows Thai speech voice. For an offline draft on other systems install `espeakng-loader` with the same Python, run `doctor.py --thai` and replace `--tts windows` with `--tts thai`. Check the line lengths again if you switch engines.

## Build and inspect

```powershell
& $py "$s/voices.py" "$a/example-soi.lines.json" "$out/voices" --tts windows --captions --duration 20
& $py "$s/build.py" "$a/example-soi.src.html" "$out/soi.html" --voices "$out/voices/voices.js"
& $py "$s/check.py" "$out/soi.html" "$out/check" --views "t=0.5|t=4.1|t=10.3|t=13.6"
```

Compare the first frames and read each `sheet.png`. Blank pictures, JavaScript errors and persistent WebGL loss fail the check. Strict mode adds framing, sampled duplicate pictures, subtitle bounds and detected obstructions. A held pose can trigger a warning. Use `--allow-blank` for deliberate fades. The preview uses a smaller shadow map than the export. Check the master too.

## Render the clip

```powershell
& $py "$s/render.py" "$out/soi.html" "$out/soi.mp4" --ss 1 --verbose --sfx --audio-skill skills/audio --audio "$out/voices/mix.wav"
```

Keep the generated credits with the clip. Use the default supersampling of 2 for a smoother master. Each CLI render has its own temporary Remotion public directory. Give concurrent jobs separate output paths and dialogue directories. The add-on's interactive `prepare.py` defaults to its shared public directory. Compare another kit with `doctor.py --compare-kit path/to/kit.js` before updating older projects. Built HTML includes the kit hash.

## Adapt the example

- **Acting.** Call `actor.react('doubleTake', t - start, {side:-1, strength:1, seated:false})` every frame. The other reactions are `deadpan`, `panic`, `sideEye`, `flinch`, `shrug` and `facepalm`. After posing and moving the prop, call `actor.hold(parcel, {L:[-.21,0,0], R:[.21,0,0]})` with grip points in prop coordinates. The result reports reachability per hand. For one hand use `actor.reach('L', [x,y,z], pole)` with a world target and optional bend direction in torso space. Out-of-range targets clamp and return false. Inspect the world grip with `actor.handPosition('L')`.
- **Dialogue.** Use a list of lines or an object with `speakers` and `lines`. A line supplies `who`, `text` and optionally `t` in seconds. Without `t` the pause after the previous line defaults to 0.12 s. Override `pause`, `voice`, `rate`, `pitch`, `color`, `emphasis` or `emotion` per line. The presets neutral, bright, deadpan and panic vary rate and pitch. A recorded `audio` path relative to the dialogue file takes priority. Use `--tts none` to require recordings.
- **Timing.** Put `/*@VOICES*/` after setting up the cast. Pass `captionElement: document.getElementById('cap')` to `kit.run`. The generated `timeline.json` identifies the timing source. For precise overrides supply `words` entries such as `{"text":"ของ","start":0.1,"end":0.4}` in seconds from the start of that recording. Text must join exactly, including spaces. Windows word starts are used when mappable. Otherwise the browser segments Thai and estimates highlights from speech activity. Overlapping captions fail validation. The HTML contains lip and caption cues. The render command adds the audio.
- **Paxa voices.** `--tts paxa` speaks through [Paxa Labs](https://paxalabs.com/docs) and plays a feeling per line. Give each speaker a voice id from paxalabs.com/voices, and each line a `feeling`, in Thai or English, that says how it is spoken:

  ```json
  { "speakers": { "palo": { "voice": "foithong" }, "bear": { "voice": "massaman" } },
    "lines": [ { "who": "bear", "text": "เฮ้ย ใครเคาะ", "feeling": "หงุดหงิด เสียงดัง" },
               { "who": "palo", "text": "ผมจับแขนลุงไว้นะ", "feeling": "กลัว เสียงสั่น พูดเบา ๆ" } ] }
  ```

  The feeling goes to the voice only: it is never spoken and never in the captions, and the other voices ignore it, so the same file still makes a free draft with `--tts thai`. Say how strong it is in words. A line without one is read in the voice's own way. `speed` is 0.5 to 1.5; `pitch` does nothing here. Accents, other voices, singing and sound effects are refused. The key comes from `PAXA_API_KEY` in the environment, never from a file. A new or changed line costs about 1 credit per 100 characters (feeling included); an unchanged one comes from the cache, and `--refresh` pays again. Free credits are for personal use, so a company page needs bought ones. Check the terms on Paxa's site first.
- **Local adapter.** `--provider trusted-argv.json` runs a supplied program directly. Use only a trusted argument list such as `["python","my_tts.py","{text}","{out}"]`. The program must write an audio file to the separate `{out}` argument. Available substitutions also include `{voice}`, `{emotion}`, `{rate}` and `{pitch}`. Keep private recordings, adapter credentials and voice caches out of version control. Use `--refresh` after changing the underlying voice model.
