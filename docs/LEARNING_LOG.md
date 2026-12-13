## Day 2 — 07/12/2026
- Ran extract: 900 jobs saved into 9 files (3 search terms × 3 pages × 100 jobs)
- Files saved in data/raw/reed/date=2026-12-07/ (one folder per day = partitioning)
- Wrote load.py: loads JSON into DuckDB table raw.reed_jobs
- Each row = one job: job_id, search_term, extracted_at, source_file, payload (full JSON)
- Found duplicates: 900 rows but only 660 unique jobs, because the same job appeared more than once
- Learned: git add (pick files) vs commit (save snapshot) vs push (upload), data vs metadata, SQL COUNT DISTINCT
- Mistake I made: ran git status in the wrong folder (old workforce-analytics project); forgot to commit before pushing

## Day 3 — 08/12/2026
- Checked dbt connects to DuckDB with `dbt debug` → All checks passed
- Declared a dbt source: raw.reed_jobs (in _reed_sources.yml)
- Wrote first dbt model `stg_reed__jobs.sql`: it pulls fields out of the JSON into clean columns (title, employer, location, salary, dates)
- Fixed dates from text (DD/MM/YYYY) to real dates using strptime(..., '%d/%m/%Y')
- Fixed £0 salaries using nullif(..., 0) → now 777 of 900 jobs have a salary
- Defined business goal: 1. Pay 2. Skills 3. Employers
- Learned: source, model, CTE, view vs table, Jinja {{ }}, nullif, COUNT(*) vs COUNT(column)
- Mistake I made: model file was in the wrong folder → it went to the `main` schema instead of `staging`
- Question I still have: (add your own)

## Day 4 — 09/12/2026
- Investigated low salaries with `WHERE salary_min < 1000`
- Found two hidden types: hourly rates (£25–50) and daily rates (£175–800)
- Added `salary_period` column using CASE WHEN: not_stated / hourly / daily / annual
- Converted to yearly: hourly × 1,950 (37.5 hrs × 52 weeks), daily × 220 (working days)
- Insight: contract roles ≈ £102k/yr vs permanent ≈ £39k/yr (but contractors get no holiday/pension)
- Learned: CASE WHEN (first match wins, narrowest first), `is null` not `= null`, GROUP BY, chaining CTEs
- Problem I hit: Windows blocked dbt.exe → fixed by running dbt through Python: uv run python -c "from dbt.cli.main import cli; cli()"
- Question I still have: (add your own)

## Day 5 — 11/12/2026
- Looked at duplicates: same job_id appeared on page 2 and page 3 of the same search
- Cause: results shifted between page calls (new jobs posted while paging); also 127 jobs found by two different searches
- Created new layer `intermediate` with `int_reed__jobs.sql`
- Removed duplicates using row_number() + qualify → 900 rows became 660
- Wrote first dbt tests in a .yml file: unique and not_null on job_id → both PASS
- Learned: ref (my models) vs source (raw tables), intermediate layer, generic (.yml) vs singular (.sql) tests, git colours (green U = new, yellow M = modified)
- Question I still have: (add your own)