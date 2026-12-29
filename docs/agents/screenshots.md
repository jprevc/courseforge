# Screenshots and the demo app

Everything here runs on synthetic demo courses from `scripts/demo_data.py`, never real data, and never calls the LLM. The pages are public, so no login is needed.

- **Demo data:** three courses ("Intro to Astronomy", "Basics of Sourdough", "Chess Openings"), each with one multiple-choice exercise and one flashcard.
- **Adapter:** `.factory/shots.toml` names the serve command (`scripts/demo-server {port} {db}`, a sqlite database at the throwaway path, set through `SQLITE_PATH`) and the pages: `home`, `browse`, `course`, `flashcards`.
- **Tool:** `scripts/compare` and `scripts/publish-shots` are shims for `factory-shots` in the Forgejo software-factory repo's `tools/`, run from `/opt/forgejo-factory/tools` on Bosgame. On the desktop, set `FACTORY_TOOLS` to the `tools/` directory of your own software-factory checkout. They need `uv`, and a Chromium for the shots.

## Run the app

`scripts/demo-server <port> <db>` with `run_in_background`, e.g. `scripts/demo-server 8001 /tmp/demo.sqlite3`. It migrates and seeds the database, then serves the app.

## Before/after for a PR

1. Once the review fixes are committed: `scripts/compare <n> <scratchpad>/shots [page...] [--state <script>]`. It runs this worktree and `origin/main` side by side and shoots each page into `before/` and `after/`, with side-by-side sheets in `cmp/`. Add a page to `.factory/shots.toml` when a page it doesn't cover changes.
2. Read `cmp/<shot>.png` for the shots that show the change.
3. Publish: `scripts/publish-shots <scratchpad>/shots <n> <shot>...` prints a Before/After Markdown table, one row per shot, linking the Forgejo raw URLs on this repo's `shots/<n>` branch. Push the shots to the orphan branch `shots/<n>` from a temporary worktree (never the PR branch, never a force-push), as in [publish and the shots branch](https://bosgame.tail5f8724.ts.net:9443/jprevc/software-factory/src/branch/main/docs/agents/factory-shots.md#publish-and-the-shots-branch). Put the rows that show the change in the PR's Evidence.

After a late fix, rerun `scripts/compare`, then commit the new shots on top of `origin/shots/<n>` and push again (never force-push). `publish-shots` pushes nothing, so the PR's images stay stale until that push.
