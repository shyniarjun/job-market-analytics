select
    j.employer_name,
    j.is_training_scheme,
    count(*) as jobs
from intermediate.int_reed__jobs as j
join staging.stg_reed__job_details as d on j.job_id = d.job_id
where d.description ilike '%returner%'
group by j.employer_name, j.is_training_scheme
order by jobs desc