import csv
import requests
import os
import time
from dotenv import load_dotenv

from backend.app.db.session import SessionLocal
from backend.app.db.lead import Lead  # Single table now
from backend.app.core.states import LeadState

# ---------------------------
# ENV (FRIEND API KEY)
# ---------------------------
load_dotenv(".env.verify")

SNOV_AUTH_URL = "https://api.snov.io/v1/oauth/access_token"
SNOV_VERIFY_URL = "https://api.snov.io/v2/email-verifier"

INPUT_CSV = "emails_raw.csv"
ACCEPT_STATUSES = {"valid", "accept_all", "risky"}

# ---------------------------
# AUTH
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

# ---------------------------
# VERIFY EMAIL
# ---------------------------
def verify_email(token, email):
    r = requests.post(
        SNOV_VERIFY_URL,
        data={
            "access_token": token,
            "email": email
        },
        timeout=20
    )
    if r.status_code != 200:
        return None
    return r.json()

# ---------------------------
# SAVE TO SINGLE LEADS TABLE
# ---------------------------
def save_verified_lead(db, row, status, confidence):
    # All info in one table: Lead
    existing_lead = db.query(Lead).filter_by(email=row["email"]).first()

    if not existing_lead:
        lead = Lead(
            company_name=row["company"],
            company_website=f"https://{row['domain']}",
            person_name=row["name"],
            role=row["role"],
            email=row["email"],
            verification_status=status,
            confidence=int(confidence * 100) if confidence else 0,
            source="snov",
            role_priority=1,
            state=LeadState.VERIFIED.value
        )
        db.add(lead)
        db.commit()

# ---------------------------
# MAIN
# ---------------------------
def main():
    token = get_access_token()
    db = SessionLocal()

    with open(INPUT_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:
            email = row["email"]
            print(f"🔎 Verifying: {email}")

            result = verify_email(token, email)
            if not result:
                print(f"❌ Failed to verify: {email}")
                continue

            status = result.get("result")
            confidence = result.get("confidence", 0)

            if status not in ACCEPT_STATUSES:
                print(f"❌ Rejected ({status})")
                continue

            # Save to DB
            save_verified_lead(db, row, status, confidence)
            print(f"✅ Stored: {email} ({status})")
            time.sleep(1)  # Respect free tier rate limit

    db.close()
    print("\n🎯 Verified emails stored in leads.db")

# ---------------------------
if __name__ == "__main__":
    main()
