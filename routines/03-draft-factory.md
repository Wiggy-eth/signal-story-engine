---
routine: draft-factory
schedule: Tuesday 08:12 local, after Council veto window closes
reads: outputs/weekly-digest.md, memory/brand-voice.md, memory/icp.md, memory/proof-library.md, memory/no-go-list.md
writes: outputs/*
human_gate: every asset, after Claim Gate
---

# Routine 03 — Draft Factory

## Job
Turn each promoted story into its asset set. Draft only. Nothing reaches a
publish queue from this routine; it reaches the Claim Gate.

## The two tests, applied to every asset
1. **Would a fleet manager stop scrolling?** First two lines only.
2. **Could a reseller put their logo beside this and send it on Monday?**
   If the asset only works as ZenduIT speaking about itself, it fails and gets
   rewritten or reclassified as corporate news.

## Asset sets by story type
| Story type | Produces |
|---|---|
| Data story (Class A number) | 2 LinkedIn posts, 1 newsletter section, 1 chart spec, 1 video script |
| Customer result (Class B) | 1 case study, 1 LinkedIn post quoting the customer, 1 video script |
| Dated / regulatory (Class C) | 1 LinkedIn post, 1 newsletter section, 1 one-page checklist |
| Answer-a-question (tap 9) | 1 LinkedIn post, written as a direct reply to the asker |
| Channel enablement (tap 2) | 1 co-brandable one-pager: objection, answer, proof. No internal context. |
| Launch (tap 5) | Positioning note, channel one-pager, 2 posts, 1 video, PR boilerplate |

## Hard rules
1. Every factual sentence is tagged inline with its proof ID as you write it.
   A sentence you can't tag gets deleted at the moment you notice, not flagged
   for later.
2. Max claims per asset: see `config.yml` (6). Over that and the asset is doing
   two jobs — split it.
3. Run the banned-phrasing list from `memory/no-go-list.md` against the draft
   before you consider it done. Flagged phrase, rewrite the sentence, not the
   word.
4. Every post ends on one ask. The ask is answerable in a comment without
   leaving the platform, and it is not "thoughts?".
5. The first two lines carry the number. Check this by reading only the first
   two lines and asking whether a fleet manager would stop.
6. Write the first draft against `memory/icp.md`'s language table. Any phrase in
   the right-hand column is a rewrite.
7. Any asset touching in-cab video is drafted from the exoneration frame. If the
   draft cannot make its point without implying drivers need catching, the story
   was wrong, not the draft.

## Self-check before handing to the Claim Gate
- Would the foreman read this out loud without wincing?
- Is there a second idea in here that wants its own post?
- Does the chart, if there is one, show the spread rather than only the average?
- Have I used a Class B customer result as though it were a product capability?

## Output
Each asset as its own file, with front matter carrying `story`, `channel`,
`claims[]`, `status: awaiting-claim-gate`.
