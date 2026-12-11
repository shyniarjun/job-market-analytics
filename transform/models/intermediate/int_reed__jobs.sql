with deduped as (

    select *
    from {{ ref('stg_reed__jobs') }}
    qualify row_number() over (
        partition by job_id
        order by extracted_at desc
    ) = 1

),

with_role as (

    select
        *,
        case
            when job_title ilike '%data engineer%'  then 'Data Engineer'
            when job_title ilike '%data scien%'     then 'Data Scientist'
            when job_title ilike '%analyst%'        then 'Data Analyst'
            when regexp_matches(job_title, '\b(ai|ml)\b', 'i') and regexp_matches(job_title, 'engineer|developer|programmer|architect|builder', 'i') then 'AI Engineer'
            else 'Other'
        end as role
    from deduped

)

select * from with_role