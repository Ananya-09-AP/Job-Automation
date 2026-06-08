"""
Stage 4 — Brevo (formerly Sendinblue)
======================================
Send personalized outreach emails to each verified contact.

API docs: https://developers.brevo.com
Auth: api-key header
Endpoint: POST /v3/smtp/email
"""

import logging
import time
import requests

log = logging.getLogger(__name__)

BASE_URL = "https://api.brevo.com/v3"
RATE_LIMIT_PAUSE = 0.5    # seconds between sends (Brevo is generous but be safe)


def send_outreach(contacts: list[dict], cfg: dict) -> tuple[int, int]:
    """
    Send a personalized email to each contact via Brevo.
    Returns (sent_count, failed_count).
    """
    headers = {
        "api-key": cfg["BREVO_API_KEY"],
        "Content-Type": "application/json",
    }

    sent = 0
    failed = 0

    for contact in contacts:
        email = contact.get("email", "").strip()
        if not email:
            log.warning("Skipping contact with no email: %s", contact.get("name"))
            failed += 1
            continue

        subject, html_body = _build_email(contact)

        payload = {
            "sender": {
                "name": cfg["SENDER_NAME"],
                "email": cfg["SENDER_EMAIL"],
            },
            "to": [{"email": email, "name": contact.get("name", "")}],
            "subject": subject,
            "htmlContent": html_body,
        }

        log.debug("Brevo: sending to %s <%s> …", contact.get("name"), email)
        try:
            _send_with_retry(payload, headers)
            log.info("  ✓ Sent → %s <%s>", contact.get("name", "?"), email)
            sent += 1
        except requests.HTTPError as e:
            log.warning("  ✗ Failed → %s: %s", email, e)
            failed += 1
        except Exception as e:
            log.warning("  ✗ Unexpected error → %s: %s", email, e)
            failed += 1

        time.sleep(RATE_LIMIT_PAUSE)

    return sent, failed


def _build_email(contact: dict) -> tuple[str, str]:
    """
    Build a personalized subject line and HTML email body.
    Personalizes on: first name, title, company domain.
    """
    first_name = (contact.get("name") or "there").split()[0]
    title = contact.get("title") or "your role"
    domain = contact.get("company_domain") or "your company"
    company_name = domain.split(".")[0].capitalize()

    subject = f"Quick question for {company_name}'s {title.split()[0]} team"

    html_body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; font-size: 15px; color: #222; line-height: 1.6;">
      <p>Hi {first_name},</p>

      <p>
        I came across {company_name} while researching companies doing interesting work
        in your space — and it caught my attention right away.
      </p>

      <p>
        I'm reaching out because we help teams like yours cut the manual work out of
        their sales and growth workflows. Most of our customers see meaningful time
        savings within the first two weeks.
      </p>

      <p>
        Given your focus at {company_name}, I think there's a real fit here — would you
        be open to a 15-minute call this week or next to see if it makes sense?
      </p>

      <p>
        No pitch deck, just a quick conversation. Happy to work around your schedule.
      </p>

      <p>
        Best,<br/>
        <strong>[YOUR NAME]</strong><br/>
        [YOUR TITLE] · [YOUR COMPANY]<br/>
        [YOUR PHONE / CALENDLY LINK]
      </p>
    </body>
    </html>
    """

    return subject, html_body


def _send_with_retry(payload: dict, headers: dict, retries: int = 3) -> None:
    """POST to Brevo with retry on rate limit."""
    for attempt in range(1, retries + 1):
        resp = requests.post(
            f"{BASE_URL}/smtp/email",
            headers=headers,
            json=payload,
            timeout=30,
        )
        if resp.status_code == 429:
            wait = 5 * attempt
            log.warning("Rate limited by Brevo — waiting %ds …", wait)
            time.sleep(wait)
            continue
        resp.raise_for_status()
        return
    resp.raise_for_status()
