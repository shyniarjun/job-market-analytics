with source as (

    select * from {{ source('reed', 'reed_jobs') }}

),

cleaned as (

    select
        job_id,
        search_term,
        extracted_at,

        trim(payload ->> '$.jobTitle')                      as job_title,
        trim(payload ->> '$.employerName')                  as employer_name,
        trim(payload ->> '$.locationName')                  as location,

        nullif(try_cast(payload ->> '$.minimumSalary' as double) , 0) as salary_min,
        nullif(try_cast(payload ->> '$.maximumSalary' as double) , 0) as salary_max,
        payload ->> '$.currency'                            as currency,

        strptime(payload ->> '$.date', '%d/%m/%Y')::date           as posted_date,
        strptime(payload ->> '$.expirationDate', '%d/%m/%Y')::date as expiry_date,

        try_cast(payload ->> '$.applications' as integer)   as applications,
        payload ->> '$.jobUrl'                              as job_url,
        payload ->> '$.jobDescription'                      as description_snippet

    from source

),

with_salary_period as (

    select
        *,
        case
            when salary_min is null then 'not_stated'
            when salary_min < 100   then 'hourly'
            when salary_min < 1500  then 'daily'
            else 'annual'
        end as salary_period
    from cleaned

)

select
    *,
    case salary_period
        when 'hourly' then salary_min * 1950
        when 'daily'  then salary_min * 220
        when 'annual' then salary_min
    end as salary_annual_min,
    case salary_period
        when 'hourly' then salary_max * 1950
        when 'daily'  then salary_max * 220
        when 'annual' then salary_max
    end as salary_annual_max
from with_salary_period