with real_jobs_with_pay as (

    select
        role,
        seniority,
        (salary_annual_min + coalesce(salary_annual_max, salary_annual_min)) / 2
            as salary_mid
    from {{ ref('int_reed__jobs') }}
    where is_training_scheme = false
      and salary_period != 'not_stated'
      and role != 'Other'

)

select
    role,
    seniority,
    count(*)                       as jobs_with_salary,
    round(median(salary_mid))      as median_salary,
    round(avg(salary_mid))         as avg_salary,
    round(min(salary_mid))         as lowest_salary,
    round(max(salary_mid))         as highest_salary
from real_jobs_with_pay
group by role, seniority
order by role, median_salary desc