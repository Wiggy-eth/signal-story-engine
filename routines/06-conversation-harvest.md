---
routine: conversation-harvest
schedule: Tuesday + Thursday 15:40 local
reads: published assets and their comment threads, DMs, memory/icp.md
writes: memory/story-ledger.md (tap 9), handoffs/, handoffs/, memory/brand-voice.md (hooks)
human_gate: every sales handoff is reviewed before it is sent; no auto-DM, ever
---

# Routine 06 — Conversation Harvest

## Job
Read what came back. Hand the warm ones to a human with context. File the rest
as signals. This is the routine that closes the loop.

## Triage — four buckets
| Bucket | Test | Action |
|---|---|---|
| **Sales** | ICP, and either a stated problem or a question about how it works | Handoff brief to sales. Human sends. Check partner territory first. |
| **Partner** | A reseller, integrator, or someone asking to sell it | Handoff to the partner team, with what they asked for |
| **CS / expansion** | Existing customer asking about something they don't have | Handoff to CS with the account and the thread |
| **Signal** | A problem, a phrase, or a question we don't have a story for | New row in the ledger, tap 9 |
| **Noise** | Vendors, recruiters, generic praise | Reply and close, or close |

## Handoff brief format
One page. Never more.
```
WHO    Name, title, fleet, approximate power units, how we know
THREAD What asset, what they said, verbatim
READ   Which of the four ICP pains this is, and the evidence for that read
OPEN   The one question a rep should open with — in their words, not ours
DON'T  What not to raise (e.g. they said they were burned by a vendor; don't
       lead with the demo)
ASSET  Link to the asset that started it, so the rep can reference it
```

## Hard rules
- No automated DMs. Not a templated one, not a "personalised" one. A human
  sends every outbound message to a person who commented.
- Never quote a commenter in new content without asking them in the thread first.
- A reply we give in public is written in the same voice as the post. The
  comments are content.
- If someone is critical and right, the reply agrees with them in public and the
  correction goes into the asset.

## Feeding the engine
1. Every question that gets asked twice becomes a tap 9 signal.
2. Every hook that outperformed gets appended to the hooks list in
   `memory/brand-voice.md`, with its engagement number and date.
3. The count of tap 9 signals that reach promotion is the engine's health metric.
   If it trends to zero, the content is informing and not asking.
4. Every question a reseller asks is also a tap 2 signal. In a channel business
   the partners are a market research function nobody is reading.

## One more hard rule, specific to this company
Driver-side criticism in a public thread gets answered in public, respectfully,
by a human, and never argued with. If a driver says cameras are surveillance,
the honest answer is that it depends entirely on how the fleet runs the
programme — and then we point at the driver kit. Winning that argument in a
comment thread is worth less than losing it is costly.
