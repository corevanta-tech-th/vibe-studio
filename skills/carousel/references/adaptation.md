# What came from instagram-agent-skill, and what changed

*instagram-agent-skill* by Jake Schincariol (https://github.com/Jakeschincariol/instagram-agent-skill, MIT,
notice in `../LICENSE-instagram-agent-skill`, read at commit d03c56b) is a set of skills for one person
running an Instagram account in English. Two of them are adapted here.

## Adapted

| Original | Where it lives now | What changed |
|---|---|---|
| `ig-caption`: caption linter, the two jobs of a caption | `shorts/scripts/caption.py`, the **Caption** section of `shorts/SKILL.md` | Its hashtag pattern was A-Z only, so "#ข่าวไอที" was not counted; Thai and emoji tags count now, with one shared pattern in `thaitext.py`. The feed window ends at a complete phrase, because a cut at exactly 125 splits Thai words. Thai asks are recognised, and a closing question counts as the ask. Asks need the word that makes them one, so "แชร์ลูกโซ่" is not "share this". Tags that stop at a hyphen are flagged. What a script cannot judge (a Thai name) is a NOTE, not a warning |
| `ig-carousel`: slide structure and copy limits | `carousel/SKILL.md`, `carousel/scripts/carousel.py` | The original describes the deck and leaves the pictures to the user. Here one file holds the copy, a script checks it (Thai length, a cover number that no slide keeps, a second slide that repeats the cover, one ask, contrast) and builds the pictures with the bundled Kanit font. The recap can fill itself from the idea titles. Colours, logo and bottom bar are a theme file, not a house style |

## Left out

| Original | Why |
|---|---|
| `ig-reel` (hook scorer, beat timing) | `director/scripts/hookscore.py` and `shorts/scripts/pace.py` already do this for Thai. The original times speech by counting words between spaces, which fails on Thai |
| `ig-viral`, `ig-audit` | `shorts` already has both, adapted from the same author's YouTube set |
| `ig-human` | An English phrase list. It has nothing to say about Thai |
| `ig-comment`, `ig-dm`, `ig-reply` | Messages to other people in the user's name, not production |
| `ig-plan`, `ig-profile`, `ig-story`, `ig-repurpose` | Running an account, outside what this plugin makes |

Nothing here uploads, posts or signs in.
