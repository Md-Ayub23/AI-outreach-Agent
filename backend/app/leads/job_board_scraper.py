# backend/app/leads/job_scraper.py
import requests

# -----------------------
# Role & Intent Keywords
# -----------------------


ROLE_KEYWORDS = [
    # Core Sales Roles
    "sales",
    "sales executive",
    "sales manager",
    "account executive",
    "account manager",
    "business development",
    "bdr",  # Business Development Rep
    "sdr",  # Sales Development Rep
    "territory manager",
    "regional sales manager",
    "enterprise sales",
    
    # Growth & Marketing
    "growth",
    "growth manager",
    "growth marketer",
    "growth strategist",
    "marketing",
    "marketing manager",
    "digital marketing",
    "performance marketing",
    "demand generation",
    "content marketing",
    "product marketing",
    "brand manager",
    
    # Revenue & Commercial
    "revenue",
    "chief revenue officer",
    "commercial",
    "partnerships",
    "go-to-market",
    "gtm",
    "channel sales",
    "sales operations",
    
    # Leadership / Decision Makers
    "head of sales",
    "head of growth",
    "vp sales",
    "vp marketing",
    "director of sales",
    "director of marketing",
    "chief marketing officer",
    "cmo",
    "cro",
    "chief growth officer"
]

# -----------------------
# RemoteOK API
# -----------------------
REMOTEOK_API = "https://remoteok.com/api"

def fetch_remoteok_jobs():
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(REMOTEOK_API, headers=headers, timeout=20)
    response.raise_for_status()
    jobs = response.json()[1:]  # skip metadata
    leads = []
    for job in jobs:
        company = job.get("company")
        role = job.get("position")
        if not company or not role:
            continue
        if any(k in role.lower() for k in ROLE_KEYWORDS):
            leads.append({
                "company": company.strip(),
                "role": role.strip(),
                "source": "remoteok",
                "stage": "lead",
                "pain_points": ["manual outreach", "high sales hiring cost", "slow pipeline growth"]
            })
    return leads

# -----------------------
# Adzuna API
# -----------------------
ADZUNA_APP_ID = "YOUR_ADZUNA_APP_ID"
ADZUNA_APP_KEY = "YOUR_ADZUNA_APP_KEY"
ADZUNA_URL = "https://api.adzuna.com/v1/api/jobs/IN/search/1"

def fetch_adzuna_jobs():
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "results_per_page": 50,
        "what": "sales OR marketing OR growth",
        "content-type": "application/json"
    }
    response = requests.get(ADZUNA_URL, params=params)
    response.raise_for_status()
    jobs = response.json().get("results", [])
    leads = []
    for job in jobs:
        company = job.get("company", {}).get("display_name")
        role = job.get("title")
        if company and role and any(k in role.lower() for k in ROLE_KEYWORDS):
            leads.append({
                "company": company.strip(),
                "role": role.strip(),
                "source": "adzuna",
                "stage": "lead",
                "pain_points": ["manual outreach", "high sales hiring cost", "slow pipeline growth"]
            })
    return leads

# -----------------------
# Jooble API
# -----------------------
JOOBLE_API_KEY = "YOUR_JOOBLE_API_KEY"
JOOBLE_URL = "https://jooble.org/api/"

def fetch_jooble_jobs():
    headers = {"Content-Type": "application/json"}
    data = {
        "keywords": "sales OR marketing OR growth",
        "location": "",
        "page": 1,
        "api_key": JOOBLE_API_KEY
    }
    response = requests.post(JOOBLE_URL, json=data, headers=headers)
    response.raise_for_status()
    jobs = response.json().get("jobs", [])
    leads = []
    for job in jobs:
        company = job.get("company")
        role = job.get("title")
        if company and role and any(k in role.lower() for k in ROLE_KEYWORDS):
            leads.append({
                "company": company.strip(),
                "role": role.strip(),
                "source": "jooble",
                "stage": "lead",
                "pain_points": ["manual outreach", "high sales hiring cost", "slow pipeline growth"]
            })
    return leads

# -----------------------
# Combine all job leads
# -----------------------

def collect_all_job_leads():
    remoteok = fetch_remoteok_jobs()
    adzuna = fetch_adzuna_jobs()
    jooble = fetch_jooble_jobs()
    all_leads = remoteok + adzuna + jooble
    return all_leads

# if __name__ == "__main__":
#     leads = collect_all_job_leads()
#     print(f"Total leads collected: {len(leads)}")
#     for lead in leads[:5]:
#         print(lead)
