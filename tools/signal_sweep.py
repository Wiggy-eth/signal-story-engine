#!/usr/bin/env python3
"""Routine 01 — Signal Sweep, as code.

Fetches the configured feeds, normalises and dedupes what they published inside
the window, applies a MECHANICAL pre-score, and writes a dated sweep file.

What this does NOT do, on purpose: it does not decide what is worth writing
about. The seven-dimension council score in routines/02-story-council.md needs
judgement — Proof, Only-us, Reuse, Conversation odds and Channel-ready are left
blank for a human or an AI routine to fill in. A script that pretended to score
those would be the exact failure the claim gate exists to prevent.

Standard library only, so CI needs no install step.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import NamedTuple
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

UA = "signal-sweep/1.0 (+https://github.com/Wiggy-eth/signal-story-engine)"
TIMEOUT = 25

SOURCE_WEIGHT = {
    "regulator": 3,      # primary, claim-gate clearable
    "industry_data": 3,  # primary tables
    "ecosystem": 2,
    "company": 2,
    "trade_press": 1,
    "competitor": 1,     # a signal about the market, never a source for our claims
}

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "how", "in",
    "is", "it", "its", "new", "of", "on", "or", "that", "the", "this", "to",
    "what", "when", "why", "with", "you", "your",
}


# Words that turn up in every trucking headline, so sharing them means nothing.
COMMON = {
    "2026", "2027", "2028", "truck", "trucks", "trucking", "truckers", "trucker", "fleet",
    "fleets", "freight", "carrier", "carriers", "november", "december", "january", "year",
    "million", "billion", "says", "record", "high", "market", "class", "drivers", "driver",
    "shippers", "rates", "rate", "costs", "cost", "plan", "plans", "report", "first",
}


# ---------------------------------------------------------------- fetch/parse

class Fetched(NamedTuple):
    """Body, or the reason there is no body.

    The first live run printed nine failures and not one feed name, because
    progress went to stdout and errors went to stderr and CI interleaved them
    into two useless blocks. A diagnostic that does not name its subject is
    not a diagnostic.
    """
    body: bytes | None
    error: str = ""


def fetch(url: str) -> Fetched:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return Fetched(r.read())
    except urllib.error.HTTPError as e:
        return Fetched(None, f"HTTP {e.code}")
    except (urllib.error.URLError, OSError, ValueError) as e:
        return Fetched(None, f"{type(e).__name__}: {e}".split(chr(10))[0][:80])


def _text(el) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def first(kids: dict, *names: str):
    """An ElementTree element with no children is FALSY, so `a or b` silently
    drops a populated <description>. Always pick by explicit None check."""
    for n in names:
        if kids.get(n) is not None:
            return kids[n]
    return None


def _strip_tags(s: str) -> str:
    s = re.sub(r"<[^>]+>", " ", s)
    s = (s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
          .replace("&quot;", '"').replace("&#39;", "'").replace("&nbsp;", " "))
    return re.sub(r"\s+", " ", s).strip()


def parse_date(raw: str) -> dt.datetime | None:
    raw = (raw or "").strip()
    if not raw:
        return None
    try:
        d = parsedate_to_datetime(raw)
        return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError, IndexError):
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d"):
        try:
            d = dt.datetime.strptime(raw.replace("Z", "+0000") if fmt.endswith("%z") else raw, fmt)
            return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
        except ValueError:
            continue
    return None


def parse_feed(blob: bytes) -> list[dict] | None:
    """Handle RSS 2.0 and Atom without a third-party parser.

    Returns None when the body is not a feed at all. A tap that answers with
    an HTML error page is dead; before this returned [], and the digest
    counted it among the living.
    """
    try:
        root = ET.fromstring(blob)
    except ET.ParseError:
        return None

    # A well-formed HTML error page parses as XML perfectly happily and yields
    # zero items, which is indistinguishable from a quiet feed unless you look
    # at the root tag. <rss>, <feed> (Atom) and <RDF> (RSS 1.0) are feeds.
    if root.tag.split("}")[-1] not in ("rss", "feed", "RDF"):
        return None

    def tag(el):
        return el.tag.split("}")[-1]

    items: list[dict] = []
    for el in root.iter():
        t = tag(el)
        if t not in ("item", "entry"):
            continue
        kids = {tag(k): k for k in el}
        title = _text(kids.get("title"))
        if not title:
            continue
        link = ""
        for k in el:
            if tag(k) == "link":
                link = (k.get("href") or _text(k) or "").strip()
                if link:
                    break
        summary = _strip_tags(_text(first(kids, "description", "summary", "content", "encoded")))
        raw_date = _text(first(kids, "pubDate", "published", "updated", "date"))
        items.append({
            "title": _strip_tags(title),
            "url": link,
            "summary": summary[:600],
            "published": parse_date(raw_date),
        })
    return items


# ------------------------------------------------------------------ dedupe

def tokens(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOPWORDS and len(w) > 2}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def dedupe(signals: list[dict], threshold: float = 0.6) -> list[dict]:
    """Collapse near-duplicate headlines. Repetition across sources is evidence,
    so the surviving record counts how many distinct sources carried it."""
    clusters: list[dict] = []
    for s in signals:
        tk = tokens(s["title"])
        for c in clusters:
            same_url = s["url"] and s["url"] == c["url"]
            if same_url or jaccard(tk, c["_tokens"]) >= threshold:
                c["dupe_count"] += 1
                if s["source"] not in c["also_in"] and s["source"] != c["source"]:
                    c["also_in"].append(s["source"])
                # keep the most authoritative copy as the canonical one
                if SOURCE_WEIGHT.get(s["source_class"], 0) > SOURCE_WEIGHT.get(c["source_class"], 0):
                    c.update({k: s[k] for k in ("title", "url", "summary", "source", "source_class", "published")})
                    c["_tokens"] = tk
                break
        else:
            c = dict(s)
            c["_tokens"] = tk
            c["dupe_count"] = 1
            c["also_in"] = []
            clusters.append(c)
    return clusters


# ------------------------------------------------------------------- scoring

def word_pattern(word: str) -> re.Pattern:
    """Whole words only. It used to be `word in text`, which found "union" in
    "Union Pacific" and "tow" in "toward", and put a rail merger in the digest
    as a story about talking to drivers."""
    stem = word.endswith("*")
    return re.compile(r"\b" + re.escape(word.rstrip("*")) + (r"\w*" if stem else r"(?:s|es)?\b"))


def lexicon_hits(text: str, lexicon: dict[str, list[str]]) -> list[str]:
    low = text.lower()
    return sorted({name for name, words in lexicon.items()
                   if any(word_pattern(w).search(low) for w in words)})


def mark_coverage(signals: list[dict]) -> None:
    """Which other outlets are covering the same event in different words?

    dedupe() only merges near-identical headlines. On 2026-12-21 four outlets
    covered one EPA rule under four different headlines, so each one looked like
    a lonely story and scored 3 of 12. Two headlines count as the same event
    when they share two uncommon words. They stay separate rows; the row just
    records who else is on it.
    """
    df: dict[str, int] = {}
    for s in signals:
        for t in s["_tokens"]:
            df[t] = df.get(t, 0) + 1
    limit = max(3, len(signals) // 10)
    rare = [{t for t in s["_tokens"] if 1 < df[t] <= limit and t not in COMMON} for s in signals]
    for i, s in enumerate(signals):
        others = {o["source"] for j, o in enumerate(signals)
                  if j != i and o["source"] != s["source"] and len(rare[i] & rare[j]) >= 2}
        s["also_covered_by"] = sorted(others | set(s["also_in"]))


def score(sig: dict, now: dt.datetime, cfg: dict) -> dict:
    """Mechanical pre-score out of 12. Four components, each stated."""
    hay = f"{sig['title']} {sig['summary']}"
    pains = lexicon_hits(hay, cfg["pain_lexicon"])
    topics = lexicon_hits(hay, cfg["topic_lexicon"])

    age_days = None
    if sig["published"]:
        age_days = max(0.0, (now - sig["published"]).total_seconds() / 86400)
    recency = 3 if age_days is not None and age_days <= 2 else \
              2 if age_days is not None and age_days <= 5 else \
              1 if age_days is not None and age_days <= 10 else 0

    src = SOURCE_WEIGHT.get(sig["source_class"], 1)
    pain = min(3, len(pains) * 2)
    repetition = min(3, len(sig.get("also_covered_by", sig["also_in"])))

    sig.update({
        "pains": pains,
        "topics": topics,
        "age_days": round(age_days, 1) if age_days is not None else None,
        "s_recency": recency,
        "s_source": src,
        "s_pain": pain,
        "s_repetition": repetition,
        "sweep_score": recency + src + pain + repetition,
        "id": "S-" + hashlib.sha1(sig["title"].lower().encode()).hexdigest()[:6].upper(),
    })
    return sig


# ------------------------------------------------------------------ rendering

def render(signals: list[dict], broken: list[str], cfg: dict, now: dt.datetime, total_seen: int) -> str:
    thr = cfg.get("surface_threshold", 5)
    surfaced = [s for s in signals if s["sweep_score"] >= thr]
    quiet = [s for s in signals if s["sweep_score"] < thr]
    L: list[str] = []
    A = L.append

    A(f"# Signal sweep — {now:%Y-%m-%d}")
    A("")
    A(f"Produced by `tools/signal_sweep.py`. {total_seen} items seen across "
      f"{len(cfg['feeds'])} feeds, {len(signals)} after dedupe, "
      f"{len(surfaced)} at or above the surface threshold of {thr}.")
    A("")
    A("**This is a sweep, not a council.** The score below is mechanical: recency, "
      "source class, ICP-pain keyword match, and repetition across sources. "
      "Proof, Only-us, Reuse, Conversation odds and Channel-ready all need "
      "judgement and are deliberately blank. Nothing here is a decision to publish.")
    A("")

    if broken:
        A(f"**Taps that did not answer with a feed this run:** {', '.join(broken)}. Logged, not "
          "substituted. A dead tap is reported rather than quietly replaced.")
        A("")

    blocked = cfg.get("blocked", [])
    if blocked:
        A(f"**{len(blocked)} taps are known-shut and were not attempted:** "
          + ", ".join(b["name"] for b in blocked)
          + f". Last probed {max(b.get('last_probed', '?') for b in blocked)}. "
          "These have no URL that answers an automated client, so what they "
          "publish has to reach us another way. That is a gap in coverage, not "
          "a silent one.")
        A("")

    A("## Surfaced for the council")
    A("")
    if not surfaced:
        A("_Nothing cleared the threshold this run. That is a legitimate outcome "
          "and does not mean the sweep failed._")
    for s in sorted(surfaced, key=lambda x: -x["sweep_score"]):
        A(f"### {s['id']} · {s['sweep_score']}/12 · {s['source']}")
        A("")
        A(f"**{s['title']}**")
        A("")
        if s["summary"]:
            A(f"> {s['summary'][:320]}")
            A("")
        bits = [
            f"recency {s['s_recency']}/3" + (f" ({s['age_days']}d old)" if s["age_days"] is not None else " (no date)"),
            f"source {s['s_source']}/3 ({s['source_class']})",
            f"pain {s['s_pain']}/3" + (f" ({', '.join(s['pains'])})" if s["pains"] else " (none matched)"),
            f"repetition {s['s_repetition']}/3" + (f" (also: {', '.join(s['also_covered_by'])})" if s.get("also_covered_by") else ""),
        ]
        A("· ".join(b + " " for b in bits))
        A("")
        if s["source_class"] == "competitor":
            A("**Claim-gate note:** competitor source. A signal about the market, "
              "never a source for our own claims.")
            A("")
        if s["url"]:
            A(f"[source]({s['url']})")
            A("")
        A("Council score: `proof __ · pain __ · timing __ · only-us __ · reuse __ "
          "· conversation __ · channel __` → ` __/35`")
        A("")

    A("## Below threshold")
    A("")
    if quiet:
        for s in sorted(quiet, key=lambda x: -x["sweep_score"]):
            A(f"- `{s['sweep_score']}/12` {s['title']} — {s['source']}")
    else:
        A("_None._")
    A("")

    A("## Tap report")
    A("")
    by_src: dict[str, int] = {}
    for s in signals:
        by_src[s["source"]] = by_src.get(s["source"], 0) + 1
    A("| Feed | Items after dedupe | Surfaced |")
    A("|---|---|---|")
    for f in cfg["feeds"]:
        n = by_src.get(f["name"], 0)
        up = len([s for s in surfaced if s["source"] == f["name"]])
        note = next((f" ({b.split('(', 1)[1]}" for b in broken
                     if b.startswith(f["name"] + " (")), "")
        A(f"| {f['name']}{note} | {n} | {up} |")
    A("")
    A("A tap that surfaces nothing for six weeks gets reviewed or dropped. That "
      "rule is what keeps the feed list honest instead of accumulating.")
    A("")
    return "\n".join(L)


# ---------------------------------------------------------------------- email

def send_email(subject: str, body: str) -> bool:
    host, to = os.environ.get("SMTP_HOST"), os.environ.get("DIGEST_TO")
    if not host or not to:
        print("email: SMTP_HOST or DIGEST_TO not set — skipped (digest still committed)")
        return False
    import smtplib
    from email.message import EmailMessage
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, os.environ.get("SMTP_USER", to), to
    msg.set_content(body)
    port = int(os.environ.get("SMTP_PORT", "587"))
    with smtplib.SMTP(host, port, timeout=30) as smtp:
        smtp.starttls()
        if os.environ.get("SMTP_USER") and os.environ.get("SMTP_PASS"):
            smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        smtp.send_message(msg)
    print(f"email: sent to {to}")
    return True


# ----------------------------------------------------------------------- main

def run(cfg: dict, now: dt.datetime, fetcher=fetch) -> tuple[str, list[dict], list[str]]:
    window = dt.timedelta(days=cfg.get("window_days", 10))
    raw: list[dict] = []
    broken: list[str] = []
    for f in cfg["feeds"]:
        got = fetcher(f["url"])
        if got.body is None:
            broken.append(f"{f['name']} ({got.error or 'unreachable'})")
            print(f"  DEAD  {f['name']:<24} {got.error or 'unreachable'}", file=sys.stderr)
            continue
        items = parse_feed(got.body)
        if items is None:
            broken.append(f"{f['name']} (not a feed)")
            print(f"  DEAD  {f['name']:<24} answered, but not with XML", file=sys.stderr)
            continue
        print(f"  ok    {f['name']:<24} {len(items)} items", file=sys.stderr)
        for item in items:
            if item["published"] and (now - item["published"]) > window:
                continue
            item.update(source=f["name"], source_class=f.get("source_class", "trade_press"))
            raw.append(item)
    signals = dedupe(raw)
    mark_coverage(signals)
    signals = [score(s, now, cfg) for s in signals]
    return render(signals, broken, cfg, now, len(raw)), signals, broken


def save_signals(signals: list[dict], path: str, now: dt.datetime) -> None:
    """The same list as data, best first, for tools/draft.py to read."""
    keep = ("id", "title", "url", "source", "source_class", "summary", "pains",
            "also_covered_by", "sweep_score")
    rows = [{**{k: s[k] for k in keep},
             "published": s["published"].isoformat() if s["published"] else None}
            for s in sorted(signals, key=lambda x: -x["sweep_score"])]
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"swept": f"{now:%Y-%m-%d}", "signals": rows}, fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def check_feeds(cfg: dict) -> int:
    """Probe every configured feed, and every candidate under test, by name.

    The point is to replace a dead URL with one that has been observed to
    work, rather than with another guess. Candidates live in the config under
    "candidates" and are deleted once one of them has been promoted.
    """
    rows: list[tuple[str, str, str]] = []
    targets = ([(f["name"], f["url"], "live") for f in cfg["feeds"]]
               + [(c["name"], c["url"], "candidate") for c in cfg.get("candidates", [])])

    for name, url, kind in targets:
        got = fetch(url)
        if got.body is None:
            rows.append((kind, name, f"DEAD    {got.error}"))
            continue
        items = parse_feed(got.body)
        if items is None:
            rows.append((kind, name, "DEAD    answered, but not with a feed"))
        elif not items:
            rows.append((kind, name, "EMPTY   parsed as a feed, zero items"))
        else:
            newest = max((i["published"] for i in items if i["published"]), default=None)
            age = f", newest {(dt.datetime.now(dt.timezone.utc) - newest).days}d old" if newest else ""
            rows.append((kind, name, f"OK      {len(items)} items{age}"))

    width = max(len(n) for _, n, _ in rows)
    for kind in ("live", "candidate"):
        subset = [r for r in rows if r[0] == kind]
        if not subset:
            continue
        print(f"\n{kind.upper()} FEEDS")
        for _, name, verdict in subset:
            print(f"  {name:<{width}}  {verdict}")

    live_rows = [r for r in rows if r[0] == "live"]
    dead = [n for k, n, v in live_rows if not v.startswith("OK")]
    print(f"\n{len(live_rows) - len(dead)} of {len(live_rows)} live feeds answered.")
    if dead:
        print("Dead: " + ", ".join(dead))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(os.path.dirname(__file__), "feeds.json"))
    ap.add_argument("--out-dir", default=os.path.join(os.path.dirname(__file__), "..", "digests"))
    ap.add_argument("--email", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="print, write nothing")
    ap.add_argument("--check-feeds", action="store_true",
                    help="probe every feed and candidate URL and report, fetch nothing else")
    args = ap.parse_args()

    with open(args.config) as fh:
        cfg = json.load(fh)
    if args.check_feeds:
        return check_feeds(cfg)

    now = dt.datetime.now(dt.timezone.utc)
    md, signals, broken = run(cfg, now)

    if args.dry_run:
        print(md)
        return 0

    os.makedirs(args.out_dir, exist_ok=True)
    path = os.path.join(args.out_dir, f"{now:%Y-%m-%d}-sweep.md")
    with open(path, "w") as fh:
        fh.write(md)
    save_signals(signals, os.path.join(args.out_dir, "latest.json"), now)
    print(f"\nwrote {path} — {len(signals)} signals, {len(broken)} feeds unreachable")

    if args.email:
        send_email(f"Signal sweep — {now:%Y-%m-%d}", md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
