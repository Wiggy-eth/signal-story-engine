# alerts/ — alert triage

**[Open the tool →](https://wiggy-eth.github.io/signal-story-engine/alerts/)**

A fleet alerting system that sends everything with the same weight stops being
read by week three. That is not a notification-settings problem. It is a
ranking problem.

This ranks, and shows the arithmetic for every decision — including the
decisions to stay quiet.

## How it scores

Four components per alert:

| Component | Range | What it asks |
|---|---|---|
| Time to consequence | 0–4 | How long before this costs something |
| Consequence if ignored | 0–4 | What it costs |
| Actionable now | 0–2 | Can a named person do something about it right now |
| Trust penalty | −3–0 | Drawn from the family's observed false-positive rate |

Then five buckets: **interrupt now**, **today's queue**, **missed window**,
**this week**, **suppressed**.

## The three rules that make it useful

**An un-actionable alert never interrupts.** If there is nothing a person can do
about it right now, it belongs in a weekly report. This is most of what makes
alert fatigue.

**A stale alert is never escalated.** If the action window has passed, the moment
it was useful is gone — so it moves to *missed window* rather than climbing the
list. The count of missed-window alerts is alert fatigue stated as a number
instead of as a feeling, and it is the most useful diagnostic on the page.

**Driver-conduct events route to coaching review, never to a discipline queue.**
Recommended actions lead with exoneration, because most reviewed footage shows
the driver was in the right. A tool that sorted drivers by badness would make
the camera rollout harder, which is the opposite of useful. This is enforced in
the tests, not just in the copy.

## On the sample run

26 synthetic alerts → 21 after duplicate collapse → **6 interruptions**, 1 flagged
as a missed window, 7 suppressed each with a stated reason.

The sample data is invented for demonstration. No figure in it comes from
ZenduIT, GoFleet or any real fleet.

## The policy is editable, and that is the point

The weights in `triage.js` are a starting position, not physics. The thresholds
are adjustable live in the UI so you can watch the ranking move. A fleet that
disagrees with the weights should change them rather than work around the
ranking.

## Running it on your own alerts

Paste a JSON array into the box on the page. Each alert needs `family`,
`vehicle`, `at` (ISO timestamp), and optionally `detail`. Nothing leaves the
browser. Unknown families degrade to a cautious default rather than throwing.

```bash
node alerts/triage.test.js    # 23 tests
```

The tests that matter assert what must never happen: un-actionable alerts
interrupting, low-trust alerts interrupting, stale alerts escalating, and any
recommendation anywhere using surveillance language.
