#!/usr/bin/env python3
"""Routine 04 — the Claim Gate, as a CI check.

Scans the content assets in outputs/ and fails the build when a factual-looking
number appears in the body of an asset without a matching entry in that asset's
claim table.

Every asset must also DECLARE its claims — either a `claims:` block or an
explicit `claims: none`. An asset that simply omits the question fails, because
silence is how unsourced numbers get published.

It is deliberately narrow. It flags three shapes of number — percentages,
currency, and counts of 100 or more — because those are the ones that assert
something about the world. It does not flag word counts, scores out of 35, or
years. A checker that cried wolf would be switched off within a week, and a
switched-off gate is worse than no gate.

What it cannot do: tell you whether a sourced claim is TRUE. That needs a human
opening the primary source. This checks that every number is *accounted for*,
which is the part a machine can own.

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

CLAIM_SHAPES = [
    ("percentage", re.compile(r"\b\d{1,3}(?:\.\d+)?\s?%")),
    ("currency",   re.compile(r"[$£€]\s?\d[\d,]*(?:\.\d+)?")),
    ("multiple",   re.compile(r"\b\d{1,3}(?:\.\d+)?x\b")),
    ("count",      re.compile(r"\b\d{1,3}(?:,\d{3})+\b|\b\d{3,}\b")),
]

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
    backed = numbers(front)
    in_fence = False

    for i, line in enumerate(body.splitlines(), start=offset + 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if IGNORE.search(line):
            continue
        for kind, rx in CLAIM_SHAPES:
            for tok in rx.findall(line):
                n = normalise(tok)
                if not n or (kind == "count" and YEARISH.match(n)):
                    continue
                if n in backed:
                    continue
                findings.append({
                    "file": rel, "line": i, "kind": kind, "token": tok.strip(),
                    "detail": line.strip()[:110],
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
        print("\nall numbers accounted for.\n")
        print("Note: this means every number is traceable to a claim entry. It does")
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

    print(f"\n{len(failing)} unaccounted number(s) across {len(by_file)} file(s).")
    if failing:
        print("\nTo resolve, pick one — do not reword the sentence to hide the number:")
        print("  1. add the claim to the asset's claims: block with its class and source")
        print("  2. cut the number")
        print("  3. mark the asset BLOCKED with the data request it needs")
        print("  4. if it genuinely is not a claim, append on that line:")
        print("     <!-- claim-check: ignore <why> -->")
    return 1 if failing else 0


if __name__ == "__main__":
    raise SystemExit(main())
