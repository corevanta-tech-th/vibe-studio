# What came from youtube-agent-skill, and what changed

*youtube-agent-skill* by Jake Schincariol (https://github.com/jakeschincariol/youtube-agent-skill, MIT,
notice in `../LICENSE-youtube-agent-skill`) is eleven skills for a long-form YouTube channel run by a
person on camera. vibe-studio makes 15–60 s vertical 3D clips in code for Shorts, TikTok and Reels,
mostly for a Thai audience. This file records which of the eleven were adapted, how, and why the rest
were left out, so a later change can tell a deliberate difference from an oversight.

## Adapted

| Original | Where it lives now | What changed |
|---|---|---|
| `yt-script`: 21 hook formulas, 5-property scorer, weakest-link verdict | `director/references/hook-formulas.json`, `director/scripts/hookscore.py`, `director/references/hooks.md` **Score the hooks** | The window is 3 s, not 30 s; FIT is measured from `voices.py` timing when it exists. Every formula has a Thai name, a Thai example line, the vibe-video first frame it needs and when it fails. Thai matching for each formula; scores mapped to the six levers already in `hooks.md` (not a second theory). Everyday Thai moments count toward VIEWER. Overlay checked as the other half of the gap. Five candidates, top three shown, the user picks by number in `/clip`. |
| `yt-package`, `yt-seo`: title linter, thumbnail/title pairing | `shorts/scripts/package.py` | Lengths in on-screen cells, so Thai vowels and tone marks do not count as width; the phone cut is ~40 cells. The **promise check** reads the clip itself: a number in the title or cover that the clip never says is flagged, and a title that shares nothing with the first 3 s is flagged. Cover text sized for a phone feed (≤3 words). Thai search queries matched by letter pairs because Thai has no spaces. Hashtag counts per platform (YouTube ignores all past 60). |
| `yt-edit`, `yt-shorts` (loop): pacing passes | `shorts/scripts/pace.py` | Runs on the page **before** the slow final render, not on a cut video: reads `SHOTS`, captions and cues. Checks the vibe-video hook rule (no fade-in at 0, first words by ~1 s, a change by 3 s), quiet stretches, shot length, reading speed in Thai cells per second, a line across a cut, climax position and the loop bookend. |
| `yt-retention`: retention CSV reader | `shorts/scripts/retention.py` | Hook window 3 s for short clips. Reads the Shorts "viewed vs swiped away" share separately from the curve. Each cliff is named by **shot number and the line on screen** from the page and `timeline.json`. Rises and >100 % are read as loops and rewatches, not noise. One leak, one fix. |
| `yt-viral`: outlier finder | `shorts/scripts/outliers.py` | Same idea (a clip's views over its own channel's median, so a small channel's hit counts). Shorts-only filter, Thai title classification with the formula bank, and collection only from public listings. |
| `yt-audit` | the Audit mode in `shorts/SKILL.md` | Same order and the same rule of ending in one fix, pointed at the tools above. |
| `voice.md` | `shorts/assets/channel-template.md` | Thai sections; its audience line is read by `hookscore.py --channel`. |

## Left out

| Original | Why |
|---|---|
| `yt-comment` | Replies to viewers in the creator's name. That is posting, not clip production, and it would send words for them. A creator can draft replies in any chat. |
| `yt-plan` | Upload calendar and series planning for a long-form channel. vibe-studio makes the clip; scheduling belongs to the user's own calendar. The Audit mode keeps the one useful part (rhythm beats volume). |
| `yt-chapters` | Shorts, TikTok and Reels have no chapters. |

## From instagram-agent-skill

The full Instagram caption linter (`scripts/caption.py`, the **Caption** section of `SKILL.md`) came later, from
`ig-caption` in the same author's *instagram-agent-skill* (https://github.com/Jakeschincariol/instagram-agent-skill,
MIT, notice in `../LICENSE-instagram-agent-skill`, read at commit d03c56b). What changed: its hashtag pattern was A-Z only, so "#ข่าวไอที" was not counted; Thai and emoji tags count now, with one shared pattern in `thaitext.py`. The feed window ends at a complete phrase, because a cut at exactly 125 splits Thai words. Thai asks are recognised, and a closing question counts as the ask. Asks need the word that makes them one, so "แชร์ลูกโซ่" is not "share this". Tags that stop at a hyphen are flagged. What a script cannot judge (a Thai name) is a NOTE, not a warning.

Nothing else in that set is used: the hook, pace, viral and audit parts already exist here, and the rest writes to
other people or runs an account.

## Rules carried over unchanged

- Never invent a number, a date, a person or a source.
- Show several options with scores, never one.
- The scores are a structured second opinion, not a prediction of views.
- Nothing publishes; the user ships.
