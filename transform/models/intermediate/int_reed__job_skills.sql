select
    j.job_id,
    j.role,
    j.seniority,
    j.is_training_scheme,
    j.salary_annual_min,
    j.salary_annual_max,
    s.skill,
    s.category
from {{ ref('int_reed__jobs') }} as j
join {{ ref('skills') }} as s
    on regexp_matches(
        j.job_title || ' ' || j.description_snippet,
        s.pattern,
        'i'
    )