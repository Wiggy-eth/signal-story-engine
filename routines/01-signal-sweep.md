---
routine: signal-sweep
schedule: daily 06:40 local
reads: memory/signal-sources.md, memory/story-ledger.md, config.yml
writes: memory/story-ledger.md
human_gate: none
---

# Routine 01 — Signal Sweep

## Job
Collect from all eight taps, dedupe against the last 30 days, write to the
ledger. Produce no content. Make no judgements about quality.

## Steps
1. Read each tap listed in `memory/signal-sources.md` at its stated cadence.
   Skip taps not due today.
2. For tap 1, run only the saved queries. Refuse any result where the fleet
   count is under 5 — log it as suppressed rather than publishing a thin number.
3. For taps 2, 3, 4, pull verbatims. Store the exact sentence a human said. Never
   store a paraphrase in the verbatim field.
4. For tap 6, store the primary table alongside the signal, not a link to an
   article about it.
5. For tap 7, read-only. Record the observation and the thread, never the
   author's handle.
6. Dedupe: semantic near-match against open signals from the last 30 days.
   On a match, increment the count rather than creating a new record.
7. Three or more near-matches inside 30 days: flag `auto-promote`.
8. Append to `memory/story-ledger.md`. Do not reorder or rewrite existing rows.

## Stop conditions
- A tap returns an auth error: log it, carry on, and name the broken tap in the
  day's one-line summary. Do not substitute a different source.
- Tap 1 returns a result that fails k-anonymity: suppress, log, do not retry
  with a wider window to get the number over the line.

## Output
One line to the operator: `Sweep 2026-12-02 — 7 new, 3 deduped, 1 auto-promote
(S-0150), tap 4 unreachable.`
