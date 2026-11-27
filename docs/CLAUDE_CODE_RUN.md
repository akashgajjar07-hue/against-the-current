# Against the Current — complete run: Mac setup → GitHub Pages

## Part 1 — Terminal (once, about 10 minutes)
```bash
# 1. Tools (Homebrew: https://brew.sh)
brew install git gh uv node
gh auth login                      # GitHub.com → HTTPS → login with browser (account: akashgajjar07-hue)
npm install -g @anthropic-ai/claude-code   # if Claude Code isn't installed yet

# 2. Project folder (replace the path with wherever you downloaded the zip)
mkdir -p ~/Projects && cd ~/Projects
unzip ~/Downloads/against-the-current.zip
cd against-the-current

# 3. Start Claude Code in the project
claude
```
Then paste the whole prompt from Part 2 into Claude Code.

## Part 2 — Paste into Claude Code

```text
You are finishing, verifying and deploying the portfolio project "Against the Current" in the current directory (repo root). Read CLAUDE.md, README.md, docs/CONTRACTS.md, docs/design-system.md, engine/RESULTS.md and protocol/ first. CLAUDE.md rules are binding. Work autonomously through the phases below, in order. Each GATE is a hard stop: if a gate fails, stop, print a short report (what failed, the evidence, what you need from me) and wait. Do not skip ahead. Use at most 4 threads (16 GB fanless MacBook Air). Use a TodoWrite list to show progress.

PHASE 0 — Environment and reproduction
1. Check the tools: git, gh (gh auth status must show akashgajjar07-hue), uv, node. Install anything missing with Homebrew only after telling me.
2. `uv sync --all-extras` (regenerate uv.lock only if it fails on macOS arm64, and say so). `uv run playwright install chromium`.
3. `uv run pytest tests --ignore=tests/e2e`. Everything must pass.
4. Reproduction check: `uv run pytest tests/test_engine.py -q`, then confirm in its output or by a direct call that P5 Case A mean = 79,654 (±1) on evaluation seed 2026, P0 deterministic = 202,220, P4 deterministic = 50,644, and that `shasum -a 256 protocol/experiment_protocol_v2.yaml` equals protocol/PROTOCOL_SHA256.txt.
GATE 0: all tests pass and all four reproduction values match exactly.

PHASE 1 — Real maritime data (IMF PortWatch)
5. `uv run python -m pipeline.run --fetch`. It fetches the Daily_Chokepoints_Data and Daily_Ports_Data FeatureServers since 2019-01-01, validates them (schema, duplicates, coverage, golden checks) and builds site/data/signal/*.json, geo and evidence.
6. Read the PortWatch terms at https://portwatch.imf.org (use WebFetch) and record attribution or redistribution conditions in data/snapshots/<snapshot>/manifest.json and README.md.
7. Print freshness (latest observation date per series) and the detection episodes. If the latest observation is within 14 days of today, remove any remaining "~7-week lag" claims from site copy and docs (research/ is an archive, so leave it unchanged).
GATE 1: validation exits 0, all golden checks pass, and meta.status is "OK" in site/data/signal/chokepoints_daily.json and ports_daily.json. If a golden check fails, do not edit constants; stop and show me the mismatching values.

PHASE 2 — Product completeness and quality
8. If site/index.html is missing or incomplete, build the site exactly to docs/SITE_SPEC.md using the existing assets (illustrations in site/assets/img/, tokens/base CSS, fonts) and the JSON in site/data/. If deliverables/ is incomplete, build it to docs/DELIVERABLES_SPEC.md. Never hard-code a model or data number in HTML or JS that isn't read from site/data JSON.
9. `make deliverables`. The Excel checks must evaluate to 202,220 and 50,644.
10. Serve site/ locally (`cd site && python3 -m http.server 8000`) and run `uv run pytest tests/e2e`: no console errors, all five chapters render, Refusal Frontier shows both models and both cases, the acceptance matrix shows FAIL, and an axe-core scan finds no serious or critical issues. At 390×844 there is no horizontal overflow.
11. Screenshot every chapter at 1440px and 390px into design/screens/ and look at each one. Fix layout bugs, overlapping labels, empty charts, contrast problems and anything that doesn't look like a premium editorial publication. Repeat until clean.
12. Data honesty audit: pick 5 numbers shown on the live local page (2 PortWatch values, 3 model values) and trace each back to its source file and line. Print the trace table.
GATE 2: all tests pass, the audit traces all 5 numbers, and the screenshots are reviewed with no remaining defects.

PHASE 3 — Optional: AI explanation evaluation (skip if ANTHROPIC_API_KEY is not set)
13. If ANTHROPIC_API_KEY is set: run the small explanation-only experiment from research/report/research-report.md §15 and review-response.md (template vs grounded LLM, ~20 scenarios, evidence JSON only, schema-validated, field citations, abstention cases). Run it OFFLINE and write site/data/ai/evaluation.json with provenance hashes. Never put a key in the repo or the site. If the key isn't set, leave the "not yet run" state and move on.

PHASE 4 — GitHub and deployment
14. `git status`; make sure .venv, caches and secrets are ignored. Commit in logical commits (snapshot data, site, deliverables, fixes), keeping the existing protocol commits as history. Messages should be plain and factual.
15. Create the public repo if it doesn't exist: `gh repo create akashgajjar07-hue/against-the-current --public --source . --remote origin --description "When trade routes break, supply chains must adapt — maritime disruption decision support for a fictional UAE importer (real PortWatch data, simulated decisions)"` and `git push -u origin main` (rename the branch to main if needed).
16. Enable Pages from GitHub Actions: `gh api -X POST repos/akashgajjar07-hue/against-the-current/pages -f build_type=workflow` (if it already exists, use PUT with the same field). Add repo topics: supply-chain, logistics, maritime, operations-research, uae, data-visualization.
17. Watch the CI and "Deploy site to GitHub Pages" workflows (`gh run watch`). Fix any failure without breaking CLAUDE.md rules.
18. Verify the live site at https://akashgajjar07-hue.github.io/against-the-current/ : HTTP 200, title correct, fonts and illustrations load (no 404s; check with Playwright against the live URL), deep link #03 works, and the PortWatch charts show real data.
GATE 4 (final): print the live URL, the repo URL, the latest CI status, the reproduction values, PortWatch freshness, and any open limitations (practitioner validation still pending; Power BI needs Windows; AI evaluation status). Then stop. Do not post anything to LinkedIn.
```

## Part 3 — After it's live (you, not Claude)
- Fill in `deliverables/docs/contributions.md` yourself. Interviewers will ask what *you* decided.
- Send `deliverables/docs/practitioner-outreach.md` to 3–5 UAE freight or import-planning professionals.
- Work through `deliverables/docs/interview-guide.md` until you can redo every calculation by hand.
