with source as (
    select * from {{ source('reed', 'ai_job_skills') }}
),

one_row_per_skill as (
    select
        job_id,
        extracted_at,
        model,
        unnest(cast(skills as varchar[])) as skill_raw
    from source
)

select distinct
    job_id,
    extracted_at,
    model,
    lower(trim(skill_raw)) as skill
from one_row_per_skill