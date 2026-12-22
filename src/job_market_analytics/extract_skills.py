import json
from datetime import datetime, timezone

import anthropic
import duckdb
from dotenv import load_dotenv
from pydantic import BaseModel

from job_market_analytics import config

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


class JobSkills(BaseModel):
    skills: list[str]


def get_real_jobs():
    con = duckdb.connect(str(config.DATABASE_PATH), read_only=True)
    rows = con.sql("""
        select j.job_id, d.description
        from intermediate.int_reed__jobs as j
        join staging.stg_reed__job_details as d on j.job_id = d.job_id
        where j.is_training_scheme = false
        order by j.job_id
    """).fetchall()
    con.close()
    return rows


def extract_skills(client, description):
    response = client.messages.parse(
        model=config.AI_MODEL,
        max_tokens=2048,
        output_config={"effort": "low"},
        output_format=JobSkills,
        messages=[{"role": "user", "content": PROMPT + description}],
    )
    return response.parsed_output


def main():
    load_dotenv()
    client = anthropic.Anthropic()
    config.AI_SKILLS_DIR.mkdir(parents=True, exist_ok=True)

    all_jobs = get_real_jobs()
    new_jobs = [
        (job_id, description) for job_id, description in all_jobs
        if not (config.AI_SKILLS_DIR / f"{job_id}.json").exists()
    ]
    print(f"{len(all_jobs)} real jobs, {len(new_jobs)} not yet read by Claude")
    new_jobs = new_jobs[: config.MAX_AI_JOBS_PER_RUN]

    saved = 0
    for job_id, description in new_jobs:
        result = extract_skills(client, description)
        if result is None:
            print(f"  {job_id}: no answer, skipped")
            continue

        record = {
            "job_id": job_id,
            "extracted_at": datetime.now(timezone.utc).isoformat(),
            "model": config.AI_MODEL,
            "skills": result.skills,
        }
        path = config.AI_SKILLS_DIR / f"{job_id}.json"
        path.write_text(json.dumps(record, indent=2), encoding="utf-8")
        saved += 1
        print(f"  {saved}/{len(new_jobs)} {job_id}: {len(result.skills)} skills")

    print(f"Saved AI skills for {saved} jobs")


if __name__ == "__main__":
    main()