import os
import csv
from google import genai
from google.genai import types
from dotenv import load_dotenv

# -----------------------------
# Gemini Setup
# -----------------------------
load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")

# -----------------------------
# Product-aware prompt
# -----------------------------
PROMPT = """
You are a senior B2B Go-To-Market strategist and sales intelligence expert.

Your task is to identify high-quality target companies that are most likely to
benefit from the product described below.

=====================
PRODUCT CONTEXT
=====================

Product Name: AutoContract AI

Product Type: B2B AI Automation Software  
Category: AI-Driven Contract & Proposal Automation

Product Summary:
AutoContract AI automates contract and proposal creation so B2B sales teams can
close deals faster without legal bottlenecks.

Detailed Description:
AutoContract AI is an AI-powered platform for B2B companies that frequently
generate contracts and proposals. It standardizes templates, clauses, and
approval logic to generate accurate, compliant documents automatically,
reducing manual work and legal dependency.

Core Problems Solved:
- Manual contract creation causing errors and delays
- Legal team bottlenecks slowing deals
- Inconsistent contract language and compliance risk
- Slow deal closure due to contract delays
- High legal and operational cost for routine contracts

Ideal Customer Types:
- B2B SaaS
- IT Services
- Software Consulting
- Enterprise Software
- Professional Services

Target Decision Roles:
- Founder, CEO, COO, CFO
- Head of Sales, VP Sales, Director of Sales
- Head of Legal, Revenue Operations

=====================
TASK INSTRUCTIONS
=====================

Identify companies that:
1. Sell B2B products or services
2. Frequently generate contracts or proposals
3. Have sales-driven or deal-based revenue models
4. Likely face legal or contract approval bottlenecks
5. Are large enough to feel operational friction but small enough to adopt new tools

Focus on:
- SaaS companies
- IT services firms
- Consulting or enterprise software vendors

Avoid:
- B2C companies
- Marketplaces
- Consumer apps
- Very early-stage startups (1–5 employees)

=====================
OUTPUT FORMAT (STRICT)
=====================

Return each company on a single line in this exact format:

company_name | industry | reason_for_fit


=====================
OUTPUT CONSTRAINTS
=====================

- Return 10 to 20 companies
- Use real, well-known companies (not hypothetical)
- Do not include emails, domains, or contact names
- Keep reasoning concise and business-focused
- Do not use marketing buzzwords
- Do not explain your reasoning outside the JSON

"""

# -----------------------------
# Generate companies
# -----------------------------
response = model.generate_content(PROMPT)
company_lines = response.text.strip().split("\n")

# Clean output
companies = []
for line in company_lines:
    name = line.strip("-• ").strip()
    if name and len(name) > 2:
        companies.append(name)

# -----------------------------
# Save to CSV
# -----------------------------
OUTPUT_FILE = "target_companies_llm.csv"

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["company_name", "industry", "reason_for_fit"])

    for line in company_lines:
        parts = [p.strip() for p in line.split("|")]
        if len(parts) == 3:
            writer.writerow(parts)


print(f"✅ Generated {len(companies)} companies")
print(f"📁 Saved to {OUTPUT_FILE}")
