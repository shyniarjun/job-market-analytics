select
    skill,
    category,
    count(distinct job_id) as jobs
from intermediate.int_reed__job_skills
where is_training_scheme = false
group by skill, category
order by jobs desc