from fastapi import FastAPI
from backend.app.db.session import get_db
from backend.app.email_llm_agent import run_outreach_agent

app = FastAPI(title="AI SDR Outreach Backend")


# =========================
# HEALTH CHECK
# =========================
@app.get("/")
def health():
    return {"status": "Backend running"}


# =========================
# PROSPECTS API
# =========================
@app.get("/prospects")
def get_prospects():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            name,
            email,
            company,
            role,
            outreach_status,
            reply_status,
            last_email_sent_at
        FROM prospects
        ORDER BY created_at DESC
    """)

    rows = cur.fetchall()
    conn.close()

    return [
        {
            "name": r[0],
            "email": r[1],
            "company": r[2],
            "role": r[3],
            "outreach_status": r[4],
            "reply_status": r[5],
            "last_email_sent_at": r[6],
        }
        for r in rows
    ]


# =========================
# LEADS API
# =========================
@app.get("/leads")
def get_leads():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            name,
            email,
            company,
            domain,
            role,
            created_at
        FROM leads
        ORDER BY created_at DESC
    """)

    rows = cur.fetchall()
    conn.close()

    return [
        {
            "name": r[0],
            "email": r[1],
            "company": r[2],
            "domain": r[3],
            "role": r[4],
            "created_at": r[5],
        }
        for r in rows
    ]


# =========================
# RUN EMAIL OUTREACH
# =========================
@app.post("/run-email-outreach")
def run_email_outreach():
    """
    Triggers the complete email outreach workflow:
    - Generate personalized emails
    - Send emails via Gmail SMTP
    - Wait for replies
    - Classify replies
    - Store interested leads
    """
    run_outreach_agent()
    return {"status": "Email outreach completed"}
