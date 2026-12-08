# Job Market Analytics — Project Plan

An AI-driven, end-to-end data engineering project on live UK job ads.

**Stack:** Python · Reed API · DuckDB · dbt Core · LLM (AI) · GitHub Actions · Azure (later)

## Business goal

Help job seekers moving into UK data roles understand the market.

1. **Pay** — What do data analyst, engineer and scientist roles pay, and how does seniority change it?
2. **Skills** — Which skills are most in demand, and which are linked to higher pay?
3. **Employers** — Who hires the most, and how many ads come from agencies vs direct employers?

## Architecture

    Reed API ──► extract.py ──► data/raw/reed/date=YYYY-MM-DD/*.json
                                        │
                              load.py ──► DuckDB raw.reed_jobs
                                        │
                      dbt: staging ──► intermediate ──► marts
                                        │
                         AI: skills + seniority from descriptions
                                        │
                              dashboard · dbt docs

## Design principles

- **Raw is immutable** — API replies saved as received, one folder per day.
- **Load, don't transform** — all cleaning happens in dbt.
- **Idempotent** — re-running any step gives the same result.
- **Secrets never in git** — key lives in `.env`.

## Phases

### Phase 1 — Foundations
- [x] Project setup (uv, dbt-duckdb), first push to GitHub
- [x] Reed API key in `.env`
- [x] extract.py — paging, date-partitioned raw JSON
- [x] load.py — raw JSON into DuckDB `raw.reed_jobs`
- [x] dbt source + first staging model `stg_reed__jobs`

### Phase 2 — Modelling
- [ ] Fix £0 salaries → null
- [ ] Remove duplicate jobs (900 rows → 660 unique)
- [ ] Add `role` and `seniority` columns
- [ ] Flag recruitment agencies
- [ ] Marts: pay by role/seniority, top employers

### Phase 3 — Quality
- [ ] dbt tests: unique, not_null, accepted_values
- [ ] Freshness check

### Phase 4 — AI 🤖
- [ ] LLM extracts skills from job descriptions
- [ ] Mart: top skills and skills vs pay
- [ ] (Stretch) "Ask the job market" RAG assistant

### Phase 5 — Automation
- [ ] GitHub Actions: daily extract → load → dbt build

### Phase 6 — Presentation
- [ ] Dashboard
- [ ] dbt docs with lineage graph
- [ ] README with screenshots

### Phase 7 — Azure ☁️
- [ ] Raw files to ADLS, dbt on Databricks/Snowflake, Data Factory scheduling