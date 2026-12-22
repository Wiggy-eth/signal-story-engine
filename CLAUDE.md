# signal-story-engine

An independent concept: an AI content operation, with ZenduIT as the worked example. It stands alone, so no links
to or branding from anyone's portfolio. README.md says what each
part does and SYSTEM.md how they fit. The repo is public and GitHub Pages serves `main` from the root, so anything
merged to `main` is published.

## Where things go

- `memory/`: the standing facts the routines read (brand voice, claim rules, ICP, proof library, no-go list).
- `routines/`: the seven routine prompts, numbered in the order they run.
- `outputs/`: finished assets. Every number in them must pass the claim gate.
- `digests/` and `drafts/`: written only by the Monday signal sweep workflow. Don't edit by hand.
- `gate/`: the claim gate's rules, shared by `tools/claim_check.py` and the page. After editing `rules.json`, run
  `node gate/sync.js`.
- `index.html`: the short page, in plain words for people who don't code. `full-system.html`: the long version.
  `skin.css`: the shared look for the long version and `alerts/`.
- `measurement/`: the 60-day plan and tracking schema.
- `alerts/`: the alert triage tool (served on Pages). `tools/`: the sweep and the claim gate, with their tests.
- `OPEN-QUESTIONS.md`: company facts that public sources can't confirm. Add to it instead of guessing.

## Tests

GitHub Actions runs these on every push and pull request (`.github/workflows/tests.yml`). Run them before pushing:

```bash
(cd tools/tests && python3 -W error::ResourceWarning -m unittest discover -s . -p "test_*.py")
node gate/gate.test.js
node alerts/triage.test.js
python3 tools/claim_check.py --allow-blocked
```

## Rules

- No figure is attributed to ZenduIT, GoFleet or their customers. Public sources only, cited; see `memory/claim-rules.md`.
- Never soften a claim or delete a BLOCKED asset to get the claim gate green.
- zenduit.com is blocked by the cloud sandbox's network; check the company through web search.
