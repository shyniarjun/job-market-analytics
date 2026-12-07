import os
import json
import time
from datetime import datetime, timezone

import requests
from dotenv import load_dotenv

from job_market_analytics import config


def get_api_key():
    load_dotenv()
    api_key = os.getenv("REED_API_KEY")
    if not api_key:
        raise ValueError("REED_API_KEY is missing. Add it to your .env file.")
    return api_key


def fetch_page(api_key, search_term, skip):
    params = {
        "keywords": search_term,
        "resultsToTake": config.RESULTS_PER_PAGE,
        "resultsToSkip": skip,
    }
    response = requests.get(
        config.REED_BASE_URL,
        params=params,
        auth=(api_key, ""),
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def save_raw(data, search_term, page, extracted_at):
    folder = config.RAW_DIR / f"date={extracted_at:%Y-%m-%d}"
    folder.mkdir(parents=True, exist_ok=True)

    file_name = search_term.replace(" ", "-") + f"_p{page}.json"
    path = folder / file_name

    record = {
        "search_term": search_term,
        "page": page,
        "extracted_at": extracted_at.isoformat(),
        "response": data,
    }
    path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return path


def main():
    api_key = get_api_key()
    extracted_at = datetime.now(timezone.utc)

    for term in config.SEARCH_TERMS:
        for page in range(1, config.MAX_PAGES_PER_TERM + 1):
            skip = (page - 1) * config.RESULTS_PER_PAGE
            data = fetch_page(api_key, term, skip)
            path = save_raw(data, term, page, extracted_at)

            jobs = len(data["results"])
            print(f"{term} page {page}: {jobs} jobs -> {path}")

            if jobs < config.RESULTS_PER_PAGE:
                break
            time.sleep(1)


if __name__ == "__main__":
    main()