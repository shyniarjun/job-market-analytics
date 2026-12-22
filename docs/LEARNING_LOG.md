# Learning Log

## Day 1 — 06/12/2026
- Chose the project: live UK job ads → DuckDB → dbt, AI-driven, Azure later
- Adzuna needed a paid plan, so switched to the free Reed.co.uk API
- Got a Reed API key and stored it safely in `.env` (never committed)
- Learned `.env` vs `.env.example`: real key stays local, blank template goes to GitHub
- Created the GitHub repo and made the first commit and push
- Wrote `config.py` (settings) and `extract.py` (fetch pages from Reed, save raw JSON)
- Learned: APIs, endpoints, status codes (200 / 401), `.gitignore`, git add / commit / push, branches, remotes, uv, functions, paging

## Day 2 — 07/12/2026
- Ran extract: 900 jobs saved into 9 files (3 search terms × 3 pages × 100 jobs)
- Files saved in `data/raw/reed/date=2026-12-07/` (one folder per day = partitioning)
- Wrote `load.py`: loads JSON into DuckDB table `raw.reed_jobs`
- Each row = one job: job_id, search_term, extracted_at, source_file, payload (full JSON)
- Found duplicates: 900 rows but only 660 unique jobs, because the same job appeared more than once
- Learned: git add (pick files) vs commit (save snapshot) vs push (upload), data vs metadata, SQL COUNT DISTINCT
- Mistake: ran git status in the wrong folder (old workforce-analytics project); forgot to commit before pushing

## Day 3 — 08/12/2026
- Checked dbt connects to DuckDB with `dbt debug` → All checks passed
- Declared a dbt source: `raw.reed_jobs` (in `_reed_sources.yml`)
- Wrote first dbt model `stg_reed__jobs.sql`: pulls fields out of the JSON into clean columns (title, employer, location, salary, dates)
- Fixed dates from text (DD/MM/YYYY) to real dates using `strptime(..., '%d/%m/%Y')`
- Fixed £0 salaries using `nullif(..., 0)` → 777 of 900 jobs have a salary
- Defined the business goal: 1. Pay  2. Skills  3. Employers
- Rewrote `PLAN.md` for Reed with phases: Modelling, Quality, AI, Automation, Presentation, Azure
- Learned: source, model, CTE, view vs table, Jinja `{{ }}`, nullif, COUNT(*) vs COUNT(column)
- Mistake: model file was in the wrong folder → it went to the `main` schema instead of `staging`

## Day 4 — 09/12/2026
- Investigated low salaries with `WHERE salary_min < 1000`
- Found two hidden types: hourly rates (£25–50) and daily rates (£175–800)
- Added `salary_period` column using CASE WHEN: not_stated / hourly / daily / annual
- Converted to yearly: hourly × 1,950 (37.5 hrs × 52 weeks), daily × 220 (working days)
- Insight: contract roles ≈ £102k/yr vs permanent ≈ £39k/yr (contractors get no holiday/pension)
- Learned: CASE WHEN (first match wins, narrowest first), `is null` not `= null`, GROUP BY, chaining CTEs
- Problem: Windows Smart App Control blocked `dbt.exe` → ran dbt through Python instead

## Day 5 — 11/12/2026
- Looked at duplicates: same job_id appeared on page 2 and page 3 of the same search
- Cause: results shifted between page calls (new jobs posted while paging); also 127 jobs found by two different searches
- Created new layer `intermediate` with `int_reed__jobs.sql`
- Removed duplicates using `row_number()` + `qualify` → 900 rows became 660
- Wrote first dbt tests in a .yml file: unique and not_null on job_id → both PASS
- Learned: ref (my models) vs source (raw tables), intermediate layer, generic (.yml) vs singular (.sql) tests, git colours (green U = new, yellow M = modified)

