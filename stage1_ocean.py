"""
Stage 1 — Apollo.io (replaces Ocean.io — free plan has no working API)
=======================================================================
Uses Apollo's Organization Search to find companies similar to the seed domain.
Strategy: search for companies in the same industry/keywords as the seed.

API docs: https://docs.apollo.io/reference/organization-search
Auth: api_key in request body
Endpoint: POST https://api.apollo.io/v1/mixed_companies/search
"""

import logging
import time
import requests

log = logging.getLogger(__name__)

BASE_URL = "https://api.apollo.io/v1"
RATE_LIMIT_PAUSE = 1.0


def find_lookalikes(seed_domain: str, api_key: str) -> list[str]:
    """
    Step 1: Enrich the seed domain to get its industry/keywords.
    Step 2: Search Apollo for similar companies using those signals.
    Returns a deduplicated list of domains.
    """
    log.info("Apollo: enriching seed domain %s …", seed_domain)
    industry, keywords = _enrich_domain(seed_domain, api_key)
    log.info("Apollo: seed industry=%s keywords=%s", industry, keywords)

    log.info("Apollo: searching for lookalike companies …")
    domains = _search_companies(seed_domain, industry, keywords, api_key)
    return domains


def _enrich_domain(seed_domain: str, api_key: str) -> tuple[str, list[str]]:
    """Get industry and keywords for the seed domain via Apollo enrichment."""
    try:
        resp = requests.post(
            f"{BASE_URL}/organizations/enrich",
            headers={"Content-Type": "application/json", "Cache-Control": "no-cache", "X-Api-Key": api_key},
            json={ "domain": seed_domain},
            timeout=30,
        )
        log.info("Apollo enrich status: %d", resp.status_code)
        if resp.status_code != 200:
            log.warning("Apollo enrich failed: %s", resp.text[:200])
            return "", []

        data = resp.json()
        org = data.get("organization", {})
        industry = org.get("industry", "") or ""
        keywords = org.get("keywords", []) or []
        return industry, keywords[:5]  # top 5 keywords

    except Exception as e:
        log.warning("Apollo enrich exception: %s", e)
        return "", []


def _search_companies(
    seed_domain: str,
    industry: str,
    keywords: list[str],
    api_key: str,
) -> list[str]:
    """Search Apollo for companies matching industry/keywords."""
    payload = {
        "page": 1,
        "per_page": 25,
    }

    if industry:
        payload["organization_industry_tag_ids"] = []
        payload["q_organization_keyword_tags"] = keywords if keywords else []
        # Use industry as a keyword fallback
        if not keywords and industry:
            payload["q_organization_keyword_tags"] = [industry]

    try:
        resp = requests.post(
            f"{BASE_URL}/mixed_companies/search",
            headers={"Content-Type": "application/json", "Cache-Control": "no-cache", "X-Api-Key": api_key},
            json=payload,
            timeout=30,
        )
        log.info("Apollo search status: %d", resp.status_code)
        if resp.status_code != 200:
            log.warning("Apollo search failed: %s", resp.text[:300])
            return []

        data = resp.json()
        companies = data.get("organizations", []) or data.get("accounts", []) or []

        domains = []
        seen = set()
        for c in companies:
            domain = (
                c.get("primary_domain") or
                c.get("website_url", "").replace("https://", "").replace("http://", "").replace("www.", "").split("/")[0]
            ).strip().lower()
            if domain and domain not in seen and domain != seed_domain:
                seen.add(domain)
                domains.append(domain)
                log.debug("  Found: %s (%s)", domain, c.get("name", ""))

        log.info("Apollo: %d lookalike domains found", len(domains))
        return domains

    except Exception as e:
        log.error("Apollo search exception: %s", e)
        return []