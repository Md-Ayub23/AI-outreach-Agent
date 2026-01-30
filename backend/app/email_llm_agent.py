import os
import time
import smtplib
import imaplib
import email
import re
from email.mime.text import MIMEText
from datetime import datetime, timedelta
import psycopg2
from dotenv import load_dotenv
from google import genai
from google.genai import types
from backend.app.core.product_profile import PRODUCT_PROFILE

load_dotenv()

# =============================
# CONFIG
# =============================
GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash"

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")

client = genai.Client(api_key=GEMINI_API_KEY)

# =============================
# DATABASE
# =============================
def get_db_conn():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def fetch_prospects():
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, role, company, domain, email
                FROM prospects;
            """)
            rows = cur.fetchall()

    return [
        {
            "id": r[0],
            "name": r[1],
            "role": r[2],
            "company": r[3],
            "domain": r[4],
            "email": r[5]
        }
        for r in rows
    ]

def save_lead(p):
    with get_db_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO leads (name, email, company, domain, role, created_at)
                VALUES (%s,%s,%s,%s,%s,%s)
                ON CONFLICT (email) DO NOTHING;
            """, (
                p["name"],
                p["email"],
                p["company"],
                p["domain"],
                p["role"],
                datetime.utcnow()
            ))
        conn.commit()

    print(f"💾 Lead stored → {p['email']}")

# =============================
# EMAIL GENERATION
# =============================
def build_prompt(p):
    return f"""
Write a professional personalized B2B cold email.

Recipient Name: {p['name']}
Recipient Role: {p['role']}
Target Company: {p['company']}

Product Description:
{PRODUCT_PROFILE['detailed_description']}

Rules:
- Greet using recipient name
- Max 120 words
- Professional tone
- End with: "To know more details and quick demo about our product please reply with intrested !! "

Format:
Subject: <subject>
Email:
<body>
"""

def generate_email(p):
    res = client.models.generate_content(
        model=MODEL_NAME,
        contents=build_prompt(p),
        config=types.GenerateContentConfig(temperature=0.4)
    ).text.strip()

    subject = "Quick question"
    body = res

    if "Subject:" in res and "Email:" in res:
        subject = res.split("Subject:")[1].split("Email:")[0].strip()
        body = res.split("Email:")[1].strip()

    return subject, body

# =============================
# SEND EMAIL
# =============================
def send_email(to, subject, body):
    msg = MIMEText(body, "plain")
    msg["From"] = GMAIL_USER
    msg["To"] = to
    msg["Subject"] = subject

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.send_message(msg)

    print(f"📤 Sent → {to}")

# =============================
# FOLLOW-UP
# =============================
def send_followup(p, status):
    if status == "Interested":
        body = f"""
Hi {p['name']},

Thank you for your interest!

We’d love to walk you through a quick demo and show how this can help {p['company']}.

Please share a convenient date and time.

Best regards,
Ayub
"""
    else:
        body = f"""
Hi {p['name']},

Thank you for taking the time to respond.
We appreciate it and wish you continued success.

Best regards,
Ayub
"""

    send_email(p["email"], f"Re: {p['company']}", body)

# =============================
# FETCH ONLY REPLIES TO SENT EMAILS
# =============================
def fetch_replies(sent_emails: dict):
    replies = []

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        mail.select("INBOX")

        _, data = mail.search(None, "UNSEEN")

        for num in data[0].split():
            try:
                _, msg_data = mail.fetch(num, "(RFC822)")
                msg = email.message_from_bytes(msg_data[0][1])

                from_header = msg.get("From", "")
                if "<" in from_header:
                    from_email = from_header.split("<")[1].split(">")[0].lower()
                else:
                    from_email = from_header.lower().strip()

                if from_email not in sent_emails:
                    continue

                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain" and not part.get("Content-Disposition"):
                            body = part.get_payload(decode=True).decode(errors="ignore")
                            break
                else:
                    body = msg.get_payload(decode=True).decode(errors="ignore")

                print("\n===== REPLY FOUND =====")
                print("From   :", from_email)
                print("Subject:", msg.get("Subject"))
                print("Body   :", body[:300])
                print("======================")

                replies.append({
                    "from": from_email,
                    "body": body.lower()
                })

                mail.store(num, '+FLAGS', '\\Seen')

            except Exception as e:
                print("⚠️ Failed reading one email:", e)

        mail.logout()

    except imaplib.IMAP4.abort as e:
        print("⚠️ IMAP connection dropped:", e)

    return replies

# =============================
# REPLY CLASSIFICATION
# =============================
def classify_reply(text):
    positive = [
        r"\binterested\b", r"\bintrested\b", r"\byes\b", r"\byeah\b",
        r"\bsure\b", r"\bok\b", r"\bdefinitely\b", r"\bready\b"
    ]

    negative = [
        r"\bnot interested\b", r"\bno\b", r"\bnope\b",
        r"\buninterested\b", r"\bnot now\b"
    ]

    for p in positive:
        if re.search(p, text):
            return "Interested"

    for n in negative:
        if re.search(n, text):
            return "Not Interested"

    return None

# =============================
# MAIN AGENT
# =============================
def run_outreach_agent():
    prospects = fetch_prospects()
    sent_emails = {}

    # Send initial emails
    for p in prospects:
        subject, body = generate_email(p)
        send_email(p["email"], subject, body)
        sent_emails[p["email"].lower()] = {
            "prospect": p,
            "sent_at": datetime.utcnow()
        }

    print("\n⏳ Waiting for replies (2 minutes)...")
    end_time = datetime.utcnow() + timedelta(minutes=5)

    while datetime.utcnow() < end_time and sent_emails:
        replies = fetch_replies(sent_emails)

        for r in replies:
            meta = sent_emails.get(r["from"])
            if not meta:
                continue

            status = classify_reply(r["body"])
            if status:
                send_followup(meta["prospect"], status)

                if status == "Interested":
                    save_lead(meta["prospect"])

                sent_emails.pop(r["from"])

        for email_id, meta in list(sent_emails.items()):
            if datetime.utcnow() - meta["sent_at"] > timedelta(minutes=2):
                print(f"⌛ No reply → ignored: {email_id}")
                sent_emails.pop(email_id)

        time.sleep(10)

# =============================
# ENTRY POINT
# =============================
if __name__ == "__main__":
    run_outreach_agent()
