with source as (
    select * from {{ source('reed', 'reed_job_details') }}
),

extracted as (
    select
        job_id,
        extracted_at,
        payload ->> '$.salaryType' as salary_type,
        payload ->> '$.contractType' as contract_type,
        try_cast(payload ->> '$.fullTime' as boolean) as is_full_time,
        try_cast(payload ->> '$.partTime' as boolean) as is_part_time,
        payload ->> '$.jobDescription' as description_html
    from source
),

cleaned as (
    select
        *,
        regexp_replace(description_html, '<[^>]+>', ' ', 'g') as no_tags
    from extracted
)

select
    job_id,
    extracted_at,
    salary_type,
    contract_type,
    is_full_time,
    is_part_time,
    trim(regexp_replace(
        replace(replace(replace(replace(replace(replace(no_tags,
            '&#163;', '£'),
            '&amp;', '&'),
            '&nbsp;', ' '),
            '&#43;', '+'),       -- new
            '&quot;', '"'),      -- new
            '&gt;', '>'),        -- new
        '\s+', ' ', 'g'
    )) as description
from cleaned