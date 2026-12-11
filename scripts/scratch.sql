select role, count(*) as n
from intermediate.int_reed__jobs
group by role
order by n desc