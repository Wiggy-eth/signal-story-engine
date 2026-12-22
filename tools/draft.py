#!/usr/bin/env python3
"""Routines 02 to 04, chained: pick a story, draft it, run the gate on it.

Runs straight after the sweep. It reads digests/latest.json, asks a small
open-source model to choose one story for a fleet manager and draft a LinkedIn
post, runs the claim gate over the draft, gives the model one chance to cut
what was stopped, and writes everything to drafts/YYYY-MM-DD.md.

It never publishes. Every file it writes says so at the top, because a small
model working from a headline and a summary gets things wrong. What it saves is
the blank page, not the judgement.

What the model is told comes from memory/, the same files a person reads. Change
memory/brand-voice.md and next Monday's draft changes.

The model runs on the machine itself, through tools/model/, so there is no
API key, no bill, and nothing leaves the computer.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import claim_check  # noqa: E402

MEMORY = ("icp.md", "brand-voice.md", "no-go-list.md")
SHORTLIST = 15

PICK = """Below are this week's fleet news stories. Pick the ONE that matters most to the \
fleet manager described in your notes: someone who runs safety or maintenance for 40 to 400 vehicles.

Prefer a story where something changed for the yard: a rule, a deadline, a recall, a cost, a \
finding. It should touch one of the four pains. Skip product launches, vendor announcements, \
company earnings, mergers, freight rates, politics and anything about one named company.

{stories}

Answer with JSON:
"pick": the story id
"why": one sentence, why a fleet manager would care
"angle": one sentence, the point our post should make
"question": the question the post should end on, one a fleet manager could answer from experience"""

DRAFT = """Write a LinkedIn post for that fleet manager, 90 to 150 words, based on this story.

Headline: {title}
Source: {source}
What it says: {summary}

Our point: {angle}
End on this question, or a plainer version of it: {question}

Rules:
- Use only facts that are written above. If you are not sure, leave it out.
- No statistics unless they are written above.
- Do not name any telematics or camera company, and do not mention our product.
- Start with the problem or the news, not with a question.
- Short paragraphs with a blank line between them. No headings, no bullet points, no hashtags, no emoji.

Write only the post."""

FIX = """The claim gate stopped this post. Remove each of these completely. Do not reword them to \
get around the gate, and do not add anything new.

{problems}

The post:

{post}

Write only the corrected post."""


def memory_notes() -> str:
    parts = []
    for name in MEMORY:
        with open(os.path.join(ROOT, "memory", name), encoding="utf-8") as fh:
            _, body, _ = claim_check.split_front_matter(fh.read())
            parts.append(body.strip())
    return "You draft posts for a fleet software company. These are your notes.\n\n" + "\n\n---\n\n".join(parts)


def shortlist(signals: list[dict], n: int = SHORTLIST) -> list[dict]:
    """Best-scoring stories, minus the ones from competitors or about them:
    those are news about the market, never something to write from."""
    def about_competitor(s):
        return any(f["kind"] == "competitor" for f in claim_check.scan(s["title"]))
    return [s for s in signals if s["source_class"] != "competitor" and not about_competitor(s)][:n]


def format_stories(stories: list[dict]) -> str:
    out = []
    for s in stories:
        also = f" (also covered by {', '.join(s['also_covered_by'])})" if s.get("also_covered_by") else ""
        out.append(f"{s['id']}: {s['title']} [{s['source']}]{also}\n   {s['summary'][:260]}")
    return "\n".join(out)


def problems(findings: list[dict]) -> str:
    return "\n".join(f'- "{f["token"]}": {f["why"]}' for f in findings)


def run(ask, data: dict, notes: str) -> dict:
    """`ask(system, user, schema=None)` returns the model's text."""
    stories = shortlist(data["signals"])
    schema = {
        "type": "object",
        "properties": {
            "pick": {"enum": [s["id"] for s in stories]},
            "why": {"type": "string"},
            "angle": {"type": "string"},
            "question": {"type": "string"},
        },
        "required": ["pick", "why", "angle", "question"],
    }
    choice = json.loads(ask(notes, PICK.format(stories=format_stories(stories)), schema))
    story = next(s for s in stories if s["id"] == choice["pick"])
    first = ask(notes, DRAFT.format(**story, angle=choice["angle"], question=choice["question"])).strip()
    stopped = claim_check.scan(first)
    final, left = first, stopped
    if stopped:
        final = ask(notes, FIX.format(problems=problems(stopped), post=first)).strip()
        left = claim_check.scan(final)
    return {"swept": data["swept"], "seen": len(data["signals"]), "stories": stories, "story": story,
            "choice": choice, "first": first, "stopped": stopped, "final": final, "left": left}


