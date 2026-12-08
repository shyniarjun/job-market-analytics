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