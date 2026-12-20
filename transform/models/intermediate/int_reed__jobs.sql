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

),

with_seniority as (

    select
        *,
        case
            when regexp_matches(job_title, 'trainee|graduate|apprentice|intern', 'i') then 'Trainee'
            when regexp_matches(job_title, 'junior|assistant|entry', 'i')             then 'Junior'
            when regexp_matches(job_title, '\b(senior|sr)\b', 'i')                     then 'Senior'
            when regexp_matches(job_title, 'lead|principal|head|chief|manager', 'i')   then 'Lead'
            else 'Mid'
            end as seniority,

        regexp_matches(
            description_snippet,
            'traineeship|no experience needed|full training provided|guaranteed job|self-funded|fees apply|no prior experience|career program| new career in| career changers',
            'i'
        ) as is_training_scheme

    from with_role
),

with_agency as (

    select
        j.*,
        (
            a.employer_name is not null
            or regexp_matches(j.employer_name, 'recruit|resourcing|talent|staffing|appointments', 'i')
        ) as is_agency
    from with_seniority as j
    left join {{ ref('known_agencies') }} as a
        on j.employer_name = a.employer_name

)

select * from with_agency