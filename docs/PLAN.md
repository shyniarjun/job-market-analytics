# Job Market Analytics — Project Plan

An end-to-end data engineering project on live UK job postings.

**Stack:** Python · Adzuna API · DuckDB · dbt Core · GitHub Actions · Streamlit (later)

## Goal

Collect job postings every day, build a clean warehouse from them, and
answer questions such as:

- What do data roles pay, by role and location?
- Which skills are most in demand, and how is that changing?
- Which companies hire the most?
- How long do postings stay open?

## Architecture

```
Adzuna API ──► extract.py ──► data/raw/adzuna/date=YYYY-MM-DD/*.json
                                        │
                                        ▼
                               load.py ──► DuckDB  raw.adzuna_jobs
                                        │
                                        ▼
                         dbt:  staging ──► intermediate ──► marts
                                        │
                                        ▼
                           dashboard (Streamlit) · dbt docs
```

Everything runs daily on a GitHub Actions schedule.

## Design principles

- **Raw is immutable.** API responses are saved exactly as received, one
  file per request, partitioned by extraction date. Any bug downstream can
  be fixed and replayed from raw.
- **Load, don't transform.** The loader stores each job's JSON as-is.
  All cleaning happens in dbt, where it is versioned and tested.
- **Idempotent.** Re-running any step gives the same result.
- **Secrets never in git.** API keys live in `.env` locally and in GitHub
  Actions secrets in CI.
- **Stay inside the free API limits.** Adzuna's free tier allows roughly
  25 calls a minute and 250 a day. The extract is throttled and capped.

## Phases

### Phase 1 — Foundations ✅ started
- [x] Project scaffold (uv, dbt-duckdb, pytest)
- [x] Adzuna extract script with throttling, retries and key redaction
- [x] Raw loader into DuckDB
- [x] dbt project with source and first staging model
- [ ] Sign up for Adzuna, add keys to `.env`, run the first real extract

### Phase 2 — Modelling
- [ ] `stg_adzuna__jobs`: types, dates, salary to annual, dedupe across days
- [ ] `int_jobs__daily_snapshots`: first seen / last seen per job
- [ ] `int_jobs__skills`: extract skills from title and description
- [ ] `dim_company`, `dim_location`, `dim_date`, `dim_skill`
- [ ] `fct_job_postings`, `fct_job_skills`
- [ ] Marts: salary by role and region, top skills over time, time-to-close

### Phase 3 — Quality
- [ ] dbt tests: unique, not_null, accepted_values, relationships
- [ ] Source freshness check (fails if no new data)
- [ ] Python unit tests for extract and load

### Phase 4 — Automation
- [ ] GitHub Actions: daily schedule → extract → load → `dbt build`
- [ ] Persist the DuckDB file between runs (artifact or MotherDuck)
- [ ] CI on pull requests: run dbt against sample data

### Phase 5 — Presentation
- [ ] Streamlit dashboard
- [ ] dbt docs with lineage graph
- [ ] README with architecture diagram and screenshots

## Search scope

Defined in `src/job_market_analytics/config.py`. Starts with UK data roles:
data engineer, data analyst, analytics engineer, data scientist.
