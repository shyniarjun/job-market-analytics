import anthropic
import duckdb
from dotenv import load_dotenv
from pydantic import BaseModel


class JobSkills(BaseModel):
    skills: list[str]


PROMPT = (
    "Extract the technical skills this job ad asks for: tools, platforms, "
    "programming languages, and data techniques (statistics, machine learning, "
    "data modelling, data visualisation). "
    "Use short, common names (for example 'SQL', 'Python', 'Power BI', 'Azure'). "
    "Do not include soft skills (communication, leadership), "
    "business activities (project management, procurement) "
    "or qualifications (CIPD, degrees).\n\n"
    "Job ad:\n"
)


def extract_skills(client, description):
    response = client.messages.parse(
        model="claude-haiku-5-5",
        max_tokens=2048,
        output_config={"effort": "low"},
        output_format=JobSkills,
        messages=[{"role": "user", "content": PROMPT + description}],
    )
    return response.parsed_output.skills


load_dotenv()
client = anthropic.Anthropic()

con = duckdb.connect("data/warehouse.duckdb", read_only=True)
jobs = con.sql("""
    select j.job_id, j.job_title, d.description
    from intermediate.int_reed__jobs as j
    join staging.stg_reed__job_details as d on j.job_id = d.job_id
    where j.role in ('Data Analyst', 'Data Engineer', 'Data Scientist')
      and j.is_training_scheme = false
      and j.employer_name != 'FDM Group'
    qualify row_number() over (partition by j.role order by j.job_id desc) = 1
""").fetchall()
con.close()

for job_id, title, description in jobs:
    print(job_id, "-", title)
    print("  ", extract_skills(client, description))