## Day 6 — 11/12/2026
- Added `accepted_values` test on salary_period → only hourly / daily / annual / not_stated allowed
- Added `role` column using CASE WHEN + `ilike`: Data Analyst / Data Engineer / Data Scientist / Other
- "Other" was 332 jobs (half the data) → looked inside → mostly AI roles
- Decision: made **AI Engineer** its own role → "Other" dropped to 87
- Used regex word boundary `\b(ai|ml)\b` so "ai" doesn't match "trainee" or "maintenance"
- Required a technical word (engineer, developer...) so "AI Response Rater" stays Other
- Built a query tool: `scripts/query.py` runs any .sql file; `scripts/scratch.sql` is the notepad
- Learned: cleaning happens in rounds; technical cleaning (staging) vs business rules (intermediate)
- Mistakes: `cd ..` one folder too far; left `___` blanks in a query; PowerShell broke quotes in one-line Python

## Day 7 — 12/12/2026
- Added `seniority` column: Trainee / Junior / Senior / Lead / else Mid (chose Senior before Lead)
- Found 299 trainee ads → 297 came from 2 employers (ITOL Recruit, IT Career Switch)
- Read the ads: "no experience needed", "self-funded", "fees apply", "career programme" → paid training courses, not jobs
- Added `is_training_scheme` flag from phrases in the ads; first version missed 141, added more phrases → all flagged
- Flagging by evidence in the ad (not employer name) is fairer and catches new providers
- Built first mart `pay_by_role` (a table): median / average / lowest / highest pay per role and seniority
- Mid-level medians: Data Scientist £82.5k, AI Engineer £75k, Data Engineer £61k, Data Analyst £44k
- Learned: median vs average, grain, coalesce, view vs table, dbt tests before building on top
- Mistakes: forgot to save (● on tab); forgot to rebuild after editing; deleted the final `select`; appended to scratch.sql instead of replacing

## Day 8 — 13/12/2026
- Added tests on `role` and `seniority` → 8 tests passing
- Found the biggest "employer" was an agency (Harnham, 56 ads)
- Created a dbt seed `known_agencies.csv` (a hand-kept list loaded as a table)
- Added `is_agency` flag: in the seed list OR name contains recruit / resourcing / talent / staffing / appointments
- Learned `left join`: keeps every job, matches agency names where they exist
- Result: 62% of real job ads from direct employers, 38% from agencies (a minimum)
- Built second mart `top_employers`: ads, roles hiring for, median salary per employer
- Kept improving the seed: added Forward Role, SR2, Profile 29, Vermelo RPO, Michael Page Technology
- Built `scripts/run_dbt.py` so dbt runs from the project root → no more `cd`
- Lesson: never name a file the same as a library (`dbt.py` broke `import dbt`)

## Day 9 — 15/12/2026 (walkthrough day — no new code)
- Ran the whole pipeline myself, bottom to top, on fresh data
- Step 1 extract: 900 new jobs → 9 files in a new folder `date=2026-12-15` (7 Dec folder untouched)
- Step 2 load: rebuilt `raw.reed_jobs` from all 18 files → 1,800 rows
- Step 3 dbt build: PASS=13 (1 seed + 2 views + 8 tests + 2 tables); no dbt changes needed for new data
- Step 4 query: fresh answers from `pay_by_role`
- Data Engineer Mid: 42 → 57 jobs, median £61,250 → £67,500; other roles barely moved
- Most 15 Dec jobs were the same live jobs as 7 Dec → dedupe counted them once
- New to investigate: 6 Data Analyst "Trainee" jobs all at exactly £40,000 → possibly course ads with new wording
- Folder roles: `src` = pipeline code (moves data), `transform` = dbt (shapes data), `scripts` = helper tools for me, `data` = data (created by extract.py), `docs` = plan + log
- Who created what: uv made the skeleton (src, pyproject, .venv); dbt makes `logs` and `target` itself
- Idempotent = running once or many times gives the same result (load rebuilds → always 1,800, never duplicates)
- Date folders come from `save_raw()`: folder name built from today's date, `mkdir(parents=True, exist_ok=True)` creates it
- Seed = small hand-kept CSV that dbt loads as a table (like a lookup table)
- Plan to own the code: teach back one file per session; make small changes myself; write first from the AI phase

