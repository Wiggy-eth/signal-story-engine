---
routine: claim-gate
schedule: triggered per asset
reads: memory/claim-rules.md, memory/proof-library.md, the asset
writes: the asset's claim table and status
human_gate: Class B and D always; 24-hour clock
---

# Routine 04 — Claim Gate

## Job
Verify every factual sentence. Block the asset if any claim is unresolved.
This routine is adversarial toward the draft on purpose.

## Procedure
1. Extract every sentence that asserts a fact. Include sentences that imply one
   through a comparative or a number in a headline.
2. Classify each against the table in `memory/claim-rules.md`.
3. Resolve by class:
   - **A**: re-run the query ID. The number in the draft must match the number
     that comes back today. If it moved, the draft is wrong, not the query.
     Re-check k-anonymity. Re-check the date range stated in the asset.
   - **C**: open the primary source. Find the exact table or line. If the only
     reachable version is an article citing the source, the claim fails.
   - **B**: route to the named human with the exact sentence. Not the asset —
     the sentence. 24-hour clock.
   - **D**: default cut. Route to legal only if the operator asks.
   - **E**: rewrite to observed past tense against a real cohort, or cut.
   - **F**: cut. Do not route, do not soften, do not add "may".
4. Check the visual rules: no generated person presented as real, no readable
   generated text unverified character by character, no customer name in a chart.
5. Write the claim table into the asset's front matter with verification dates.
6. Set status: `clear-to-publish` only if unverified count is 0.

## Reporting
The gate reports what it cut, not only what it passed. A week where nothing was
cut means the gate is not working, and that gets flagged to the operator.

Example gate output (made up, to show the format):
```
Asset: li-post-fault-codes-cleared.md
Claims found: 5
  P-04 Class A — re-ran q_clear_noop_1026 → 61% confirmed, n=1,207, k-anon pass
  P-03 Class A — confirmed, 14 days median
  P-01 Class C — primary table opened, figure confirmed
  "most fleets never look at them" — Class F — CUT
  "this will cut your tow bill" — Class E — rewritten to P-02 observed result
Status: clear-to-publish. 1 cut, 1 rewritten.
```
