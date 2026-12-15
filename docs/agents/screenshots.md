# Screenshots and the demo app

Everything here runs on synthetic demo courses from `scripts/demo_data.py`, never real data, and never calls the LLM. The pages are public, so no login is needed.

- **Demo data:** three courses ("Intro to Astronomy", "Basics of Sourdough", "Chess Openings"), each with one multiple-choice exercise and one flashcard.
- **Adapter:** `.factory/shots.toml` names the serve command (`scripts/demo-server {port} {db}`, a sqlite database at the throwaway path, set through `SQLITE_PATH`) and the pages: `home`, `browse`, `course`, `flashcards`.
- **Tool:** `scripts/compare` and `scripts/publish-shots` are shims for `factory-shots` from jprevc/software-factory (`tools/`); they need `uv`, and a Chromium for the shots.

## Run the app

`scripts/demo-server <port> <db>` with `run_in_background`, e.g. `scripts/demo-server 8001 /tmp/demo.sqlite3`. It migrates and seeds the database, then serves the app.

## Before/after for a PR

1. Once the review fixes are committed: `scripts/compare <n> <scratchpad>/shots [page...] [--state <script>]`. It runs this worktree and `origin/main` side by side and shoots each page into `before/` and `after/`, with side-by-side sheets in `cmp/`. Add a page to `.factory/shots.toml` when a page it doesn't cover changes.
2. Read `cmp/<shot>.png` for the shots that show the change.
3. Publish: `scripts/publish-shots <scratchpad>/shots https://raw.githubusercontent.com/jprevc/courseforge/shots/<n> <shot>...` pushes the shots to the orphan branch `shots/<n>` in this repo (never the PR branch) and prints a Before/After Markdown table, one row per shot. Put the rows that show the change in the PR's Evidence.

Re-running either script replaces the shots, so redo both after a late fix.
