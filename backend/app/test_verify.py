import os
import requests
from dotenv import load_dotenv

load_dotenv(".env.verify")

SNOV_AUTH_URL = "https://api.snov.io/v1/oauth/access_token"
SNOV_VERIFY_URL = "https://api.snov.io/v2/email-verification/result"

TEST_EMAIL = "thepibitech@gmail.com"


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

    print("AUTH STATUS:", r.status_code)
    print("AUTH RESPONSE:", r.text)

    r.raise_for_status()
    return r.json()["access_token"]


def verify_email(token, email):
    r = requests.get(
        SNOV_VERIFY_URL,
        params={
            "access_token": token,
            "email": email
        },
        timeout=20
    )

    print("VERIFY STATUS:", r.status_code)
    print("VERIFY RESPONSE:", r.text)

    if r.status_code != 200:
        return {"result": "unknown", "confidence": 0}

    return r.json()


def test_single_email():
    print("🔐 Getting access token...")
    token = get_access_token()

    print(f"\n🔎 Verifying email: {TEST_EMAIL}")
    result = verify_email(token, TEST_EMAIL)

    print("\n✅ FINAL RESULT")
    print(result)


if __name__ == "__main__":
    test_single_email()
