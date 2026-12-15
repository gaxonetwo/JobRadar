# JobRadar baseline audit for AI product internships

Baseline: upstream `ThePlator/JobRadar` commit `6009d67425b71e2fecfd459fccdeff46447ab5ee`.
Local development branch: `feat/ai-product-radar`.

## What already exists

- Company board readers: Greenhouse, Lever, Ashby, SmartRecruiters, Workday, Oracle.
- `BoardWatcher` and `FreehireWatcher` submit `IncomingMessage` into the existing durable ingest queue.
- `Job`, `FeedBoard`, `MatchResult`, and `Alert` already cover canonical jobs, board state, scoring, and one alert per job.
- Today, All jobs, Applications, and email alerts are already present. The application board should be reused.
- `jobradar boards add/remove` changes YAML configuration. Live SQLite subscriptions and Dashboard edits are not yet present.

## Gaps for the proposed product

1. Board and freehire prefilters in `sources/boards/filters.py` assume India and software roles. Chinese AI product internships are discarded before extraction and matching.
2. Enterprise ATS boards accept a company board identifier, not an arbitrary keyword query. A registry must expose this capability accurately. A keyword search plan cannot call a board reader as though it were a general search engine.
3. Current sources are not proven to cover Chinese AI product internships. A real source check is required before claims about recall or freshness.
4. The source company list was loaded at process start from YAML. The extension now merges SQLite company subscriptions at each board tick; keyword subscriptions remain to be built.
5. The existing profile and matching criteria target an India-based software applicant. AI product internship criteria need their own profile and evaluation examples.

## Simplification

Keep the existing queue, ingest, jobs, matching provider, alert idempotency, and application board. Implement the smallest end-to-end internship search and notification path first. Add LangGraph only for bounded source/keyword replanning, with a fixed-workflow baseline and trace to measure whether it improves useful job discovery.

## Baseline verification

- First `uv run pytest -q`: collection stopped because the optional `web` dependencies were not installed.
- Correct command: `uv run --extra web pytest -q` using a local `UV_CACHE_DIR`: **750 passed, 9 failed** on Windows in 261.85 seconds. Failures are unrelated to the new filter: GBK default text encoding (six tests), POSIX permission assertion on Windows (one test), and local LaTeX compilation timing out (two tests). These occurred before feature changes.
- After setting `PYTHONUTF8=1` and excluding the three known Windows permission/LaTeX cases, the feature branch ran **765 passed, 3 deselected**. The board and freehire subset ran **84 passed**. This is a comparison against the recorded baseline, not a claim that the three excluded cases work.
