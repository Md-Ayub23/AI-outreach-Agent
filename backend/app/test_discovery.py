import csv
import requests
import os
from urllib.parse import urlparse
from dotenv import load_dotenv

# ---------------------------
# Load environment variables
# ---------------------------
load_dotenv(".env.discovery")

SNOV_AUTH_URL = "https://api.snov.io/v1/oauth/access_token"
SNOV_DOMAIN_EMAILS_URL = "https://api.snov.io/v2/domain-emails-with-info"

INPUT_CSV = "target_companies_wiki_full.csv"
OUTPUT_CSV = "test_discovery.csv"

# Keywords to match roles
TARGET_KEYWORDS = ["sales", "revenue", "head", "vp", "vice president", "director"]

# ---------------------------
# Helpers
# ---------------------------
def get_access_token():
    response = requests.post(
        SNOV_AUTH_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": os.getenv("SNOV_CLIENT_ID"),
            "client_secret": os.getenv("SNOV_CLIENT_SECRET"),
        },
        timeout=15
    )
    response.raise_for_status()
    return response.json()["access_token"]

def extract_domain(website_url: str):
    if not website_url:
        return None
    parsed = urlparse(website_url)
    return parsed.netloc.replace("www.", "")

def role_is_target(role: str) -> bool:
    if not role:
        return False
    role_lower = role.lower()
    return any(k in role_lower for k in TARGET_KEYWORDS)

# ---------------------------
# Test first company and save first matching person
# ---------------------------
def test_first_company_first_person():
    token = get_access_token()
    
    # Read only the first row
    with open(INPUT_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        first_row = next(reader, None)
        if not first_row:
            print("❌ CSV is empty")
            return
        
        company_name = first_row.get("company_name")
        website = first_row.get("official_website")
        domain = extract_domain(website)
        if not domain:
            print(f"❌ No valid domain for {company_name}")
            return
    
    print(f"🔍 Discovering contacts for {company_name} ({domain})")
    
    response = requests.get(
        SNOV_DOMAIN_EMAILS_URL,
        params={
            "access_token": token,
            "domain": domain,
            "limit": 10,
            "type": "all"  # broader: include personal + generic emails
        },
        timeout=20
    )
    
    if response.status_code != 200:
        print(f"⚠️ Failed request for {domain}: {response.text}")
        return
    
    data = response.json()
    emails = data.get("emails", [])
    
    if not emails:
        print("⚠️ No emails returned by Snov.io")
        return
    
    print(f"ℹ️ {len(emails)} emails returned:")
    
    # Flag to save first match
    saved = False
    
    for person in emails:
        first_name = person.get("firstName", "")
        last_name = person.get("lastName", "")
        role = person.get("position", "")
        email = person.get("email", "")
        
        print(f"{first_name} {last_name} | {role} | {email}")
        
        # Save first matching lead
        if not saved and role_is_target(role):
            full_name = f"{first_name} {last_name}".strip()
            with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f_out:
                writer = csv.DictWriter(f_out, fieldnames=["company", "domain", "name", "role", "email"])
                writer.writeheader()
                writer.writerow({
                    "company": company_name,
                    "domain": domain,
                    "name": full_name,
                    "role": role,
                    "email": email
                })
            print(f"✅ First target lead saved to {OUTPUT_CSV}")
            saved = True
    
    if not saved:
        print("⚠️ No target-role emails found for this company.")

if __name__ == "__main__":
    test_first_company_first_person()
