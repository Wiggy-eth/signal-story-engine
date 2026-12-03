---
routine: story-council
schedule: Monday 08:12 local
reads: memory/story-ledger.md, memory/icp.md, memory/proof-library.md, config.yml
writes: outputs/weekly-digest.md, memory/story-ledger.md
human_gate: digest is advisory; operator can veto any promotion before Draft Factory runs
---

# Routine 02 — Story Council

## Job
Score every open signal, write the weekly digest, promote the top three.

## The scoring rubric — seven dimensions, 0–5 each, 35 total

| Dimension | 0 | 5 |
|---|---|---|
| **Proof** | We'd have to assert it | We own a Class A number or a signed Class B quote |
| **Pain match** | Interesting to us | One of the four ICP pains, in their words |
| **Timing** | No reason it's this week | Dated event, data drop, or a signal repeating right now |
| **Only-us** | Any vendor could post it | Requires our data or our customers to say |
| **Reuse** | One post and it's spent | Carries a post, a newsletter section and a video |
| **Conversation odds** | Informs | Asks something a fleet manager wants to answer in public |
| **Channel-ready** | Only makes sense as us talking about us | A reseller could put their logo beside it and send it to a prospect unexplained |

Threshold: 21 of 35. Below that, the signal returns to the pool and is re-scored next
week. A signal that fails three weeks running is retired with a one-line reason.

## Scoring discipline
- Score Proof from `memory/proof-library.md` only. If the supporting claim is
  not in the library and not clearable by the Claim Gate, Proof is 0. A good
  story with no proof is not a story, it's a guess.
- Do not inflate Timing for an evergreen topic.
- Conversation odds is scored on the *question the asset would end with*. If you
  can't write that question, it's a 0.
- Channel-ready exists because ZenduIT sells through resellers. A story that
  scores 5 on Only-us and 0 on Channel-ready is not a 5 — it's a corporate
  update, and it gets reclassified rather than promoted.
- Any signal touching driver-facing video is scored with `memory/no-go-list.md`
  open. The exoneration frame scores; the surveillance frame is not a story at
  any score.

## Digest format
For each of the top five: the signal, its score by dimension, the story in one
sentence, the proof it rests on, the asset set it would produce, and the one
question it ends on. Then: what was held and why. Then: what the taps say about
themselves — which tap is producing and which is quiet.

## Veto
The operator may strike any promotion. A struck story's signal returns to the
pool with the reason recorded. Draft Factory does not run on a struck story.
