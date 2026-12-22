# Signal Story Engine: how it fits together

The full design for a content operation at a fleet software company. Signals in,
published content out, conversations back in as new signals. This is the plan.
**What runs by itself today** is routine 01 on public feeds, one first draft a
week from routine 03, and the claim gate from routine 04. The rest are written
instructions waiting for a person to use them. See the table in `README.md`.

Built for **GoZen / ZenduIT** (Mississauga) — fleet telematics, AI video and
IoT, sold through a reseller channel and the Geotab Marketplace.

**The honesty rule this build runs on:** no figure is attributed to ZenduIT,
GoFleet or any of their customers anywhere in it. I don't have their data. What
needs their data is written as a data request (`memory/proof-library.md`,
Table 3), and one finished asset is deliberately left **blocked at the claim
gate** to show what that refusal looks like in practice.

Three things about the real company shaped the design:
1. **Channel-led.** Content has two readers — the fleet manager and the reseller
   who sells to them. The scoring rubric has a seventh dimension for it.
2. **Driver-facing AI video.** Privacy and safety claims are the real risk
   surface, so the claim gate has three extra classes (S, P, G) and the no-go
   list leads with the driver rule.
3. **A launch in flight.** ZenduONE's marketplace, treated as the launch this
   role supports, pending confirmation.

Unverified items are in `OPEN-QUESTIONS.md` rather than guessed at.

## What's here

```
config.yml              Company variables every routine reads
memory/                 What the assistant knows and never re-learns
  icp.md                Who we're talking to, in their words
  brand-voice.md        How we sound, with do/don't pairs
  claim-rules.md        The fact-check gate. Blocking.
  proof-library.md      Every claim we're allowed to make, with its source
  no-go-list.md         Topics, phrasings and competitors we stay off
  signal-sources.md     The nine signal taps and how each is read
  story-ledger.md       Running record: signal → story → asset → conversation
OPEN-QUESTIONS.md       What I could not verify, listed instead of assumed
routines/               The routines, with the times they are meant to run
  01-signal-sweep.md    Collects and dedupes. Weekly on public feeds today.
  02-story-council.md   Weekly. Scores signals, picks the week's stories.
  03-draft-factory.md   Weekly. Drafts posts, newsletter, case study.
  04-claim-gate.md      Per-asset. Blocks anything unverified.
  05-video-build.md     Per-story. Higgsfield/Canva brief + shot list.
  06-conversation-harvest.md  Twice weekly. Replies → sales handoff → signals.
  07-impact-report.md   Monthly. What the work influenced.
outputs/                Worked examples, written with Claude
digests/                What the Monday sweep found
drafts/                 The automatic first drafts, not approved
gate/                   The claim gate's rules, shared by program and page
measurement/            Attribution model, both funnels, and the 60-day plan
```

## The loop

1. **Sweep** reads nine taps and writes raw signals to the ledger.
2. **Council** scores each signal on seven dimensions, publishes the weekly digest,
   and promotes the top three to stories.
3. **Draft Factory** turns each story into its asset set.
4. **Claim Gate** verifies every factual sentence. Unverified claims are cut, not
   softened.
5. **Video Build** produces the Higgsfield prompt stack and a shot list.
6. **Conversation Harvest** pulls comments and DMs, hands the warm ones to sales
   with context, and files the rest as new signals.
7. **Impact Report** ties conversations to meetings to pipeline.

Step 6 feeds step 1. That's the whole point.
