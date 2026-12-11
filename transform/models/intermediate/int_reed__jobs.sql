select *
from {{ ref('stg_reed__jobs') }}
qualify row_number() over (
    partition by job_id
    order by extracted_at desc
) = 1