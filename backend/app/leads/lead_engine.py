# backend/app/leads/lead_engine.py

from .job_board_scraper import collect_all_job_leads
from .github_scraper import collect_github_leads


# -----------------------
# Intent keywords & scoring
# -----------------------
INTENT_KEYWORDS = {
    "high": [
        "sales",
        "business development",
        "account executive",
        "revenue",
        "go-to-market",
        "growth",
        "enterprise",
        "head of sales",
        "vp sales",
        "chief revenue officer",
        "cro",
        "head of growth"
    ],
    "medium": [
        "marketing",
        "product marketing",
        "performance marketing",
        "brand manager",
        "commercial",
        "partnership",
        "channel sales",
        "demand generation",
        "digital marketing",
        "vp marketing",
        "cmo"
    ],
    "low": [
        "support",
        "assistant",
        "coordinator",
        "intern",
        "junior",
        "trainee",
        "analyst"  # sometimes indicates less decision-making power
    ]
}


INTENT_SCORE = {
    "high": 0.9,
    "medium": 0.6,
    "low": 0.3,
    "unknown": 0.2
}

# -----------------------
# Calculate intent score
# -----------------------
def calculate_intent_score(role: str) -> float:
    role_lower = role.lower()
    for level, keywords in INTENT_KEYWORDS.items():
        if any(k in role_lower for k in keywords):
            return INTENT_SCORE[level]
    return INTENT_SCORE["unknown"]

# -----------------------
# Deduplicate leads
# -----------------------
def deduplicate_leads(leads):
    seen = set()
    unique_leads = []

    for lead in leads:
        key = f"{lead['company'].lower()}_{lead['role'].lower()}"
        if key not in seen:
            seen.add(key)
            unique_leads.append(lead)

    return unique_leads

# -----------------------
# Merge all leads
# -----------------------
def build_lead_engine():
    print("Collecting job portal leads...")
    job_leads = collect_all_job_leads()

    print("Collecting GitHub leads...")
    github_leads = collect_github_leads()

    print("Merging all leads...")
    all_leads = job_leads + github_leads

    print("Deduplicating leads...")
    unique_leads = deduplicate_leads(all_leads)

    print("Calculating intent scores...")
    for lead in unique_leads:
        lead["intent_score"] = calculate_intent_score(lead["role"])

    # Sort leads by intent_score descending
    ranked_leads = sorted(unique_leads, key=lambda x: x["intent_score"], reverse=True)

    return ranked_leads

# -----------------------
# Run lead engine
# -----------------------
if __name__ == "__main__":
    ranked_leads = build_lead_engine()
    print(f"\n📊 Total Ranked Leads: {len(ranked_leads)}\n")
    for lead in ranked_leads[:10]:
        print(lead)
