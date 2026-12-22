---
story: D — lead with exoneration
runtime_target: 35s vertical 9:16
voiceover: about 80 words, 32s at 150 words a minute. Time it aloud before recording.
look_token: LOOK-ZI-01 (overcast morning, cool blue-grey, 35mm, slight handheld)
generated: shots 1, 2, 4, 5 are AI-generated b-roll. Shot 3 is a built graphic.
status: script ready for a person to approve, nothing generated
claims:
  - text: "650 drivers who already use a driver-facing camera rate it 2.24 out of 10"
    class: C
    source: ATRI, 12 April 2023, https://truckingresearch.org/2023/04/new-atri-research-identifies-strategies-for-improving-driver-facing-camera-approval-and-utilization/
    verified: 2026-12-22
gate_notes: >
  Rewritten 2026-12-22. The first script said most of the footage shows your
  driver was in the right, and put "90 seconds" on screen. Neither had a source.
hard_constraint: >
  No real footage. No driver face. No readable plate. No depiction of a
  collision. This is a video about driver trust and it cannot be made with
  material that would itself breach driver trust.
---

# Story D — 35s vertical

## Script

> (1) Drivers who already work with a cab camera rate it 2.24 out of 10.
>
> (2) That's the room you're walking into when you roll one out.
>
> (3) Show them a coaching clip first, and you've told them what the camera is
> for.
>
> (4) So show the other kind first. Somebody said it was your driver's fault.
> The video says it wasn't.
>
> (5) Now the camera is their witness. Start there.

## Shot list

| # | Dur | In frame | Camera | VO | On screen |
|---|---|---|---|---|---|
| 1 | 0–6s | Empty yard at dawn, trucks parked in a row, no people | Slow push in, handheld | Line 1 | `2.24 out of 10` and `650 drivers. ATRI, 2023` |
| 2 | 6–12s | Interior, plain meeting room, rows of empty chairs facing a blank wall | Static, faint drift | Line 2 | — |
| 3 | 12–18s | Built graphic: two labelled paths from one camera icon — "watching you" / "backing you up" | Built in Canva, no generation | Line 3 | both labels |
| 4 | 18–28s | Four-way intersection from a distance, overcast, light traffic, no incident | Static, locked off | Line 4 | — |
| 5 | 28–35s | Same empty yard, light higher | Slow pull back | Line 5 | `the driver's witness` |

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
