# Job Market Analytics

An end-to-end data engineering pipeline on live UK job postings.

**Adzuna API → Python → DuckDB → dbt → GitHub Actions**

It collects data-role job postings every day and builds a tested warehouse
to answer questions such as what data roles pay, which skills are in
demand, and how long postings stay open.

> 🚧 Work in progress. See [docs/PLAN.md](docs/PLAN.md) for the roadmap.

## Architecture

```
Adzuna API ──► extract ──► data/raw/adzuna/date=YYYY-MM-DD/*.json   (immutable raw files)
                                    │
                                    ▼
                          load ──► DuckDB raw.adzuna_jobs            (JSON kept as-is)
                                    │
                                    ▼
                dbt: staging ──► intermediate ──► marts               (cleaned, tested)
```

## Project layout

```
src/job_market_analytics/
    config.py      search terms, limits, paths
    extract.py     Adzuna API -> raw JSON files
    load.py        raw JSON files -> DuckDB raw schema
transform/         dbt project (staging, intermediate, marts)
tests/             pytest unit tests and a sample API response
docs/PLAN.md       roadmap
```

## Getting started

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

1. **Install dependencies**

   ```bash
   uv sync
   ```

2. **Add your Adzuna keys.** Sign up free at
   [developer.adzuna.com](https://developer.adzuna.com/), then:

   ```bash
   cp .env.example .env    # then fill in ADZUNA_APP_ID and ADZUNA_APP_KEY
   ```

3. **Run the pipeline**

   ```bash
   uv run extract                                     # API -> data/raw/
   uv run load                                        # data/raw/ -> data/warehouse.duckdb
   cd transform && uv run dbt build --profiles-dir .  # models + tests
   ```

4. **Run the unit tests**

   ```bash
   uv run pytest
   ```

## Design choices

- **Raw is immutable.** Every API response is saved exactly as received, so
  any downstream bug can be fixed and replayed.
- **Load, don't transform.** Each job's JSON is stored whole; all parsing
  and cleaning happens in dbt, where it is versioned and tested.
- **Idempotent steps.** Re-running extract, load or dbt gives the same result.
- **Within free API limits.** Calls are throttled and capped per run.
- **No secrets in git.** Keys live in `.env` locally and in GitHub secrets in CI.
