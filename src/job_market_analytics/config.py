from pathlib import Path
REED_BASE_URL = "https://www.reed.co.uk/api/1.0/search"
SEARCH_TERMS = ["data analyst", "data scientist", "data engineer"]
RESULTS_PER_PAGE = 100
RAW_DIR = Path("data") / "raw" / "reed"
MAX_PAGES_PER_TERM = 3
DATABASE_PATH = Path("data") / "warehouse.duckdb"
REED_DETAILS_URL = "https://www.reed.co.uk/api/1.0/jobs"
DETAILS_DIR = Path("data") / "raw" / "reed_details"
MAX_DETAILS_PER_RUN = 1000

AI_SKILLS_DIR = Path("data") / "raw" / "ai_skills"
AI_MODEL = "claude-haiku-5-5"
MAX_AI_JOBS_PER_RUN = 1000
