import json
import time
from datetime import datetime, timezone

import duckdb
import requests

from job_market_analytics import config
from job_market_analytics.extract import get_api_key


def get_job_ids():
    con = duckdb.connect(str(config.DATABASE_PATH), read_only=True)
    rows = con.sql("select distinct job_id from raw.reed_jobs").fetchall()
    con.close()
    return [row[0] for row in rows]


def main():
    api_key = get_api_key()
    config.DETAILS_DIR.mkdir(parents=True, exist_ok=True)

    all_ids = get_job_ids()
    new_ids = [
        job_id for job_id in all_ids
        if not (config.DETAILS_DIR / f"{job_id}.json").exists()
    ]
    new_ids = new_ids[: config.MAX_DETAILS_PER_RUN]
    print(f"{len(all_ids)} jobs known, {len(new_ids)} need details")

    fetched, missing = 0, 0
    for i, job_id in enumerate(new_ids, start=1):
        response = requests.get(
            f"{config.REED_DETAILS_URL}/{job_id}",
            auth=(api_key, ""),
            timeout=30,
        )
        if response.status_code == 404:
            missing += 1
            continue
        response.raise_for_status()

        record = {
            "job_id": job_id,
            "extracted_at": datetime.now(timezone.utc).isoformat(),
            "response": response.json(),
        }
        path = config.DETAILS_DIR / f"{job_id}.json"
        path.write_text(json.dumps(record, indent=2), encoding="utf-8")
        fetched += 1

        if i % 50 == 0:
            print(f"  {i}/{len(new_ids)} done")
        time.sleep(0.5)

    print(f"Fetched {fetched} details, {missing} jobs no longer exist")


if __name__ == "__main__":
    main()