select
    employer_name,
    is_agency,
    count(*)                                   as total_ads,
    count(distinct role)                       as roles_hiring_for,
    round(median(salary_annual_min))           as median_salary_min
from {{ ref('int_reed__jobs') }}
where is_training_scheme = false
group by employer_name, is_agency
order by total_ads desc