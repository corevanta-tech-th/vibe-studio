---
name: shorts
description: Gets a finished vibe-video clip ready for YouTube Shorts, TikTok and Reels and learns from how it did — checks the hook and pacing from the page before the slow final render, writes and lints the title, cover text, post caption and hashtags as one package, lints a full Instagram caption (Reel, single picture or carousel) with the part the feed shows before "more", reads the retention curve after upload and names the shot people left at, finds what is working in a niche ranked by each channel's own median, and audits a run of clips down to one fix. Thai-aware throughout. Use for "ตั้งชื่อคลิป", "ชื่อคลิปอะไรดี", "ปกคลิป", "แคปชัน", "ตรวจแคปชัน", "แฮชแท็ก", "คนดูหลุดตรงไหน", "retention", "คลิปไหนปังในสายนี้", "ทำไมยอดวิวไม่ขึ้น", "check the pacing before I render", "title and cover", "audit my shorts". It writes; it never uploads or posts.
---

# shorts (vibe-studio)

The part of making a short clip that happens around the render: the checks that save a wasted render,
the package the feed shows before anyone presses play, and what the numbers say after it goes out.

Adapted from **youtube-agent-skill** by Jake Schincariol (MIT, see `LICENSE-youtube-agent-skill`):
the hook scorer and formula bank (now in `director`), the title linter, the retention reader, the
outlier ranking and the voice profile are his ideas, rebuilt for code-made 3D vertical clips and Thai.
What changed and why is in [the adaptation notes](references/adaptation.md). The Instagram caption linter
is adapted from his **instagram-agent-skill** (MIT, see `LICENSE-instagram-agent-skill`), with
[its own notes](../carousel/references/adaptation.md).

All tools are standard-library Python and read the vibe-video page directly; none of them renders,
signs in or posts. Run them from this skill's folder or give full paths.

## Before you write anything

1. Read `~/.claude/vibe-studio/channel.md` if it exists: who the clips are for, the channel's words,
   what it will not claim. If it does not exist and the user wants packaging or an audit, offer to
   write it from three of their clips' captions with [the template](assets/channel-template.md). Do
   not block a single title on it.
2. **Never invent a number, a date, a person or a source.** If a figure would make a title stronger
   and you do not have it, ask for it or write the line without it. `package.py --clip` flags any
   number in the package that the clip itself never says.

## Routing

| The user wants | Mode | Tool |
|---|---|---|
| "is this ready to render?", before every final render | Pace check | `scripts/pace.py` |
| A hook line, "the first 3 seconds" | → `director` hook step | `../director/scripts/hookscore.py` |
| Title, cover text, caption, hashtags, "what do I call it" | Package | `scripts/package.py` |
| "ตรวจแคปชัน", "write the caption", any full Instagram caption | Caption | `scripts/caption.py` |
| "โพสต์หลายภาพ", "carousel", "turn this clip into slides" | → `carousel` skill | `../carousel/scripts/carousel.py` |
| "why do people stop watching", a retention CSV or screenshot | Retention | `scripts/retention.py` |
| "what's working in my niche", "find clips that blew up" | Research | `scripts/outliers.py` |
| "audit my clips", "why isn't the channel growing" | Audit | all of the above, ending in ONE fix |

## Pace check (before the final render)

```bash
python scripts/pace.py out/clip.src.html --timeline out/voices/timeline.json
```

A full render takes minutes; this takes a second. Fix every FAIL and read every WARN before rendering.
It reads the page's `SHOTS`, captions and overlay cues and reports HOOK (fade from black, wide first
frame, first words after ~1 s, line still running at 3 s, nothing changing by 3 s), QUIET stretches
with no line, overlay or cue, long SHOTS, captions too fast to READ, lines across a CUT, a climax
before 60 % (PAYOFF), and LOOP (no bookend, or a fade-out on a clip the feed will loop). Without
`--timeline` it times captions by shot span and says so; voice timing from `voices.py` is better.
A QUIET or SHOTS note is a question, not an error: a long held reaction can be the point.

## Package (after the render, before upload)

