# CLAUDE.md — rules for any Claude Code session in this repo

Project: *Against the Current* (Akash Gajjar, portfolio project 04). Read `README.md`, `docs/CONTRACTS.md`, `docs/design-system.md`, `engine/RESULTS.md` before changing anything.

Non-negotiable:
1. **Correct data or no data.** Never invent, interpolate, zero-fill or hand-type observation values. If PortWatch can't be fetched or fails validation, the site shows NO DATA, and you stop and report.
2. **Provenance labels** (REAL / DERIVED / ASSUMED / SIMULATED) stay on every shown value. The importer is fictional; never imply it is real or that results are savings.
3. **Never edit `protocol/experiment_protocol_v2.yaml`**, and never change acceptance criteria, seeds or thresholds after seeing results. Declare any deviation in `protocol/DEVIATIONS.md`.
4. Golden-check failures in `pipeline/validate.py` mean **stop and ask the human**. Do not "fix" them by editing the constants.
5. No secrets in the repo or the site. No API keys in frontend code. Do not publish to LinkedIn.
6. Keep the Port Signal identity (tokens.css). No dark dashboards, no rounded cards, no gradients; no world-map arcs or radar pulse (previous project).
7. Machine: MacBook Air M4, 16 GB, fanless. Use at most 4 threads/workers; don't start heavy runs in parallel.
8. Stop conditions in the run prompt are hard stops: report and wait for the human.
