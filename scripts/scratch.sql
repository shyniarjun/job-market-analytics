select employer_name, is_training_scheme, count(*) as n
from intermediate.int_reed__jobs
where seniority = 'Trainee'
group by employer_name, is_training_scheme
order by n desc