The cover frame, the title (or the caption's first line on TikTok and Reels) and the hook overlay are
read together in about a second. They are one unit; write them together.

1. **Write ten titles**, in the channel's words, each confirming what the first 3 s of the clip says.
2. **Lint all ten against the clip**:
   ```bash
   python scripts/package.py titles.txt --cover "฿0" --clip out/clip.src.html --timeline out/voices/timeline.json
   ```
   It measures Thai in on-screen cells (vowels and tone marks take no width), checks the ~40-cell
   phone cut, a front-loaded subject, something concrete, shouting, a cover that repeats the title, a
   first-frame overlay that repeats it, and the **promise**: every number in the title or cover must
   appear in the clip, and the title must share a word with the hook.
3. **Show the top three** with their scores and the one issue on each. Never hand over one title.
4. **The cover**: name the time in the clip to use as the cover frame (the hook's first change is
   usually right), the at-most-three words on it, and why they are not the title's words. Grab the
   frame with `../vibe-video/scripts/check.py <page> out/cover --views "t=<seconds>"`.
5. **Caption and hashtags**: a first line that works alone, then the rest; 3-5 hashtags that name the
   topic and the viewer. Check the queries it should be found by:
   `package.py --title "…" --caption "…" --tags "#…" --queries "เงินเดือนหมดเร็ว|เก็บเงินไม่อยู่"`.
6. Credits from the render's `.credits.txt` (music, PSX rigs) go at the end of the caption.

## Caption (any Instagram post)

`package.py` checks the first caption line together with the title and cover. For the whole caption of a
Reel, a single picture or a carousel, decide its job, write it, then lint it:

- **Job A, the video carries the hook** (a Reel): line one is the ask or the context, not a second hook.
- **Job B, the caption carries the hook** (a picture or a carousel): line one is the hook. This is the default.

```bash
python scripts/caption.py caption.txt --job A --keywords "ข่าว AI|งานแต่งงาน"
```

The shape: line one, a few short paragraphs with the words people search for, one ask, then the hashtags
on the last line. The report shows the text before "more", cut at a complete phrase so Thai is not split
inside a word. It counts Thai hashtags, reads a closing question as the ask, and flags a second ask, a
greeting, a dead link, a tag that stops at a hyphen, and a search phrase that is only in a hashtag. Fix
every FAIL; decide on each WARN and say why. A NOTE is something the script cannot judge, such as a Thai name.

The 5-hashtag limit and the 2,200 characters are Instagram's own. The 125 characters before "more" are an
estimate. Sources: [what is confirmed](../carousel/references/instagram.md). On a clip-made post, the
credits from `.credits.txt` still go in the caption.

## Retention (after upload)

```bash
python scripts/retention.py retention.csv --clip out/clip.src.html --timeline out/voices/timeline.json --viewed 63
```

The file: YouTube Studio → the clip → Analytics → Engagement → the retention chart → download. For
TikTok or Reels, or a screenshot, type the points into a two-column CSV (position, % still watching).
`--viewed` is Shorts' "viewed vs swiped away" share. The report separates four problems, and the fix
for each is in a different place:

- **SWIPE** low viewed share → the first frame and the package (`package.py`, frame 0 on mute).
- **HOOK LEAK** in the first 3 s → re-score the line with `hookscore.py`, check `pace.py` HOOK.
- **CLIFFS** → the tool names the shot and the line on screen at that second; open that shot.
- **SLIDE** → pacing: shorten the longest shots. Do not rewrite the story.

A rise in the curve, or retention over 100 %, is a rewatch or a loop: keep whatever is there.
Name the single biggest leak and one change for it. Not a list of five. If every part is healthy,
say the clip is fine and the problem is the package.

## Research (before an idea)

```bash
python scripts/outliers.py collected.json --min 2.0 --shorts --mine "<their channel>"
```

Collect from public listings only (`yt-dlp --flat-playlist -J <channel URL>/shorts`, the public page,
or a typed list), never with the user's login or cookies. At least four clips per channel. Hand back
the top five with their multiples, the formula and levers each title used (a judgement about the
words, not why it worked), the ONE thing they share, and which of them the user could make this week
with the kit's sets and rigs.

## Audit (a run of clips → one fix)

Look in this order and stop at the first real problem: the last ten titles as a list (`package.py`
on the file), the covers at feed size, the hooks of the last three clips (`hookscore.py`), their
`pace.py` reports, then retention if they can export it. Upload rhythm: consistency beats volume.

Hand back the single biggest fix with what to do this week, three things that already work (specific,
so they don't break them) and what not to do yet. Never twenty problems.

## The gate

Nothing here uploads, posts or schedules. This skill writes and the user publishes. Every output ends
in a block they can copy, and the last line of every run is the question:
**ปล่อยเลย หรือแก้ก่อน?** (ship it, or change it?)
