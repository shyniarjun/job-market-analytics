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

)

select * from cleaned