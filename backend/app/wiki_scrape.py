import csv
import requests
import time

INPUT_CSV = "target_companies_llm.csv"
OUTPUT_CSV = "target_companies_wiki_full.csv"

WIKIPEDIA_API_URL = "https://en.wikipedia.org/w/api.php"
WIKIDATA_API_URL = "https://www.wikidata.org/w/api.php"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; AI-bot/1.0; +https://yourdomain.com)"
}

# -------------------------
# Helper: check bad pages
# -------------------------
def is_disambiguation(text):
    if not text:
        return True
    bad_phrases = ["may refer to", "can refer to", "is a term"]
    text_lower = text.lower()
    if any(p in text_lower for p in bad_phrases):
        return True
    if len(text.split()) < 40:
        return True
    return False

# -------------------------
# Wikipedia → Wikidata ID
# -------------------------
def get_wikidata_id(search_term):
    try:
        params = {
            "action": "query",
            "list": "search",
            "srsearch": search_term,
            "format": "json",
            "srlimit": 1
        }
        r = requests.get(WIKIPEDIA_API_URL, params=params, headers=HEADERS, timeout=10)
        if r.status_code != 200:
            print(f"⚠️ HTTP {r.status_code} for {search_term}")
            return None
        try:
            data = r.json()
        except ValueError:
            print(f"⚠️ Non-JSON response for {search_term}: {r.text[:200]}")
            return None

        results = data.get("query", {}).get("search", [])
        if not results:
            return None

        title = results[0]["title"]

        page_params = {
            "action": "query",
            "titles": title,
            "prop": "pageprops",
            "format": "json"
        }
        page = requests.get(WIKIPEDIA_API_URL, params=page_params, headers=HEADERS, timeout=10)
        page_data = page.json().get("query", {}).get("pages", {})
        page_data = next(iter(page_data.values()))
        return page_data.get("pageprops", {}).get("wikibase_item")

    except Exception as e:
        print(f"❌ Error fetching Wikidata ID for {search_term}: {e}")
        return None

# -------------------------
# Retry logic
# -------------------------
def retry_company_search(company_name):
    retry_queries = [f"{company_name} company", f"{company_name} software", f"{company_name} SaaS"]
    for q in retry_queries:
        wikidata_id = get_wikidata_id(q)
        if wikidata_id:
            return wikidata_id
    return None

# -------------------------
# Wikidata label resolver
# -------------------------
def get_wikidata_label(entity_id):
    try:
        params = {
            "action": "wbgetentities",
            "ids": entity_id,
            "format": "json",
            "props": "labels",
            "languages": "en"
        }
        r = requests.get(WIKIDATA_API_URL, params=params, headers=HEADERS, timeout=10)
        r.raise_for_status()
        return r.json()["entities"][entity_id]["labels"]["en"]["value"]
    except Exception:
        return ""

# -------------------------
# Clean inception year
# -------------------------
def clean_inception(value):
    try:
        if isinstance(value, dict) and "time" in value:
            return value["time"][1:5]
        return ""
    except Exception:
        return ""

# -------------------------
# Extract Wikidata fields
# -------------------------
def get_company_data(wikidata_id):
    if not wikidata_id:
        return {}

    try:
        params = {
            "action": "wbgetentities",
            "ids": wikidata_id,
            "format": "json",
            "props": "claims|sitelinks"
        }
        r = requests.get(WIKIDATA_API_URL, params=params, headers=HEADERS, timeout=10)
        r.raise_for_status()
        entity = r.json().get("entities", {}).get(wikidata_id, {})
        claims = entity.get("claims", {})

        def claim(prop):
            try:
                val = claims[prop][0]["mainsnak"]["datavalue"]["value"]
                if isinstance(val, dict) and "id" in val:
                    return get_wikidata_label(val["id"])
                return val
            except Exception:
                return ""

        data = {
            "official_website": claim("P856"),
            "industry": claim("P452"),
            "headquarters": claim("P159"),
            "founder": claim("P112"),
            "inception": clean_inception(claim("P571")),
            "description": ""
        }

        sitelinks = entity.get("sitelinks", {})
        wiki_title = sitelinks.get("enwiki", {}).get("title")
        if wiki_title:
            extract_params = {
                "action": "query",
                "prop": "extracts",
                "exintro": True,
                "explaintext": True,
                "titles": wiki_title,
                "format": "json"
            }
            extract = requests.get(WIKIPEDIA_API_URL, params=extract_params, headers=HEADERS, timeout=10).json()
            pages = extract.get("query", {}).get("pages", {})
            page = next(iter(pages.values()))
            data["description"] = page.get("extract", "")

        return data
    except Exception as e:
        print(f"❌ Error fetching company data for {wikidata_id}: {e}")
        return {}

# -------------------------
# MAIN
# -------------------------
def main():
    companies = []
    with open(INPUT_CSV, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            companies.append(row["company_name"])

    results = []

    for company in companies:
        print(f"Fetching data for: {company}")
        wikidata_id = get_wikidata_id(company)
        if not wikidata_id:
            print(f"⚠️ Disambiguation detected or failed for {company}, retrying...")
            wikidata_id = retry_company_search(company)

        company_data = get_company_data(wikidata_id)
        company_data["company_name"] = company
        results.append(company_data)

        time.sleep(2)  # Avoid being blocked

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "company_name",
            "official_website",
            "industry",
            "headquarters",
            "founder",
            "inception",
            "description"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"\n✅ Done! Saved to {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
