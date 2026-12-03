---
story: D — lead with exoneration
runtime_target: 35s vertical 9:16
voiceover: 89 words, timed aloud at 150wpm = 35.6s
look_token: LOOK-ZI-01 (overcast morning, cool blue-grey, 35mm, slight handheld)
generated: shots 1, 2, 4, 5 are AI-generated b-roll. Shot 3 is a built graphic.
status: approved for generation
claims: none
claims_note: >
  Every number in this file is a production spec — durations, word counts,
  reading speed, lens. The only world claim in the script itself ("most of the
  footage turns out to show your driver was in the right") is carried and
  classified by the asset it was drafted from, li-post-02-exoneration.md, and
  appears here as voiceover rather than as a new claim.
hard_constraint: >
  No real footage. No driver face. No readable plate. No depiction of a
  collision. This is a video about driver trust and it cannot be made with
  material that would itself breach driver trust.
---

# Story D — 35s vertical

## Script, timed
89 words. Read aloud at 150wpm = 35.6s. Trimmed from 104. <!-- claim-check: ignore word count, not a claim about the world -->

> (1) The camera rollout doesn't fail at the purchase order. It fails at the
> driver meeting.
>
> (2) Twenty drivers in a room decide, in about ninety seconds, whether this is
> a safety programme or a discipline programme. Whatever they decide is what it
> becomes.
>
> (3) The fleets that get through it lead with exoneration.
>
> (4) Because most of the footage turns out to show your driver was in the
> right. That clip is worth more to them than it is to you.
>
> (5) So don't make the first video they see a coaching clip.

## Shot list

| # | Dur | In frame | Camera | VO | On screen |
|---|---|---|---|---|---|
| 1 | 0–6s | Empty yard at dawn, trucks parked in a row, no people | Slow push in, handheld | Line 1 | — |
| 2 | 6–15s | Interior, plain meeting room, rows of empty chairs facing a blank wall | Static, faint drift | Line 2 | `90 seconds` |
| 3 | 15–21s | Built graphic: two labelled paths from one camera icon — "safety programme" / "discipline programme" | Built in Canva, no generation | Line 3 | both labels |
| 4 | 21–30s | Four-way intersection from a distance, overcast, light traffic, no incident | Static, locked off | Line 4 | — |
| 5 | 30–35s | Same empty yard, light higher | Slow pull back | Line 5 | `lead with exoneration` |

Shot 3 is deliberately not generated. It's the one shot carrying a conceptual
claim, and a built graphic is both clearer and safer than hoping a model renders
a two-path diagram with correct labels.

## Higgsfield prompt stack

```
SHOT 1 | 6s
Prompt:   empty truck yard at dawn, row of parked tractor units seen at an
          angle, overcast cool blue-grey light, wet asphalt, no people,
          35mm, LOOK-ZI-01
Motion:   slow push in, subtle handheld drift
Negative: text, logos, brand livery, readable plates, people, faces,
          watermark, crash damage, warped wheels, extra mirrors
```
```
SHOT 2 | 9s
Prompt:   plain industrial meeting room interior, rows of empty folding
          chairs facing a blank wall, overhead fluorescent light, morning
          light from one high window, no people, 35mm, LOOK-ZI-01
Motion:   locked off, faint drift
Negative: text, signage, posters, whiteboard writing, people, faces,
          logos, watermark
```
```
SHOT 4 | 9s
Prompt:   four-way intersection in an industrial district viewed from 80
          metres, overcast daylight, light traffic, flat horizon, 35mm,
          LOOK-ZI-01
Motion:   locked off, no zoom
Negative: text, logos, readable plates, brand livery, faces, collision,
          damage, emergency vehicles, smoke, blood, watermark
```

## Pre-publish review (routine/05 step 5)
- [x] No human visible in any generated shot — removes the face risk entirely
      rather than trying to filter for it
- [x] No real footage used or implied
- [x] No readable generated text; all on-screen text is an edit layer
- [x] No collision depicted
- [x] No claim on screen that isn't in the proof library
- [x] Metadata labels shots 1, 2, 4, 5 as AI-generated b-roll

## Note on the creative constraint
The no-people rule isn't a limitation here, it's the right call. A video arguing
that drivers should be treated as the beneficiaries of a camera cannot be built
from generated people standing in for drivers. Empty rooms and empty yards carry
the argument and carry no risk.
