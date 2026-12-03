---
story: A — alert fatigue
channel: linkedin
status: BLOCKED AT GATE — do not publish
blocked_on: data request D-01
claims:
  - text: "Most fleets act on a small fraction of the alerts they receive"
    class: A (required)
    source: NONE — needs D-01
    verdict: BLOCKED
  - text: "Alert volume is the reason portal logins collapse after the first quarter"
    class: A (required)
    source: NONE
    verdict: BLOCKED
gate_notes: >
  This is the week's highest-scoring story and it cannot ship. Kept in the
  repository deliberately: a content system is only as honest as the drafts it
  refuses to publish, and this is what that refusal looks like.
---

# BLOCKED — reference copy only

The draft below is held at the claim gate. Both of its load-bearing sentences
need a number from the connected-vehicle base, and I don't have one. Two things
I did *not* do: publish it with "many fleets" in place of the number, and go
find a competitor's statistic to prop it up.

---

> Your alerting system stopped working in March. Nobody told you, because the
> alerts kept arriving.
>
> [NEEDS D-01: share of alerts acknowledged vs actioned, 90 days, min 5 fleets]
>
> That's not a notification-settings problem. It's a ranking problem. Every
> alert arrives with the same weight, so the first week you read all of them,
> the second week you skim, and by the second month you've built the habit every
> fleet builds: you check the system after something happens instead of before.
>
> [NEEDS D-01: login decay curve, if available]
>
> The fix isn't fewer alerts. It's alerts that arrive in an order.
>
> What's the one alert you'd keep if you could only keep one?

---

## To unblock
1. Run D-01 — alerts raised vs acknowledged vs actioned, per fleet, 90 days,
   bucketed by type, minimum 5 fleets per reported cell.
2. If the number is good, this becomes the strongest post in the queue, because
   the company has already published on alert fatigue qualitatively and this
   puts a figure behind its own argument.
3. If the number is bad, that's worth knowing before a campaign is built on it.
