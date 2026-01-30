import csv
import requests
import os
import time
from dotenv import load_dotenv
from urllib.parse import urlparse
from sqlalchemy.exc import IntegrityError

from backend.app.db.session import SessionLocal,engine
from backend.app.db.base import Base
from backend.app.db.prospects import Prospect  # Use your existing Prospect table
from backend.app.core.states import LeadState

Base.metadata.create_all(bind=engine)  # <-- Add this here

# ---------------------------
# ENV
# ---------------------------
load_dotenv(".env.discovery")

SNOV_AUTH_URL = "https://api.snov.io/v1/oauth/access_token"
SNOV_DOMAIN_EMAILS_URL = "https://api.snov.io/v2/domain-emails-with-info"

INPUT_CSV = "target_companies_wiki_full.csv"
OUTPUT_CSV = "emails_raw.csv"
MAX_EMAILS_PER_COMPANY = 3

# ---------------------------
# ROLE PRIORITY
# ---------------------------
TARGET_ROLES = [
    "head of sales",
    "vp sales",
    "vice president sales",
    "director of sales",
    "revenue operations"
]

GENERIC_FALLBACK_KEYWORDS = [
    "sales",
    "revenue",
    "bizdev",
    "growth"
]

# ---------------------------
# HELPERS
# ---------------------------
def get_access_token():
    r = requests.post(
        SNOV_AUTH_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": os.getenv("SNOV_CLIENT_ID"),
            "client_secret": os.getenv("SNOV_CLIENT_SECRET"),
        },
        timeout=15
    )
    r.raise_for_status()
    return r.json()["access_token"]

def extract_domain(url):
    if not url:
        return None
    parsed = urlparse(url)
    return parsed.netloc.replace("www.", "")

def role_is_strong(role):
    if not role:
        return False
    return any(r in role.lower() for r in TARGET_ROLES)

def is_generic_sales_email(email):
    if not email:
        return False
    return any(k in email.lower() for k in GENERIC_FALLBACK_KEYWORDS)

# ---------------------------
# MAIN
# ---------------------------
def main():
    token = get_access_token()
    session = SessionLocal()
    output_rows = []

    with open(INPUT_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            company = row.get("company_name")
            domain = extract_domain(row.get("official_website"))

            if not company or not domain:
                continue

            print(f"🔍 Discovering contacts for {company} ({domain})")

            r = requests.get(
                SNOV_DOMAIN_EMAILS_URL,
                params={
                    "access_token": token,
                    "domain": domain,
                    "limit": 15,
                    "type": "all"
                },
                timeout=20
            )

            if r.status_code != 200:
                continue

            emails = r.json().get("emails", [])
            selected = []

            # 1️⃣ Strong sales roles
            for p in emails:
                if len(selected) >= MAX_EMAILS_PER_COMPANY:
                    break
                if p.get("email") and p.get("firstName") and role_is_strong(p.get("position", "")):
                    selected.append(p)

            # 2️⃣ Other sales roles
            if len(selected) < MAX_EMAILS_PER_COMPANY:
                for p in emails:
                    if len(selected) >= MAX_EMAILS_PER_COMPANY:
                        break
                    if p.get("email") and p.get("firstName"):
                        role = (p.get("position") or "").lower()
                        if "sales" in role or "revenue" in role:
                            if p not in selected:
                                selected.append(p)

            # 3️⃣ Generic inbox
            if len(selected) < MAX_EMAILS_PER_COMPANY:
                for p in emails:
                    if len(selected) >= MAX_EMAILS_PER_COMPANY:
                        break
                    if is_generic_sales_email(p.get("email")):
                        selected.append(p)

            # ---------------------------
            # STORE IN PROSPECT DB
            # ---------------------------
            for idx, p in enumerate(selected, start=1):
                email = p.get("email")
                if not email:
                    continue

                # Prevent duplicates
                exists = session.query(Prospect).filter_by(email=email).first()
                if exists:
                    continue

                prospect = Prospect(
                    company=company,
                    domain=domain,
                    name=f"{p.get('firstName','')} {p.get('lastName','')}".strip() or "Sales Team",
                    role=p.get("position") or "Generic Sales Contact",
                    email=email,
                    priority=idx
                )

                session.add(prospect)

                output_rows.append({
                    "company": company,
                    "domain": domain,
                    "name": prospect.name,
                    "role": prospect.role,
                    "email": email,
                    "priority": idx
                })

            try:
                session.commit()
            except IntegrityError:
                session.rollback()

            time.sleep(1)

    session.close()

    # ---------------------------
    # CSV BACKUP
    # ---------------------------
    if output_rows:
        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["company", "domain", "name", "role", "email", "priority"]
            )
            writer.writeheader()
            writer.writerows(output_rows)

    print(f"\n✅ Stored {len(output_rows)} prospects into DB")


# ---------------------------
if __name__ == "__main__":
    main()
