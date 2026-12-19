with jobs as (
    select
        j.job_id,
        j.role,
        j.seniority,
        j.is_training_scheme,
        j.salary_annual_min,
        j.salary_annual_max,
        j.job_title || ' ' || coalesce(d.description, j.description_snippet) as search_text
    from {{ ref('int_reed__jobs') }} as j
    left join {{ ref('stg_reed__job_details') }} as d
        on j.job_id = d.job_id
)

select
    jobs.job_id,
    jobs.role,
    jobs.seniority,
    jobs.is_training_scheme,
    jobs.salary_annual_min,
    jobs.salary_annual_max,
    s.skill,
    s.category
from jobs
join {{ ref('skills') }} as s
    on regexp_matches(jobs.search_text, s.pattern, 'i')