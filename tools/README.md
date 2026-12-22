# tools/

Three programs. The sweep and the gate use the standard library only, so they
can't break because a dependency moved. The drafter adds one package to run the
model, pinned in `model/package-lock.json`.

## `signal_sweep.py` — routine 01, as code

Fetches the feeds in `feeds.json`, parses RSS and Atom, filters to the window,
collapses near-duplicate headlines across sources, applies a mechanical
pre-score, and writes `digests/YYYY-MM-DD-sweep.md`.

```bash
python3 tools/signal_sweep.py --dry-run     # print, write nothing
python3 tools/signal_sweep.py               # write the dated sweep
python3 tools/signal_sweep.py --email       # and send it, if SMTP_* are set
```

**The pre-score is four mechanical components out of 12:** recency, source
class, ICP-pain keyword match, and repetition across sources.

**It does not score the other five dimensions.** Proof, Only-us, Reuse,
Conversation odds and Channel-ready need judgement, and the sweep leaves them
blank in the output for a human or an AI routine to fill in. A script that
pretended to score those would be the exact failure the claim gate exists to
prevent.

Design notes worth knowing:

- A feed that fails is **reported as unreachable, never substituted**. A dead
  tap is a fact about the week, not a gap to paper over.
- A run that surfaces nothing says so explicitly, rather than rendering an
  empty page that looks like a successful week.
- Competitor-sourced signals are labelled in the output: a signal about the
  market, never a source for our own claims.
- Words match whole. `strike*` matches "strikes"; `union pacific` never counts
  as a drivers' union.
- `digests/latest.json` holds the same stories for the drafter to read.
- Dedupe keeps the most authoritative copy as canonical, so if a regulator and
  a competitor blog both carry a story, the regulator's link survives.

### Email

Optional and off unless configured. Set these as repository secrets and the
scheduled run will send the sweep; leave them unset and it just commits the
file. Settings → Secrets and variables → Actions:

| Secret | Example |
|---|---|
| `SMTP_HOST` | `smtp.gmail.com` |
| `SMTP_PORT` | `587` |
| `SMTP_USER` | your address |
| `SMTP_PASS` | an **app password**, never your account password |
| `DIGEST_TO` | where the sweep goes |

## `claim_check.py` — routine 04, as a CI check

Fails the build when a number, or a phrase that stands in for one, appears in
the body of an asset in `outputs/` without a sourced entry in that asset's
claim list.

```bash
python3 tools/claim_check.py                  # check outputs/
python3 tools/claim_check.py --allow-blocked  # what CI runs
python3 tools/claim_check.py --json           # machine-readable
```

The rules live in `../gate/rules.json`, and the web page uses the same ones.
They cover numbers (percentages, currency, ratios, multiples, counts of 100 or
more), phrases that hide a number ("most fleets", "studies show"), and things
that never run ("up to", blaming drivers, hype, named competitors). They don't
flag word counts, scores or years. After changing a rule, run
`node gate/sync.js`. **A checker that cried wolf would be switched off
within a week, and a switched-off gate is worse than no gate.**

Every asset must also *declare* its claims, with either a `claims:` block or an
explicit `claims: none`. Omitting the question fails, because silence is how
unsourced numbers get published.

Four ways to resolve a finding, and rewording the sentence to hide the claim
is not one of them:

1. add the claim to the asset's `claims:` block with its class and source
2. cut the number
3. mark the asset `BLOCKED` with the data request it needs
4. if it genuinely is not a claim, append
   `<!-- claim-check: ignore <why> -->` on that line

**What it cannot do:** tell you whether a sourced claim is *true*. That needs a
human opening the primary source. It checks that every number is *accounted
for*, which is the part a machine can own.

### It found four problems in this repository on its first run

The launch brief, the newsletter and the video shot list declared no claims at
all, and the weekly digest had no front matter. All four are fixed in the commit
that introduced the checker. That is the gate working, and it is the reason the
gate exists.

### And eleven more when it learned to read words

On 22 December 2026 the gate started reading phrases as well as numbers. It
stopped 11 lines in five files here. Each was cut or given a source.

## `draft.py`: a first draft, every Monday

Reads the latest sweep, asks a free open-source model (Qwen3.5-9B, Apache 2.0)
to pick one story and draft a post from the notes in `memory/`, runs the gate on
it, and gives the model one chance to fix what the gate stopped. The result goes
to `drafts/`, headed "Not approved". It runs on GitHub's own machine, with no
paid service and no key.

It will pick badly some weeks, and it only sees the headline and summary, never
the article. That's why a person opens the source before anything else happens.

## Tests

```bash
(cd tools/tests && python3 -m unittest discover -v)   # sweep, gate, drafter
node gate/gate.test.js                                # page and program agree
node alerts/triage.test.js                            # alert sorter
```

The sweep tests run entirely offline against fixture feeds, so they prove the
parsing, the window, the dedupe and the scoring. **They cannot prove the live
feed URLs are correct.** That is what `--check-feeds` is for:

```bash
python3 tools/signal_sweep.py --check-feeds
```

It fetches every live URL and every candidate under test and prints a verdict
per name — `OK 56 items, newest 0d old`, `DEAD HTTP 403`, `DEAD answered, but
not with a feed`. Run it in CI with the **signal sweep** workflow and the
`check_feeds` box ticked; the result lands in the run summary.

### What the first live run found, 2026-12-03

Eight of sixteen taps were shut, and the offline suite could not have known:

| Tap | Verdict |
|---|---|
| FMCSA newsroom | 403 to automated clients. Three URLs tried, including the DOT briefing room. |
| CVSA news | 403 to automated clients. Two URLs tried. |
| Trucknews.com | 403 to automated clients. Two URLs tried. |
| Transport Canada | Answers, but not with a feed. Two URLs tried. |
| Geotab, Samsara, Lytx, Fleet Owner | 404 at every path tried — no public feed found. |

Two things came out of that beyond the URLs.

First, a correctness bug. A site answering 403 with a well-formed HTML error
page was **parsing as valid XML with zero items**, which is indistinguishable
from a live feed having a quiet week. The sweep now requires the root element
to be `<rss>`, `<feed>` or `<RDF>`, and counts anything else as a dead tap.

Second, a design decision. Those eight are listed in `feeds.json` under
`blocked`, each with the reason and the date probed, rather than deleted. Every
digest reports the count. A source we cannot reach is a gap in coverage, and a
gap you have written down is not the same thing as one you have forgotten
about. CARB's URL was corrected and two trade feeds that do answer — Heavy Duty
Trucking and CCJ Digital — were added in their place, so the regulator class is
still represented.