def quote(text: str) -> str:
    return "\n".join(("> " + line).rstrip() for line in text.splitlines())


def render(r: dict, model: str) -> str:
    s, c = r["story"], r["choice"]
    also = f" Also covered by {', '.join(s['also_covered_by'])}." if s.get("also_covered_by") else ""
    lines = [
        f"# Draft for {r['swept']}",
        "",
        "**Not approved. Nobody has read this yet.** A program wrote it from one headline and",
        "one summary. It can be wrong, and it is never published from here.",
        "",
        "## 1. The story it picked",
        "",
        f"**[{s['title']}]({s['url']})**, {s['source']}. {r['seen']} stories in the sweep, "
        f"{len(r['stories'])} on the shortlist.{also}",
        "",
        f"- Why a fleet manager would care: {c['why']}",
        f"- The point to make: {c['angle']}",
        "",
        "## 2. What the gate stopped",
        "",
    ]
    if r["stopped"]:
        lines += [f"- `{f['token']}`: {f['why']}" for f in r["stopped"]]
        lines += ["", "<details><summary>The first draft, before those were cut</summary>", "",
                  quote(r["first"]), "", "</details>"]
    else:
        lines.append("Nothing. That only means it saw no unsourced number, vague claim or banned phrase.")
    lines += ["", "## 3. The draft", "", quote(r["final"]), ""]
    if r["left"]:
        lines += ["**Still blocked.** The rewrite kept these, so it can't be used as it is:", ""]
        lines += [f"- `{f['token']}`: {f['why']}" for f in r["left"]] + [""]
    lines += [
        "## 4. Before anyone uses it",
        "",
        "- [ ] Is this the right story? The rest of the shortlist is below.",
        "- [ ] Open the original source, not the article about it. Is every sentence true?",
        "- [ ] Rewrite it in your own words.",
        "- [ ] Save it in `outputs/` with its claims and sources, and let the gate check it again.",
        "",
        "## The shortlist",
        "",
    ]
    lines += [f"- {x['sweep_score']}/12 [{x['title']}]({x['url']}), {x['source']}" for x in r["stories"]]
    lines += ["", f"Written by `tools/draft.py` with {model}, running on the build machine.", ""]
    return "\n".join(lines)


class LocalModel:
    """An open-source model running on this computer, through tools/model/ask.mjs."""

    def __init__(self, path: str):
        self.proc = subprocess.Popen(
            ["node", os.path.join(HERE, "model", "ask.mjs"), os.path.abspath(path)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")

    def __call__(self, system: str, user: str, schema: dict | None = None) -> str:
        self.proc.stdin.write(json.dumps({"system": system, "user": user, "schema": schema}) + "\n")
        self.proc.stdin.flush()
        answer = self.proc.stdout.readline()
        if not answer:
            raise RuntimeError("the model stopped without answering")
        return json.loads(answer)["text"]

    def close(self) -> None:
        self.proc.stdin.close()
        self.proc.stdout.close()
        self.proc.wait(timeout=60)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="path to a .gguf model file")
    ap.add_argument("--sweep", default=os.path.join(ROOT, "digests", "latest.json"))
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "drafts"))
    args = ap.parse_args()

    with open(args.sweep, encoding="utf-8") as fh:
        data = json.load(fh)
    if not shortlist(data["signals"]):
        print("no stories this week, so no draft")
        return 0
    model = LocalModel(args.model)
    try:
        result = run(model, data, memory_notes())
    finally:
        model.close()
    os.makedirs(args.out_dir, exist_ok=True)
    path = os.path.join(args.out_dir, f"{data['swept']}.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(render(result, os.path.basename(args.model)))
    print(f"wrote {path}: gate stopped {len(result['stopped'])}, still blocked {len(result['left'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
