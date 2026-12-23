# CourseForge

## Agent skills

### Issue tracker

Issues and PRs live in the private Forgejo project jprevc/courseforge, used through the `fj` CLI. See `docs/agents/issue-tracker.md`.

### Triage labels

Uses the five triage labels: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. Only `ready-for-agent` starts a run. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one root `GLOSSARY.md` plus `docs/adr/`, both created when first needed. See `docs/agents/domain.md`.

### Coding standards

See `CODING_STANDARDS.md`: the rules a review checks a diff against.

### Screenshots

UI changes carry before/after shots from `scripts/compare`. See `docs/agents/screenshots.md`.

### Checks

The checks CI runs (`.github/workflows/ci.yml`): `uv run ruff check . && uv run black --check . && uv run mypy . && uv run pytest`. While iterating, run one app's tests: `uv run pytest <app>/tests.py`. Without `OPENAI_API_KEY` the one agent-building test is skipped; no test calls the LLM.
