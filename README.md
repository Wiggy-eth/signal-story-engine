# Signal → Story Engine

An AI content operation that turns what a company hears into content, and turns
the conversations that content starts back into signals.

**→ [Read the full system](https://wiggy-eth.github.io/signal-story-engine/)**

[![tests](https://github.com/Wiggy-eth/signal-story-engine/actions/workflows/tests.yml/badge.svg)](https://github.com/Wiggy-eth/signal-story-engine/actions/workflows/tests.yml)
[![signal sweep](https://github.com/Wiggy-eth/signal-story-engine/actions/workflows/signal-sweep.yml/badge.svg)](https://github.com/Wiggy-eth/signal-story-engine/actions/workflows/signal-sweep.yml)

Built as a working portfolio piece, with a case study applied to
**GoZen / ZenduIT** — fleet telematics, driver-facing AI video and IoT, sold
through a reseller channel and the Geotab Marketplace.

---

## What actually runs

Three things, not slideware. Each one is code with tests, and each one can fail
visibly.

| | What it does | Where it runs |
|---|---|---|
| **[Signal sweep](tools/)** | Reads 10 public feeds, dedupes across sources, pre-scores mechanically, commits a dated digest. Emails it if you add SMTP secrets. | GitHub Actions, Mondays |
| **[Claim gate](tools/)** | Fails the build when a number appears in an asset without a matching claim entry. | GitHub Actions, every push |
| **[Alert triage](alerts/)** | Ranks fleet alerts by time-to-consequence, consequence, actionability and trust. Shows the arithmetic for every one. | [Live tool](https://wiggy-eth.github.io/signal-story-engine/alerts/) |

**70 tests.** `cd tools/tests && python3 -m unittest discover` (47) and
`node alerts/triage.test.js` (23).

Three things they caught. The sweep tests found that an ElementTree element
with no children is falsy, so an `or` chain was silently dropping every
description and date. The claim gate failed on four of this repository's own
assets the first time it ran. And the first **live** run disagreed with all of
them: eight of sixteen feeds were shut to automated clients, which no offline
test could have known. That is written down in
[`tools/feeds.json`](tools/feeds.json) with the reason and the date probed,
rather than quietly patched over.

## The loop

```
         ┌──────────────────────────────────────────────┐
         │                                              │
         ▼                                              │
  1. SWEEP        nine signal taps, deduped, daily      │
  2. COUNCIL      scored on seven dimensions, weekly    │
  3. DRAFT        posts, kits, newsletter, video        │
  4. GATE         every claim verified. blocking.       │
  5. PUBLISH                                            │
  6. HARVEST      replies → sales, or → new signal ─────┘
```

Step 6 feeding step 1 is what makes it an engine rather than a content calendar.

## What's in here

| Folder | What it holds |
|---|---|
| [`memory/`](memory/) | What the assistant knows and never re-learns: audience, voice, provable claims, banned claims, the signal map, the running ledger |
| [`routines/`](routines/) | Seven scheduled routines. Each states what it reads, what it writes, when it runs, and where a human has to sign |
| [`outputs/`](outputs/) | Worked examples the routines produced — including one deliberately blocked |
| [`measurement/`](measurement/) | Attribution model, both funnels, the handoff brief format, and a 60-day plan |
| [`SYSTEM.md`](SYSTEM.md) | Full architecture notes |
| [`OPEN-QUESTIONS.md`](OPEN-QUESTIONS.md) | What I couldn't verify, listed rather than guessed |
| [`tools/`](tools/) | The sweep and the claim gate, as programs, with their tests |
| [`alerts/`](alerts/) | The alert triage tool: engine, UI, sample data, tests |
| [`digests/`](digests/) | Where the scheduled sweep lands |
| `index.html` | The portfolio page, served by GitHub Pages |

## The part worth looking at first, if you only look at one

[`outputs/li-post-03-BLOCKED-alert-fatigue.md`](outputs/li-post-03-BLOCKED-alert-fatigue.md)

It's the highest-scoring story of the week — 25 of 35 — and it is **blocked at
the claim gate**, because both of its load-bearing sentences need a number I
don't have.

Two things I didn't do: publish it with "many fleets" in place of the figure,
and prop it up with a competitor's statistic. It sits in the repository with
the exact query spec needed to unblock it.

A content system is only as honest as the drafts it refuses to publish.

## The claim gate

Nine classes, three of them specific to selling driver-facing cameras into
Canadian fleets:

- **S — safety outcomes.** Needs a primary study with n and period. No
  vendor-reported industry percentage. A widely circulated "20–40% fewer
  at-fault collisions" figure was found during research with no underlying
  study, and is logged in the retired list so nobody re-finds it and assumes
  it's clean.
- **P — privacy.** Statute cited by name and section. Canadian federal and
  provincial handled separately.
- **G — partner / ecosystem.** Any claim about Geotab or a partner needs that
  partner's own current published material.

The gate reports what it **cut**, not what it passed. A week where nothing was
cut means the gate isn't working, and that gets flagged.

## Running live

Routine 02, the story council, runs every Monday at 8:12 ET. Each run is a
fresh session: it sweeps public signals, scores them, applies the gate, and
publishes a dated digest. The guardrails are carried in the routine itself, so
nothing depends on a conversation surviving.

## Provenance

Built with no access to company systems. **No figure anywhere in this
repository is attributed to ZenduIT, GoFleet or any of their customers.**
Company facts came through web search summaries and each is flagged
*verify at primary* in [`memory/proof-library.md`](memory/proof-library.md).
One of them has since been checked and **retired** — a customer-count and
connected-vehicle figure that could not be confirmed on the company's own
site. The process ran on its own source material, which is the point of
having one.
Third-party sources named in the samples are real publications, cited the way
the gate requires. What needs company data is written as a data request, not as
a number.
