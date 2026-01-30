import csv
from urllib.parse import urlparse

INPUT = "target_companies_wiki_full.csv"
OUTPUT = "snow_company_input.csv"

def extract_domain(url):
    if not url:
        return ""
    netloc = urlparse(url).netloc
    return netloc.replace("www.", "")

rows = []

with open(INPUT, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for r in reader:
        domain = extract_domain(r.get("official_website", ""))
        if domain:
            rows.append({
                "company_name": r["company_name"],
                "domain": domain
            })

with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["company_name", "domain"])
    writer.writeheader()
    writer.writerows(rows)

print("✅ snow input CSV ready")
