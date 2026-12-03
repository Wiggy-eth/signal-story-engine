---
routine: impact-report
schedule: first Tuesday of the month 08:40 local
reads: measurement/tracking-schema.md, handoffs/, CRM, memory/story-ledger.md
writes: outputs/impact-report.md
human_gate: none, but every number carries its query and its caveat
---

# Routine 07 — Impact Report

## Job
Report what the content influenced, honestly, including what it didn't.

## The chain we report
```
asset → conversation → handoff → meeting → opportunity → closed
```
Each arrow is a drop-off, and each drop-off is reported as a number. A report
that only shows the top of the chain is a vanity report.

## Attribution rules
- **Content-originated**: first touch is a content asset, recorded at handoff
  time, not reconstructed later.
- **Content-influenced**: the contact engaged with an asset before an opportunity
  was created. Reported separately, never added to originated.
- Never claim a deal twice. Never restate influenced as originated in a summary.
- Report the median and the spread on cycle time, not the average alone.
- If the sample is under 5, say so beside the number instead of publishing a
  percentage.

## Monthly format
1. The chain, with counts and drop-off at each step.
2. Top three assets by conversations started — not by impressions.
3. Which taps produced the stories that produced the conversations. This tells
   us where to spend reading time next month.
4. What the Claim Gate cut, and what that says about the drafting.
5. One thing to stop doing.

## The honesty clause
If the month's content influenced nothing measurable, the report says that in
the first line and proposes what to change. A report that cannot say that is not
a measurement system.
