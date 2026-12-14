# Handover

**Live:** https://akashgajjar07-hue.github.io/against-the-current/ (60-second summary at `/summary/`)

## Release: Maritime Modern, 14 December 2026
- Release commit: `8f8ccb8` on `main`.
- Rollback tag: `pre-maritime-release` (`a42853b`, the previous live version).
- Deploy: GitHub Actions "Deploy site to GitHub Pages", on every push to `main`, serving `site/`.
- Checked before release: end-to-end suite passed in Chromium and WebKit; protocol, model and signal files unchanged.

## Working rule
Every change is committed and pushed to `main`, which publishes it. No force-push.

## Run locally
`make serve`, then http://localhost:8000. Tests: `uv run python -m pytest tests` (add `tests/e2e --browser webkit` for WebKit).
