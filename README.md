# Signal Story Engine

Reads the fleet news every Monday, picks a story, drafts a post, and stops any
claim that has no source. A person decides what goes out.

**[See it work](https://wiggy-eth.github.io/signal-story-engine/)**, in plain
words, with the claim gate live on the page.

[![tests](https://github.com/Wiggy-eth/signal-story-engine/actions/workflows/tests.yml/badge.svg)](https://github.com/Wiggy-eth/signal-story-engine/actions/workflows/tests.yml)
[![signal sweep](https://github.com/Wiggy-eth/signal-story-engine/actions/workflows/signal-sweep.yml/badge.svg)](https://github.com/Wiggy-eth/signal-story-engine/actions/workflows/signal-sweep.yml)

An independent, open-source concept. The worked example is **ZenduIT**: fleet
telematics and AI video, sold through resellers and the Geotab Marketplace. Built
without access to the company's data.

## What runs, and what doesn't

| Step | What happens | Who does it |
|---|---|---|
| 1. Listen | Reads 10 public news feeds | Runs by itself, Mondays |
| 2. Sort | Merges repeats, scores each story out of 12, writes a [digest](digests/) | Runs by itself |
| 3. Draft | A free open-source model picks one story and writes a [first draft](drafts/) | Runs by itself |
| 4. Check | The [claim gate](gate/) marks every claim with no source | Runs by itself, and on every push |
| 5. Decide | Right story? True? Open the source, rewrite, publish or bin | A person, always |
| 6. Listen again | Replies go to sales, or become next week's story | Written as a routine, not running |

Nothing has been published from this yet, so step 6 has nothing to listen to.
Nothing in the repository can publish by itself.

There is also an [alert sorter](https://wiggy-eth.github.io/signal-story-engine/alerts/),
a side project that ranks sample fleet alerts by what to act on first.

## What it got wrong

- **It read "Union Pacific" as a drivers' union.** The sweep matched parts of
  phrases, so rail merger news ranked high and a rule about trucks slowing
  themselves down ranked near the bottom. It now matches whole words, counts how
  many outlets covered one event, and knows the word "derate".
- **The gate only read numbers.** "Most of the footage turns out to show your
  driver was in the right" had no source and no digits, so it passed. The gate
  now reads phrases like "most fleets" and "studies show". Its first run stopped
  11 lines in five of this repository's own files. The older version had failed
  four.
- **Eight of the first sixteen feeds were shut to programs.** They are listed in
  [`tools/feeds.json`](tools/feeds.json) with the reason and the date checked,
  and every digest reports the count.

## What's in here

| Folder | What it holds |
|---|---|
| [`memory/`](memory/) | What the assistant knows and never re-learns: audience, voice, provable claims, banned claims, the signal map, the running ledger |
| [`routines/`](routines/) | Seven routines, written as instructions for an assistant. Each states what it reads, what it writes, when it should run, and where a person has to sign |
| [`outputs/`](outputs/) | Worked examples written with Claude, including one deliberately blocked |
| [`measurement/`](measurement/) | Attribution model, both funnels, the handoff brief format, and a 60-day plan |
| [`SYSTEM.md`](SYSTEM.md) | Full architecture notes |
| [`OPEN-QUESTIONS.md`](OPEN-QUESTIONS.md) | What I couldn't verify, listed rather than guessed |
| [`tools/`](tools/) | The sweep, the drafter and the claim gate, as programs, with their tests |
| [`gate/`](gate/) | The gate's word and number rules, shared by the program and the page |
| [`alerts/`](alerts/) | The alert triage tool: engine, UI, sample data, tests |
| [`digests/`](digests/) | Where the Monday sweep lands |
| [`drafts/`](drafts/) | Where the automatic first drafts land. Nobody has approved these |
| `index.html` | The page, in plain words |
| `full-system.html` | The long version: scoring, taps, routines, sample work |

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

A program finds claims with no source. Only a person opening the source can say
whether it's true.

The gate reports what it **cut**, not what it passed. A week where nothing was
cut means the gate isn't working, and that gets flagged.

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
