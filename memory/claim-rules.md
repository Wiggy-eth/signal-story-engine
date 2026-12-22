---
name: claim-rules
description: The fact-check gate. Blocking. Extended for driver-facing video, which is this company's real claim risk.
---

# Claim rules

Every factual sentence in every asset is classified before publish. The gate is
blocking: one unresolved claim and the asset does not reach a publish queue.
The gate does not soften a claim to get it through.

## Classification
| Class | Definition | Required evidence | Cleared by |
|---|---|---|---|
| **A — Our data** | A number from our product or connected-vehicle base | Query ID, date range, fleet count, k-anonymity check | Routine, if the query resolves to the same number today |
| **B — Customer** | A named customer's result or quote | Written sign-off on the exact sentence, dated | Human only |
| **C — Third party** | Industry or regulator figure | Primary source, year, exact table or line | Routine, if the source is primary |
| **D — Comparative** | Any claim against Samsara, Motive, Lytx, Netradyne or another named vendor | Legal review | Human only. Default is cut. |
| **E — Forward-looking** | "will reduce", "can save", "expect to see" | Reframed to an observed past result, or cut | Routine reframes, human approves |
| **F — Unsourceable** | Sounds true, no source | Cut | Nobody |
| **S — Safety outcome** | Collision, injury, claim-rate or insurance-premium effect | Primary study or our own A-class cohort, with n and period stated. No vendor-reported industry figure. | Human, named, with legal aware |
| **P — Privacy / compliance** | Any statement about what in-cab video may record, retain or disclose | Statute or regulation cited by name and section; Canadian federal and provincial handled separately | Human only |
| **G — Partner / ecosystem** | Any claim about Geotab, a Marketplace listing, or a partner's product | Partner's own current published material, plus whatever the partner agreement requires | Human only |

## Why S, P and G exist here
ZenduIT sells driver-facing cameras with face AI and drowsiness detection, into
Canadian fleets, through a partner channel. That creates three claim surfaces a
generic content process doesn't have:

- **S:** The category is full of circulating collision-reduction percentages
  with no primary study behind them. Repeating one is the easiest way to lose
  credibility with a safety manager, and the fastest way to create a problem for
  legal. One such figure — "20 to 40% fewer at-fault collisions in 12 months" —
  turned up in research for this build, attributed to a vendor guide with no
  underlying study. It is logged in the retired-claims list and will not be used.
- **P:** What a camera records of a driver is regulated, and it varies by
  province and by whether the fleet is unionised. A confident wrong sentence
  here damages a customer, not just us.
- **G:** Half the available stories touch the Geotab ecosystem. What may be
  claimed about it is set by the partner agreement, not by us.

## Hard stops
- No rounded-up average presented as typical. Wide spread, publish the spread.
- No single customer's result stated as a product capability.
- No third-party figure cited from a secondary article. Primary table or nothing.
- No "up to" anything.
- No claim with the number left out: "most fleets", "studies show". It needs a
  source exactly like a number does.
- No invented anecdote. "Somebody told me last week" is a claim too.
- No safety or compliance claim without the regulation or study cited precisely.
- **No content that frames in-cab video as catching drivers.** Not as a joke,
  not as a hook, not implied. It is wrong on the facts of how fleets succeed with
  cameras, and it hands the objection to every driver in the room.
- **No real incident footage, ever**, without written driver consent plus fleet
  consent. No recognisable driver face. No readable plate. No identifiable
  location that pins a customer's route.
- No generated face presented as a driver, customer or employee.
- No generated on-screen text. Every number on screen is a real text layer added
  in the edit.

## Output
Each asset carries its claim table in front matter:

```
claims:
  - text: "650 drivers who already use a driver-facing camera rate it 2.24 out of 10"
    class: C
    source: ATRI, 12 April 2023, https://truckingresearch.org/2023/04/new-atri-research-identifies-strategies-for-improving-driver-facing-camera-approval-and-utilization/
    verified: 2026-12-22
```

## Escalation
B, D, S, P and G route to a named human on a 24-hour clock. If the clock runs
out, the asset publishes with the claim removed — not with the claim pending.
