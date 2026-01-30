import streamlit as st
import requests
import pandas as pd

API = "http://localhost:8000"

st.set_page_config(
    page_title="AI SDR Outreach",
    layout="wide"
)

st.title("🤖 AI SDR Outreach Dashboard")
st.caption("Automated Prospect Outreach & Lead Conversion System")



# =========================
# PROSPECTS
# =========================
st.divider()
st.subheader("🧑‍💼 Prospects")

try:
    prospects = requests.get(f"{API}/prospects", timeout=10).json()
    df_prospects = pd.DataFrame(prospects)

    if df_prospects.empty:
        st.warning("No prospects found.")
    else:
        # Safe column selection
        columns = [
            c for c in [
                "name",
                "email",
                "company",
                "role",
                "outreach_status",
                "reply_status",
                "last_email_sent_at",
            ] if c in df_prospects.columns
        ]

        st.dataframe(
            df_prospects[columns].fillna(""),
            use_container_width=True,
            height=350
        )

except Exception as e:
    st.error(f"Backend not reachable: {e}")

    # =========================
# RUN EMAIL OUTREACH
# =========================
st.divider()
col1, col2 = st.columns([1, 3])

with col1:
    if st.button("📧 Run Email Outreach", use_container_width=True):
        with st.spinner("Sending emails & monitoring replies..."):
            try:
                res = requests.post(f"{API}/run-email-outreach", timeout=120)
                st.success(res.json().get("status", "Email outreach completed"))
            except Exception as e:
                st.error(f"Backend error: {e}")

with col2:
    st.info(
        "This triggers backend email automation only. "
        "Prospects and leads are shown from the database."
    )

# =========================
# LEADS
# =========================
st.divider()
st.subheader("⭐ Interested Leads")

try:
    leads = requests.get(f"{API}/leads", timeout=10).json()
    df_leads = pd.DataFrame(leads)

    if df_leads.empty:
        st.info("No interested leads yet.")
    else:
        columns = [
            c for c in [
                "name",
                "email",
                "company",
                "domain",
                "role",
                "created_at"
            ] if c in df_leads.columns
        ]

        st.dataframe(
            df_leads[columns].fillna(""),
            use_container_width=True,
            height=300
        )

except Exception as e:
    st.error(f"Backend not reachable: {e}")

# =========================
# FOOTER
# =========================
st.divider()
st.caption("© AI SDR Outreach System • Built with FastAPI + Streamlit")
