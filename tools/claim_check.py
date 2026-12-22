#!/usr/bin/env python3
"""Routine 04 — the Claim Gate, as a CI check.

Scans the content assets in outputs/ and fails the build when a claim in the
body has no source behind it. Three kinds of thing stop an asset:

  numbers   percentages, money, multiples, counts of 100 or more
  words     claims with the number left out: "most footage", "studies show"
  never     things no source can fix: "up to 40%", catching drivers, hype

The rules live in gate/rules.json, shared with the box on the public page.

A claim counts as sourced only when the asset's `claims:` block has an entry
that contains it AND that entry names a `source:`. Every asset must declare its
claims, either with a block or an explicit `claims: none`, because silence is
how unsourced numbers get published.

Two holes this version closes, both found in this repository on 2026-12-22:
  - It used to read only digits, so "most of the footage turns out to show your
    driver was in the right" went straight through with no source at all.
  - It used to accept any number anywhere in the front matter, so a word count
    of 171 could vouch for "171 fleets", and a claim listed with an excuse
    instead of a source still passed.

What it cannot do: tell you whether a sourced claim is TRUE. That needs a human
opening the primary source.

Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

FM = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
FENCE = re.compile(r"^\s*(```|~~~)")
IGNORE = re.compile(r"<!--\s*claim-check:\s*ignore\s+(?P<reason>[^>]+?)\s*-->")

RULES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "gate", "rules.json")
with open(RULES_PATH, encoding="utf-8") as _fh:
    RULES = json.load(_fh)
for _group in ("never", "words", "numbers"):
    for _rule in RULES[_group]:
        _rule["rx"] = re.compile(_rule["pattern"], re.I)

NUMBER_WHY = "A number needs a source you can name and open."
NOT_A_SOURCE = re.compile(r"^\W*(?:none|n/?a|tbd|todo|unknown|needs?|pending)\b", re.I)

YEARISH = re.compile(r"^(?:19|20)\d{2}$")


def numbers(text: str) -> set[str]:
    """Every number in a blob, normalised, so '$1,840' and '1840' match."""
    out = set()
    for raw in re.findall(r"\d[\d,]*(?:\.\d+)?", text):
        n = raw.replace(",", "")
        n = n[:-2] if n.endswith(".0") else n
        out.add(n)
    return out


def normalise(token: str) -> str:
    n = re.sub(r"[^\d.]", "", token).replace(",", "")
    return n[:-2] if n.endswith(".0") else n


def scan(text: str) -> list[dict]:
    """Every claim-shaped thing in the text. Overlaps are removed, so
    "up to 40%" is one problem. gate/gate.js does exactly the same."""
    found: list[dict] = []
    for group in ("never", "words", "numbers"):
        for rule in RULES[group]:
            for m in rule["rx"].finditer(text):
                if rule["kind"] == "count" and YEARISH.match(m.group()):
                    continue
                if any(m.start() < f["end"] and m.end() > f["start"] for f in found):
                    continue
                found.append({"kind": rule["kind"], "group": group, "token": m.group().strip(),
                              "why": rule.get("why", NUMBER_WHY), "start": m.start(), "end": m.end()})
    return sorted(found, key=lambda f: f["start"])


def claim_entries(front: str) -> list[dict]:
    """The `claims:` block as a list of {text, class, source, ...}.

    Reads the small slice of YAML these files use: a list of flat entries whose
    values may be quoted, or folded over several lines with `>`.
    """
    m = re.search(r"^claims\s*:[^\S\n]*\n((?:[^\S\n]+.*\n?|\s*\n)+)", front, re.M)
    entries: list[dict] = []
    key = None
    for line in (m.group(1).splitlines() if m else []):
        item = re.match(r"\s*-\s+(\w+)\s*:\s*(.*)$", line)
        field = re.match(r"\s+(\w+)\s*:\s*(.*)$", line)
        if item:
            entries.append({})
        if (item or field) and entries:
            key, value = (item or field).groups()
            entries[-1][key] = "" if value in (">", "|") else value.strip()
        elif key and entries:
            entries[-1][key] = (entries[-1][key] + " " + line.strip()).strip()
    return [{k: v.strip("\"'") for k, v in e.items()} for e in entries]


def has_source(entry: dict) -> bool:
    src = entry.get("source", "")
    return bool(src) and not NOT_A_SOURCE.match(src)


def is_backed(finding: dict, entries: list[dict]) -> bool:
    if finding["group"] == "never":
        return False
    for e in entries:
        if not has_source(e):
            continue
        if finding["group"] == "words" and finding["token"].lower() in e.get("text", "").lower():
            return True
        if finding["group"] == "numbers" and normalise(finding["token"]) in numbers(e.get("text", "")):
            return True
    return False


def split_front_matter(src: str) -> tuple[str, str, int]:
    m = FM.match(src)
    if not m:
        return "", src, 0
    offset = src[: m.end()].count("\n")
    return m.group(1), src[m.end():], offset


def has_claim_table(front: str) -> bool:
    return bool(re.search(r"^\s*claims\s*:", front, re.M))


def declares_no_claims(front: str) -> bool:
    return bool(re.search(r"^\s*claims\s*:\s*none\b", front, re.M | re.I))


def is_blocked(front: str) -> bool:
    return "BLOCKED" in front or bool(re.search(r"^\s*status\s*:\s*template", front, re.M))


def check_file(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    front, body, offset = split_front_matter(src)
    findings: list[dict] = []
    rel = os.path.relpath(path)

    if not front.strip():
        findings.append({"file": rel, "line": 1, "kind": "no-front-matter",
                         "detail": "asset has no front matter, so no claim table and no status"})
        return findings

    blocked = is_blocked(front)
    entries = claim_entries(front)
    for e in entries:
        if e.get("class") != "not-a-claim" and not has_source(e):
            findings.append({"file": rel, "line": 1, "kind": "claim-without-source",
                             "token": e.get("text", "")[:60],
                             "detail": "listed in the claims block, but no source is named",
                             "blocked_asset": blocked})
    in_fence = False

    for i, line in enumerate(body.splitlines(), start=offset + 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if IGNORE.search(line):
            continue
        for f in scan(line):
            if is_backed(f, entries):
                continue
            findings.append({
                "file": rel, "line": i, "kind": f["kind"], "token": f["token"],
                "why": f["why"], "detail": line.strip()[:110],
                "blocked_asset": blocked,
            })
    if not has_claim_table(front) and not declares_no_claims(front) and not blocked:
        findings.insert(0, {"file": rel, "line": 1, "kind": "no-claim-declaration",
                            "detail": "asset declares neither a claims: block nor claims: none",
                            "blocked_asset": blocked})
    return findings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*", default=None,
                    help="files or dirs to check (default: outputs/)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--allow-blocked", action="store_true",
                    help="do not fail on assets already marked BLOCKED or template")
    args = ap.parse_args()

    roots = args.paths or [os.path.join(os.path.dirname(__file__), "..", "outputs")]
    files: list[str] = []
    for root in roots:
        if os.path.isfile(root):
            files.append(root)
            continue
        for dirpath, _, names in os.walk(root):
            files += [os.path.join(dirpath, n) for n in sorted(names) if n.endswith(".md")]

    all_findings: list[dict] = []
    for f in sorted(files):
        all_findings += check_file(f)

    failing = [f for f in all_findings
               if not (args.allow_blocked and f.get("blocked_asset"))]

    if args.json:
        print(json.dumps({"checked": len(files), "findings": all_findings,
                          "failing": len(failing)}, indent=2))
        return 1 if failing else 0

    print(f"claim gate: {len(files)} assets checked")
    if not all_findings:
        print("\nevery claim it can recognise has a source.\n")
        print("Note: this means each one is traceable to a claim entry. It does")
        print("NOT mean the claims are true — that needs a human opening the source.")
        return 0

    by_file: dict[str, list[dict]] = {}
    for f in all_findings:
        by_file.setdefault(f["file"], []).append(f)

    for path, items in by_file.items():
        print(f"\n  {path}")
        for it in items:
            mark = "held" if it.get("blocked_asset") and args.allow_blocked else "FAIL"
            tok = f" `{it['token']}`" if it.get("token") else ""
            print(f"    {mark}  line {it['line']}  {it['kind']}{tok}")
            print(f"          {it['detail']}")

    print(f"\n{len(failing)} unsourced claim(s) across {len(by_file)} file(s).")
    if failing:
        print("\nTo resolve, pick one — do not reword the sentence to hide the claim:")
        print("  1. add the claim to the asset's claims: block with its class and source")
        print("  2. cut the claim")
        print("  3. mark the asset BLOCKED with the data request it needs")
        print("  4. if it genuinely is not a claim, append on that line:")
        print("     <!-- claim-check: ignore <why> -->")
    return 1 if failing else 0


if __name__ == "__main__":
    raise SystemExit(main())
