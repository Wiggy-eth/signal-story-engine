---
name: signal-sources
description: Eight taps, rebuilt for a channel-led telematics company. Each has an owner, a cadence, and a reason to exist.
---

# Signal map

A tap that produces no promoted story for six weeks gets reviewed or dropped.
That rule is what keeps the map honest instead of accumulating.

| # | Tap | Read for | Cadence | Discipline |
|---|---|---|---|---|
| 1 | **Sales + discovery calls** | Objections, and the exact sentence a prospect used to name the pain | Daily | Store the verbatim, never the summary. Highest-yield tap in every content operation I've seen described. |
| 2 | **Partner and reseller channel** | What the channel is losing deals on. What they ask for and never get. | Weekly | Partner managers are the tap. A quarterly partner question — "what do you wish we'd written?" — belongs here. |
| 3 | **Support tickets** | The same question asked three times in a week | Daily | Theme clustering, rolling 7-day window. |
| 4 | **CS / QBR notes** | Results worth a case study. Churn-save reasons. Expansion signals. | Weekly | Nothing published without written sign-off on the sentence. |
| 5 | **Product releases** | The release note nobody outside the company will ever read, that answers a real objection | Per release | Read the changelog against tap 1's objection list, not on its own. A release is a story only if it closes an objection. |
| 6 | **Regulatory + ecosystem calendar** | Dated events we can be early to: CVSA Roadcheck and Brake Safety Week, CARB deadlines, MTO and provincial changes, Geotab Marketplace and Connect dates | Weekly | Primary sources only. Every item carries its date and section number. Canadian and US handled separately. |
| 7 | **Industry data + competitor publications** | Operating-cost releases, insurance and claims data, and what Samsara, Motive, Lytx and Netradyne publish | On release | Primary tables stored with the signal. A competitor's claim is a signal about the market, never a source for ours. |
| 8 | **Where fleet people actually talk** | Unprompted language. Problems with no ticket yet. Driver-side sentiment about cameras. | 2× weekly | Read-only. Record the observation, never the handle. Nothing quoted without asking in the thread. Driver forums are read for understanding, never for material to mock. |
| 9 | **Our own comments and replies** | The loop closing | 2× weekly | Every reply is a signal. The count of promoted tap-9 signals is the engine's health metric. |

Nine, not eight. Tap 2 is the addition the real company requires: a channel-led
business whose content operation has no channel tap is reading only half its
market.

## Signal record format
```
S-0147 | 2026-12-02 | tap 1 | "We bought cameras two years ago. Nobody's
logged into the portal since March." — prospect, 140-unit mixed fleet,
discovery call
→ dedupe: near-match to S-0112, S-0131. Count now 3. Auto-promote to scoring.
```

Three near-matches in 30 days auto-promotes a signal to scoring regardless of
its individual score. Repetition is itself the evidence.
