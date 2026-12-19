import json

import duckdb

from job_market_analytics import config


def read_jobs_from_file(path):
    record = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for job in record["response"]["results"]:
        rows.append(
            (
                str(job["jobId"]),
                record["search_term"],
                record["extracted_at"],
                path.name,
                json.dumps(job),
            )
        )
    return rows

def load_details(conn):
    files = sorted(config.DETAILS_DIR.glob("*.json"))
    conn.execute("""
        CREATE OR REPLACE TABLE raw.reed_job_details (
            job_id        VARCHAR,
            extracted_at  TIMESTAMPTZ,
            payload       JSON
        )
    """)

    rows = []
    for path in files:
        record = json.loads(path.read_text(encoding="utf-8"))
        rows.append(
            (
                str(record["job_id"]),
                record["extracted_at"],
                json.dumps(record["response"]),
            )
        )

    conn.executemany(
        "INSERT INTO raw.reed_job_details VALUES (?, ?, ?)", rows
    )
    print(f"Loaded {len(rows)} job details into raw.reed_job_details")



def main():
    files = sorted(config.RAW_DIR.glob("date=*/*.json"))
    if not files:
        raise FileNotFoundError("No raw files found. Run extract first.")

    conn = duckdb.connect(str(config.DATABASE_PATH))
    conn.execute("CREATE SCHEMA IF NOT EXISTS raw")
    conn.execute("""
        CREATE OR REPLACE TABLE raw.reed_jobs (
            job_id        VARCHAR,
            search_term   VARCHAR,
            extracted_at  TIMESTAMPTZ,
            source_file   VARCHAR,
            payload       JSON
        )
    """)

    total = 0
    for path in files:
        rows = read_jobs_from_file(path)
        conn.executemany(
            "INSERT INTO raw.reed_jobs VALUES (?, ?, ?, ?, ?)", rows
        )
        total += len(rows)
    load_details(conn)
    conn.close()
    print(f"Loaded {total} jobs from {len(files)} files into raw.reed_jobs")


if __name__ == "__main__":
    main()