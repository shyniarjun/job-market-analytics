# Learning Log

## Day 1 — 06/12/2026
- Got Reed API key, stored safely in .env
- First commit and push to GitHub
- Wrote config.py and extract.py
- Learned: APIs, .gitignore, git add/commit/push, branches, uv, functions, paging

## Day 2 — 07/12/2026
- Ran extract: ___ jobs saved into ___ files
- Wrote load.py: loads JSON into DuckDB table ___
- Found duplicates: ___ rows but only ___ unique jobs, because ___
- Learned: git add vs commit vs push, data vs metadata, SQL COUNT DISTINCT
- Mistake I made: ___ (e.g. wrong folder, forgot to commit)
## Day 3 — 08/12/2026
- Checked dbt connects to DuckDB with `dbt debug`
- Declared a dbt source: ___ (which table?)
- Wrote first dbt model `stg_reed__jobs.sql`: it ___
- Fixed dates from text (DD/MM/YYYY) to real dates using ___
- Fixed £0 salaries using ___ → now ___ of 900 jobs have a salary
- Defined business goal: 1. ___ 2. ___ 3. ___
- Learned: source, model, CTE, view vs table, Jinja {{ }}, nullif, COUNT vs COUNT(column)
- Mistake I made: ___ (hint: model file in the wrong folder → went to `main` schema)
- Question I still have: ___
## Day 4 — 09/12/2026
- Investigated low salaries with `WHERE salary_min < 1000`
- Found two hidden types: ___ rates (£25–50) and ___ rates (£175–800)
- Added `salary_period` column using CASE WHEN: not_stated / hourly / daily / annual
- Converted to yearly: hourly × ___, daily × ___
- Insight: contract roles ≈ £___k/yr vs permanent ≈ £___k/yr
- Learned: CASE WHEN (first match wins, narrowest first), `is null` not `= null`, GROUP BY, chaining CTEs
- Problem I hit: Windows blocked dbt.exe → fixed by running dbt through ___
- Question I still have: ___

## Day 5 — 11/12/2026
- Looked at duplicates: same job_id appeared on page ___ and page ___
- Cause: ___ (hint: results shifted between page calls)
- Created new layer `intermediate` with `int_reed__jobs.sql`
- Removed duplicates using row_number() + qualify → ___ rows became ___
- Wrote first dbt tests in a .yml file: ___ and ___ → both PASS
- Learned: ref vs source, intermediate layer, generic (.yml) vs singular (.sql) tests, git colours (green U = new, yellow M = modified)
- Question I still have: ___