# Measurement

Two tables and one rule. The rule: a number is recorded at the moment it happens,
never reconstructed from memory at reporting time.

## Table 1 — conversations
One row per substantive conversation. Not per impression, not per like.

| Field | Type | Notes |
|---|---|---|
| conv_id | id | |
| date | date | |
| asset_id | fk | the asset that started it |
| story_id | fk | so we can score taps, not just assets |
| channel | enum | linkedin / newsletter / video / event / inbound |
| surface | enum | public comment / DM / reply-to-email |
| person | text | name + title |
| fleet | text | |
| units | int | approximate power units, nullable |
| icp_match | bool | against memory/icp.md |
| pain | enum | one of the four, or null |
| verbatim | text | their words, exact |
| bucket | enum | sales / cs / signal / noise — set by routine 06 |
| audience | enum | fleet / partner — a channel business needs both counted separately |
| partner_id | fk | which reseller, where the conversation came through a partner |
| handed_to | text | person, not team |
| handed_at | datetime | |

## Table 2 — outcomes
One row per handoff. Updated, never duplicated.

| Field | Type | Notes |
|---|---|---|
| handoff_id | fk | |
| meeting_held | bool + date | |
| opp_created | bool + date + amount | |
| attribution | enum | originated / influenced — never both |
| closed | enum | won / lost / open |
| cycle_days | int | computed |
| route | enum | direct / partner-registered |
| lost_reason | text | recorded even when it stings |

## Why audience and route are in here
ZenduIT sells through a channel. A content operation that reports one funnel in
a two-funnel business will over-credit direct demand and under-credit the work
that actually moves revenue — arming partners. Partner-sourced conversations
are counted, reported and credited separately, and a partner-registered deal is
never counted as content-originated direct.

## The chain, reported monthly

**Sample numbers, to show the format. Nothing has been published yet.**

```
assets published        →  12
conversations started   →  41   (3.4 per asset)
  of which ICP          →  24   (59%)
handed to sales         →   9
meetings held           →   6   (67% of handoffs)
opportunities created   →   3
  originated            →   2
  influenced            →   1
closed won              →   1   (sample under 5 — no rate published)

partner-side, same month
  partner assets sent     →   4
  partners who used them  →   7   (of 19 active)
  partner conversations   →  12
  partner-registered opps →   2
```

The partner block is reported beside the direct block and never added to it.
"Partners who used them" is the honest channel metric: an enablement asset
nobody sends is an asset that did nothing, however good it was.

## What we refuse to report
- Impressions as a headline metric.
- Engagement rate without the conversation count beside it.
- "Influenced pipeline" as a single large number with no drop-off chain.
- A conversion rate on a denominator under 5.
- Any attribution assembled after the fact from a CRM field nobody filled in at
  the time.
