---
name: carousel
description: Makes a multi-picture Instagram post (carousel) — picks the angle, writes the slides one by one (cover, stake, one idea per slide, recap, one ask), checks the copy in Thai or English, then builds 1080x1350 pictures in code with the page's own colours and logo, plus the caption and alt text. Use for "โพสต์หลายภาพ", "ทำแครอเซล", "อัลบั้มภาพ", "สไลด์ลง IG", "ทำเป็นสไลด์", "carousel", "swipe post", "turn this into slides", or when a list, steps or a before-and-after should be read more than once. Also turns a finished vibe-video clip into slides. Not for a single picture, a presentation deck, or AI-generated images. It never uploads or posts.
---

# carousel (vibe-studio)

One idea, broken into steps people swipe through. The words come first; the pictures are built only after
the user has read the words.

Adapted from **ig-carousel** in instagram-agent-skill by Jake Schincariol (MIT, see
`LICENSE-instagram-agent-skill`). [What changed](references/adaptation.md) ·
[which Instagram numbers are confirmed](references/instagram.md)

## Is it a carousel?

- **Yes:** steps, a list worth saving, parts of one thing, before and after.
- **A clip instead** (`/clip`): the idea needs motion, a character or a payoff people must see happen.
- **One picture instead:** the idea is a single claim. Say so rather than stretching it.

## The slides

6 to 10 is the useful range. Instagram takes up to 20.

| Slide | Job | Limit |
|---|---|---|
| 1 `cover` | The hook, with one line of promise under it | 6 words or about 24 Thai cells |
| 2 `stake` | Why it matters, in one sentence. It must make sense to someone who never saw slide 1 | one sentence |
| 3 to N `idea` | One idea each: a headline, then the detail | headline 7 words, detail 25 words or about 100 Thai cells |
| N+1 `recap` | The whole list on one slide, the one people save. Leave `items` out to fill it from the idea titles | |
| last `cta` | One action or one question | one |

- **Never invent a number, a date, a person or a source.** Ask for it, or write the line without it.
- A number on the cover is a promise: "4 เรื่อง" needs four idea slides.
- Read `~/.claude/vibe-studio/channel.md` if it exists, for the page's words and what it will not claim.
- For a news or advice post, keep the sources beside the draft and give them to the user with the copy.

## Steps

1. **Write the copy** as a `deck.json`, starting from [the example](assets/deck-example.json). Put the caption
   in `"caption"`; for a carousel the caption carries its own hook (job B in the `shorts` skill).
2. **Check it** (standard library only, no browser):
   ```bash
   python scripts/carousel.py deck.json
   ```
   Fix every FAIL. Decide on each WARN and say why. The check covers the copy limits, a cover number no
   slide keeps, a slide 2 that repeats the cover, a second ask, missing alt text, contrast and the caption.
3. **Show the user the slide list and the caption**, and wait for their go-ahead or their edits.
4. **Build the pictures** with the plugin's Python (Playwright and Pillow, see the README setup):
   ```bash
   python scripts/carousel.py deck.json --out outputs/my-post --theme ~/.claude/vibe-studio/carousel-theme.json
   ```
5. **Look at `sheet.png`.** The first tile is the cover at the size of a profile grid: if it cannot be read
   there, cut words. Then open one slide at full size. The builder shrinks type to fit and reports a FAIL
   when a slide would go under 32 px; split that slide.
6. **Hand over** `slide-01.png` onwards and `post.txt` (caption and alt text).

## The page's look

Keep it in one theme file outside the plugin folder, so every post matches:

```json
{"bg": "#14171c", "ink": "#ffffff", "muted": "#b8c0cc", "accent": "#ffc14d",
 "logo": "logo.png", "logo_at": "top-right", "bar": "yourpage.com   ·   @yourpage"}
```

The logo path is relative to the theme file. Without a theme the slides use a plain dark default. Do not
invent a brand: if the user has colours and a logo, ask for them or read them from their files.

## Pictures and clips

Give a slide an `"image"`. On the cover it fills the slide behind the words; on other slides it sits on top
(`"image_at": "full"` or `"top"` to choose). For slides from a vibe-video clip, take 4:5 stills and use them:

```bash
python ../vibe-video/scripts/check.py clip.html out/stills --aspect 4:5 --size 1080x1350 --views "t=1.2|t=6|t=11"
```

Pictures from elsewhere need a licence that allows this use; note the credit in the caption.

## The gate

Nothing here uploads, posts or schedules. End with the pictures, the caption in a block they can copy, and:
**ปล่อยเลย หรือแก้ก่อน?** (ship it, or change it?)
