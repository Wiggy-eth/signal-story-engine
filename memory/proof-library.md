---
name: proof-library
description: What can be claimed today, what needs verifying at primary, and what needs ZenduIT's data. Nothing is attributed to ZenduIT or its customers.
---

# Proof library

Three tables. The drafter may only use claims from Table 1. Table 2 is the
to-do list before Table 1 grows. Table 3 is what I'd ask for on day one.

**Standing rule for this build:** no figure is attributed to ZenduIT, GoFleet
or any of their customers anywhere in it. I don't have their data and I'm not
going to invent a number and put their name on it.

---

## Table 1 — usable now (public, primary, cited)

| ID | Claim | Class | Source | Status |
|---|---|---|---|---|
| P-01 | Roadside breakdown direct cost, mid-size fleet: median figure per event | C | ATRI, *An Analysis of the Operational Costs of Trucking*, current edition, operational-cost table | **Verify at primary before first use.** ATRI publishes annually; the figure moves. Cite edition and table. |
| P-02 | CVSA International Roadcheck out-of-service rates by category | C | CVSA annual Roadcheck results release | Verify edition. Brake and tyre categories are the usable ones. |
| P-03 | CARB Clean Truck Check annual compliance window and testing requirement | C | CARB programme page, cited by regulation section | Verify dates each year. Applies to California-operating fleets only — say so. |
| P-04 | ZenduIT product capabilities as published: ZenduCAM Z6 dual-facing with distracted-driving detection; ADAS 3/4-channel with driver monitoring and 6-axis sensor; ZenduMaintenance auto-generates work orders from faults; ZenduONE marketplace of 15+ apps with reseller-set pricing | G | ZenduIT and GoFleet published product pages and Geotab Marketplace listings | **Verify against current spec sheets.** Model naming varies across sources (ZenCAM vs ZenduCAM) — confirm before publishing a model name. |
| P-05 | ~~ZenduIT company profile: customer count and connected-vehicle count~~ | G | — | **RETIRED 2026-12-03.** Checked against the company's own website and could not be confirmed there. Moved to the retired list below. Do not use. |
| P-06 | GoFleet secured $2.7M from FedDev Ontario | G | GoFleet product-update post, 2025 | Verify at primary. Useful for a partner-facing credibility line, not for a fleet-facing post. |

---

## Table 2 — verification queue

Everything in Table 1 marked *verify at primary* needs one pass before the
first asset ships. That pass is a 90-minute job and it is the first thing I'd
do with site access. Direct page fetches were blocked in the environment this
build was produced in, so every ZenduIT-sourced line above came through search
summaries rather than from the page, and is flagged accordingly.

---

## Table 3 — data requests

The queries that would turn this from a system into an engine. Each one is
written as a spec, so it can be handed to whoever owns the warehouse.

| Req | Question it answers | Spec | Why it's worth the ask |
|---|---|---|---|
| D-01 | How much of the alert volume does a fleet actually act on? | Alerts raised vs acknowledged vs actioned, per fleet, 90 days, bucketed by alert type. Min 5 fleets per reported cell. | This is the alert-fatigue story with our own number behind it. Their own blog already named the problem — this is the proof for it. |
| D-02 | How long between first related fault code and failure? | Median and distribution of lag from first code to unplanned event, by code family. n and period stated. | The maintenance story. Turns ZenduMaintenance's auto-work-order feature from a feature into an argument. |
| D-03 | How often is footage used to exonerate rather than to coach? | Share of reviewed video events resolved as driver-not-at-fault. | The single most valuable number in the company for selling cameras, and the one that makes the driver meeting winnable. If this number is good, it is the launch message. |
| D-04 | What does the channel actually win with? | Win/loss by partner, by objection recorded, 12 months. | Tells us which objection to write against instead of guessing. |
| D-05 | Which assets precede a partner-sourced opportunity? | First-touch content asset on partner-registered deals. | Closes the measurement loop on the channel side, which is where the revenue is. |

### Retired
- ~~"10,000+ customers, 40,000+ connected vehicles"~~ — Class G, retired
  2026-12-03. Appeared in a search summary of a company profile. Checked
  against ZenduIT's own website and not found there. It may well be accurate,
  and it may be published somewhere I didn't reach — but a company-scale figure
  that can't be traced to the company's own current material is not publishable,
  least of all back at the company itself. If the team confirms it with a
  source, it returns to Table 1 with that source attached.
- ~~"Canadian, founded 2015"~~ — same source, same problem. Lower stakes, same
  rule. Confirm before use.
- ~~"20 to 40% fewer at-fault collisions in 12 months"~~ — Class S. Turned up
  in a vendor guide during research for this build, with no underlying study
  cited. Not usable. Logged here so nobody re-finds it and assumes it's clean.
- ~~"Reduce downtime by up to 40%"~~ — Class E and "up to" is banned.

### Why this list is in the repository
Three entries, two of them retired by checking my own research rather than
somebody else's. A proof library without a retired list is a library nobody
has audited.
