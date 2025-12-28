# backend/app/leads/github_scraper.py

import requests
from datetime import datetime, timedelta

# -----------------------
# Role Keywords for tech companies
# -----------------------
ROLE_KEYWORDS = [
    "sales", "growth", "marketing",
    "business development", "commercial",
    "account manager", "sdr", "bdr"
]

# -----------------------
# GitHub API Config
# -----------------------
GITHUB_API = "https://api.github.com/search/repositories"
GITHUB_ORG_API = "https://api.github.com/orgs/{}"
GITHUB_TOKEN = "YOUR_GITHUB_PERSONAL_ACCESS_TOKEN"  # Optional but recommended

HEADERS = {"Authorization": f"token {GITHUB_TOKEN}"} if GITHUB_TOKEN else {}

# -----------------------
# Fetch active organizations on GitHub
# -----------------------
def fetch_github_orgs(query="sales", per_page=50):
    """
    Fetch repositories with relevant keywords.
    """
    last_week = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")
    params = {
        "q": f"{query} in:name,description pushed:>{last_week}",
        "sort": "updated",
        "order": "desc",
        "per_page": per_page,
        "page": 1
    }
    response = requests.get(GITHUB_API, params=params, headers=HEADERS, timeout=20)
    response.raise_for_status()
    data = response.json().get("items", [])
    return data

# -----------------------
# Extract company/org info from repository
# -----------------------
def extract_org_info(repo):
    owner = repo.get("owner", {})
    company = owner.get("login")
    role = repo.get("name")  # Use repo name as indicative of activity
    if company and role:
        return {
            "company": company.strip(),
            "role": role.strip(),
            "source": "github",
            "stage": "lead",
            "pain_points": [
                "manual outreach",
                "low sales automation",
                "slow pipeline growth"
            ]
        }
    return None

# -----------------------
# Main function to fetch leads
# -----------------------
def collect_github_leads():
    queries = ["sales", "growth", "marketing", "business development"]
    leads = []
    seen_companies = set()

    for query in queries:
        repos = fetch_github_orgs(query=query, per_page=30)
        for repo in repos:
            lead = extract_org_info(repo)
            if lead and lead["company"].lower() not in seen_companies:
                leads.append(lead)
                seen_companies.add(lead["company"].lower())

    print(f"GitHub leads collected: {len(leads)}")
    return leads


# if __name__ == "__main__":
#     github_leads = collect_github_leads()
#     for lead in github_leads[:10]:
#         print(lead)