## Day 10 — 15/12/2026 (Phase 4 starts: Skills)
- Plan for Phase 4: Part A = keyword matching with a skills seed; Part B = AI (LLM) extraction; then compare A vs B
- LLM options for Part B (decision pending): Claude API (cheap, paid), Gemini (free tier), Ollama (free, runs locally)
- Created seed `skills.csv` with 22 skills: columns skill, category, pattern (regex)
- Added my own: Power Pivot, DAX, SSIS
- Regex reminders: `\b` = word boundary, `?` = optional character, `(a|b)` = either word
- Avoided a duplicate skill (Data Modelling already existed) → duplicates would double-count
- Built `int_reed__job_skills.sql`: joins jobs to skills ON a pattern match → one row per job per skill (new grain)
- `||` joins text together (title + description)
- First result looked wrong: top skill only in 23 jobs, SQL only in 13 → the description is only a ~450-char snippet, skills get cut off
- Lesson: a query can be correct but the INPUT data not good enough for the question
- Found Reed's second endpoint `/api/1.0/jobs/{jobId}` → full description (~2,300 chars, 5× longer)
- Bonus fields from details: salaryType, yearlyMinimumSalary/Maximum, contractType, fullTime/partTime
- Full description is HTML (`<p>`, `<strong>`, `&#163;` for £) → needs stripping in dbt staging
- Wrote `extract_details.py`: reads job IDs from DuckDB, skips jobs already fetched, saves one JSON per job in `data/raw/reed_details/`
- First run: 924 details fetched (~15 min); second run: 0 needed, finished in 1 second → incremental extraction
- Incremental = never re-fetch what you already have (saves API calls, time, money)
- Reused `get_api_key()` from extract.py by importing it (don't write code twice)
- `data/` is gitignored: big, rebuildable, belongs to Reed, would flood history → commit code, not data
- New raw folder sits beside the search folder; nothing replaced
- Next: load details into DuckDB (`raw.reed_job_details`), strip HTML in staging, match skills against full text

## Day 11 — 19/12/2026 (full descriptions → much better skills)
- Added `load_details(conn)` to `load.py`: one `load` command now fills BOTH raw tables
- `raw.reed_jobs` = 1,800 rows (search results, snippets, duplicates possible)
- `raw.reed_job_details` = 924 rows (one per job, unique by design, full description)
- `job_id` is the key that links the two tables
- Reed sends JSON; inside it the description field is HTML text (`<p>`, `<strong>`)
- Passing the open connection into a function (`load_details(conn)`) reuses it, no second connection
- Added `reed_job_details` to `_reed_sources.yml` so dbt knows the new raw table
- New staging model `stg_reed__job_details.sql`: salary_type, contract_type, full/part time, clean description
- Stripped HTML tags with `regexp_replace(text, '<[^>]+>', ' ', 'g')` — `'g'` = replace ALL matches
- Collapsed extra spaces with `'\s+'` → `' '` and `trim`
- Found leftover HTML codes (`&#43;` in "12+ months") → measured them with `regexp_extract_all` + `unnest` + `count`
- Only 3 codes existed: `&#43;` (+) 782, `&quot;` (") 204, `&gt;` (>) 5 → fixed with nested `replace`
- Re-ran the same query → empty result = proof the fix worked (measure → fix → re-measure)
- Updated `int_reed__job_skills.sql`: `left join` to details + `coalesce(full description, snippet)`
- `coalesce` = first non-null value; `left join` + `coalesce` = "enrich if available, fall back if not"
- Result: SQL 13 → 178 jobs, Python 10 → 212, Azure 14 → 126, Power BI 4 → 72, Databricks 7 → 50
- Same SQL, same seed — only better input data
- Market insight: Azure (126) is about 2× AWS (66); Databricks (50) is well ahead of Snowflake (11) → Azure + Databricks is the right path
- Regex bug: `\bstatistic\b` matched 0 (ads say statistics/statistical) → changed to `\bstatistic` → 36 jobs
- Same fix for `\bdata modelling\b` → `\bdata model` (catches modeling, models) → 49 → 64
- Rule: `\b` at the start = word must begin here (keep); `\b` at the end = word must stop here (drop it to allow -s, -al, -ing)
- A too-strict pattern returns 0 silently, with no error → always question odd results
- Power Pivot = 0 matches (believable: rare in ads)
- Next: skills mart (skills × pay), then Part B (AI extraction)

## Day 12 — 20/12/2026 (skills mart + catching new course ads)
- Built third mart `skills_pay.sql`: one row per skill → jobs, % of jobs, jobs with salary, median salary
- `cross join` with a 1-row table (`total`) attaches one number (total jobs) to every row → used for the percentage
- Inside `group by`, a single repeated value still needs an aggregate → `max(total.total_jobs)`
- `count(column)` counts only non-null values → jobs WITH a salary
- Reused the `salary_mid` formula from `pay_by_role` (same pattern)
- First result looked wrong: AWS £32,500 and Git £37,500 (paid less than Excel) → suspicious
- Cause: 38 ITOL Recruit course ads from the 15 Dec data were NOT flagged (new wording)
- Found the wording by reading their snippets: "Are you looking to benefit from a new career in…", "career changers"
- Two fix options: A = add phrases to the regex (catches new providers too); B = seed list of known training providers (catches any wording from them)
- Chose A: added `new career in|career changers` to `is_training_scheme`
- Checked for false positives: flagged employers = ITOL (430), IT Career Switch (109), Qualify Nation Recruitment (2) → Qualify Nation is a real "Traineeship, no experience needed" course → correct
- Phrases caught a course provider I'd never heard of → an employer list alone would have missed it
- After fix: AWS £32.5k → £71.5k, Git £37.5k → £60k, Python £60k → £70.75k, Azure £60k → £72.5k
- 38 fake ads distorted 4 skills → data quality must come before answers
- Clean answer — demand: Python 45%, SQL 45%, Azure 25%; Azure 94 jobs vs AWS 34 (about 3×)
- Clean answer — pay: ML £85k, Databricks £84k, GenAI £83k, dbt £75k, Azure £73k; Power BI £46k, Excel £42k
- Interview story: Power BI/Excel (~£45k) → Azure, Databricks, dbt (£73–84k) = the analyst-to-engineer pay jump, shown by my own pipeline
- Caveat: a skill's median also reflects which roles ask for it (ML pays well partly because Data Scientists use it) → split by role later
- Claude runs on my PC in the desktop app: it can read project files and run read-only checks, but can't see VS Code or my terminal
- Next: Part B — AI (LLM) skill extraction, then compare with keywords

## Day 13 — 21/12/2026 (Part B starts: first AI calls)
- Fixed a stray comma after a CTE in `stg_reed__job_details.sql` (a comma after `)` means "another CTE is coming")
- Kept `docs/PROJECT_STORY.md` private by adding it to `.gitignore` (the name shows on GitHub, the contents don't)
- Chose the Claude API with **Claude Haiku 5.5** (small and fast; about $0.20 for all 924 jobs vs about $8–10 with Opus 5.5)
- claude.ai (chat subscription) and the Claude API are SEPARATE: the API uses the Claude Console (platform.claude.com) with its own credits
- Bought $5 of credits (enough for a long time; credits expire after 1 year)
- Created an API key ("Somewhere else" option) → `ANTHROPIC_API_KEY` in `.env`, blank line in `.env.example`
- A key suits us because the code will later run on GitHub Actions (key goes in GitHub's secret store); the "CI pipeline" option (no stored secrets) is a possible Phase 5 upgrade
- `uv add anthropic` → installed the Claude Python library (anthropic 2.24.0)
- `anthropic.Anthropic()` finds `ANTHROPIC_API_KEY` by itself → no key in the code
- First test (`scripts/test_claude.py`): one description → Claude listed skills as free text
- Tokens = what you pay for (1 token ≈ ¾ of a word); output tokens include Claude's thinking
- Cost check: about $0.00024 per job → about $0.22 for 924 jobs
- `effort: "low"` = don't overthink simple tasks → faster and cheaper
- DuckDB 2.x removed `fetchone()` → use `.fetchall()[0]` (the error message itself said so: always read the last line of an error)
- Free text is bad for tables ("PowerBI" vs "Power BI") → used **structured outputs**
- Structured outputs: a Pydantic class (`class JobSkills(BaseModel): skills: list[str]`) is the "form"; `client.messages.parse(..., output_format=JobSkills)` makes Claude fill it in and checks it; `response.parsed_output.skills` is a real Python list
- Prompt asked for short, common names and no soft skills
- Test job 56212211 turned out to be a FDM Group "Returners Programme" ad (career break + training) → AI testing exposed a data-quality gap
- Measured: only 4 such ads, all FDM Group; FDM pays a salary (train-and-place), unlike ITOL (self-funded courses)
- Proposed decision: leave FDM as real jobs (too small to matter); knowing when a problem is too small to fix is a skill too
- Next: test Claude on 3 different real jobs, then build the pipeline for all jobs

## Day 14 — 22/12/2026 (Claude reads every real job)
- Why Claude, when keywords already work? Keywords can only find the 22 skills on my list; Claude finds skills I never thought of (BigQuery, Looker, R, Knowledge Graphs)
- Business question is still "which skills are in demand, and what do they pay?" — Claude widens the answer, it doesn't change the question
- SQL and Claude do different jobs: SQL removes course ads (a few repeated phrases), Claude lists skills (endless variety)
- Rule: use SQL where it works (free, fast, same answer every time); use AI only where SQL can't do the job
- Tested the prompt on 3 jobs (one per role, picked with `qualify row_number()`) before paying for all of them
- Prompt version 1 was too loose: listed Procurement, Project management, CIPD
- Prompt version 2 was too strict: lost Statistics and Dashboards from a Data Scientist ad that really asked for statistics
- Prompt version 3 says what I want AND what I don't want, with examples → good on all 3 jobs
- Prompt lesson: name the category, give examples in brackets, avoid "etc"
- Same trade-off as regex: too loose catches rubbish, too strict misses real matches
- Claude's answers vary slightly between runs (capitals, order, an extra item) → save each answer once and tidy names later in dbt
- `scripts/test_claude.py` = practice file, replaced often; `src/.../extract_skills.py` = the permanent pipeline step
- Built `extract_skills.py` with the same shape as `extract_details.py`: skip what's done, call the API, save one JSON per job
- Skipped course ads before calling Claude: 383 real jobs instead of 924 → less cost
- Trial of 10 jobs first (`MAX_AI_JOBS_PER_RUN = 10`), then raised to 1000
- Checked the extremes: 0 skills (a Product Manager ad) and 27 skills (an Infrastructure Engineer ad) → both reasonable
- Result: 383 of 383 jobs read, 3,943 skills, 1,299 different names (1,170 ignoring capitals), 17 jobs with none
- Second run: 0 jobs left to read → incremental works
- Left FDM Group's 4 returner ads in as real jobs (paid roles, too few to matter)
- Parked: any title containing "analyst" becomes Data Analyst (e.g. People Systems Analyst) → check the effect on Data Analyst pay
- Impact analysis: a change affects everything after it and nothing before it
- SQL and Python are the languages; they always need somewhere to run (my laptop now, a cloud platform in a company)
- Next: load Claude's skills into DuckDB, tidy the names in dbt, compare with keywords

## Commands cheat sheet (run everything from the project root)
| Task | Command |
|---|---|
| Fetch jobs | `uv run python -m job_market_analytics.extract` |
| Fetch full job details (incremental) | `uv run python -m job_market_analytics.extract_details` |
| Claude lists skills (incremental, run after dbt build) | `uv run python -m job_market_analytics.extract_skills` |
| Load to DuckDB | `uv run python -m job_market_analytics.load` |
| Build + test dbt | `uv run python scripts/run_dbt.py build` |
| Run a query | `uv run python scripts/query.py scripts/scratch.sql` |
| Save to GitHub | `git add .` → `git commit -m "..."` → `git push` |
