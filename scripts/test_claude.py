import anthropic
import duckdb
from dotenv import load_dotenv
from pydantic import BaseModel


class JobSkills(BaseModel):
    skills: list[str]


load_dotenv()
client = anthropic.Anthropic()

con = duckdb.connect("data/warehouse.duckdb", read_only=True)
job_id, title, description = con.sql("""
    select j.job_id, j.job_title, d.description
    from intermediate.int_reed__jobs as j
    join staging.stg_reed__job_details as d on j.job_id = d.job_id
    where j.role = 'Data Engineer'
      and j.is_training_scheme = false
    limit 1
""").fetchall()[0]
con.close()

response = client.messages.parse(
    model="claude-haiku-5-5",
    max_tokens=1024,
    output_config={"effort": "low"},
    output_format=JobSkills,
    messages=[
        {
            "role": "user",
            "content": (
                "Extract the technical skills, tools and platforms this job ad asks for. "
                "Use short, common names (for example 'SQL', 'Python', 'Power BI', 'Azure'). "
                "Do not include soft skills like communication.\n\n"
                f"Job ad:\n{description}"
            ),
        }
    ],
)

result = response.parsed_output
print("Job:", job_id, "-", title)
print("Skills:", result.skills)
print("Tokens in:", response.usage.input_tokens, "out:", response.usage.output_tokens)