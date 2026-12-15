import os

import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("REED_API_KEY")

job_id = "57617575"
url = f"https://www.reed.co.uk/api/1.0/jobs/{job_id}"

response = requests.get(url, auth=(api_key, ""), timeout=30)
print(response.status_code)

data = response.json()
print(list(data.keys()))
print(len(data.get("jobDescription", "")), "characters in description")
print(data.get("jobDescription", "")[:800])