# Edit Plan Template (Mode I)

Load this file at step 9 (edit plan) or when the user asks about order, cuts or timing. Why a cut works, rhythm and shot length are in [editing and assembly](../references/editing-and-assembly.md).

There are no files to join: a clip is one page, and a cut is where one `SHOTS` entry ends and the next begins. The edit plan is the shot plan's times plus the reason for each cut.

| Shot | In-out (s) | Length | Cut in | On which moment | What carries over the cut |
|---:|---|---:|---|---|---|
|  |  |  |  |  |  |

| Cut in | In the page | Use it when |
|---|---|---|
| cut | the next entry starts where this one ends | always, unless you can say why not |
| match | a cut on the same shape, side of the frame or movement | two moments are the same thing |
| whip | `whip: 1` or `-1` | the energy carries over, at most once or twice a clip |
| fade | `fadeIn`, `fadeOut`, `fadeColor` | time passes. Never at 0 s, and not at the end of a clip that loops |
| black | `black: true`, 2 s at most | the sound goes on while the picture is withheld |

Worked rows, for the example in [shot plan](shot-plan-template.md):

| Shot | In-out (s) | Length | Cut in | On which moment | What carries over the cut |
|---:|---|---:|---|---|---|
| 3 | 4.0-5.6 | 1.6 | cut | the third step lands | his weight, going down |
| 4 | 5.6-8.6 | 3.0 | cut | the fingers let go, before the sack lands | the fall; the hush sits across the cut |
| 5 | 8.6-10.4 | 1.8 | cut | the tin stops rolling | the tin, in the same part of the frame |

## Check the numbers

```text
length of the clip   = the last shot's out
average shot length  = length ÷ number of shots
```

- No gaps and no overlaps: each in is the out before it. Keep the times as numbers or simple constants (`const HIT = 5.9`), so the pace check can read them.
- The average fits the format (vertical social 1.5-3 s) and the peak is where you want it, usually after 60 % of the clip.
- After the voice is made, move the cuts to the pauses in `timeline.json`.
- `python ../shorts/scripts/pace.py clip.src.html --timeline voices/timeline.json` checks the opening, the lengths, the reading time and the peak in a second.
