with real_jobs as (
    select *
    from {{ ref('int_reed__job_skills') }}
    where is_training_scheme = false
),

total as (
    select count(*) as total_jobs
    from {{ ref('int_reed__jobs') }}
    where is_training_scheme = false
),

with_mid as (
    select
        *,
        (salary_annual_min + coalesce(salary_annual_max, salary_annual_min)) / 2 as salary_mid
    from real_jobs
)

select
    skill,
    category,
    count(distinct job_id) as jobs,
    round(100.0 * count(distinct job_id) / max(total.total_jobs), 1) as pct_of_jobs,
    count(salary_mid) as jobs_with_salary,
    round(median(salary_mid)) as median_salary
from with_mid
cross join total
group by skill, category
order by jobs desc