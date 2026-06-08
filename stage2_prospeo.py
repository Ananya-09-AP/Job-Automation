import logging, time, requests
log = logging.getLogger(__name__)
BASE_URL = "https://api.prospeo.io"
SEARCH_PAUSE = 3.0
MAX_PER_DOMAIN = 5
TARGET_SENIORITIES = ["C-Suite", "Vice President", "Director", "Founder/Owner", "Partner", "Head"]

def find_contacts(domains, api_key):
    headers = {"X-KEY": api_key, "Content-Type": "application/json"}
    contacts = []
    seen = set()
    for domain in domains:
        log.info("Prospeo: searching %s ...", domain)
        try:
            people = _search_people(domain, headers)
            added = 0
            for p in people:
                if added >= MAX_PER_DOMAIN:
                    break
                email_field = p.get("email")
                if isinstance(email_field, dict):
                    email = (email_field.get("email") or "").strip().lower()
                elif isinstance(email_field, str):
                    email = email_field.strip().lower()
                else:
                    email = ""
                if not email or "@" not in email or email in seen:
                    continue
                seen.add(email)
                contacts.append({
                    "name": p.get("full_name", "").strip(),
                    "title": (p.get("current_job_title") or "").strip(),
                    "linkedin_url": (p.get("linkedin_url") or "").strip(),
                    "company_domain": domain,
                    "email": email,
                })
                log.info("  ✓ %s -> %s", p.get("full_name", "?"), email)
                added += 1
        except Exception as e:
            log.warning("Prospeo error for %s: %s", domain, e)
        time.sleep(SEARCH_PAUSE)
    log.info("Prospeo: %d total contacts", len(contacts))
    return contacts

def _search_people(domain, headers):
    payload = {
        "page": 1,
        "filters": {
            "company": {"websites": {"include": [domain]}},
            "person_seniority": {"include": TARGET_SENIORITIES}
        }
    }
    resp = requests.post(f"{BASE_URL}/search-person", headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    return [r.get("person", r) for r in resp.json().get("results", [])]