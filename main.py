"""
Cold Outreach Pipeline
======================
Usage: python main.py <seed_domain>

Stages:
  1. Apollo.io  — find lookalike companies
  2. Prospeo    — find decision-makers + emails
  3. Brevo      — send personalized outreach emails
"""

import sys
import logging
from config import load_config
from stage1_ocean import find_lookalikes
from stage2_prospeo import find_contacts
from stage3_brevo import send_outreach

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)


def safety_checkpoint(contacts):
    print("\n" + "=" * 60)
    print("  SAFETY CHECKPOINT — Review before emails fire")
    print("=" * 60)
    print(f"  Contacts ready to email : {len(contacts)}")
    print()
    for i, c in enumerate(contacts, 1):
        print(f"  {i:>3}. {c.get('name', 'Unknown'):30s}  {c.get('email', 'no email')}")
    print()
    answer = input("  Proceed and send all emails? [y/N]: ").strip().lower()
    return answer == "y"


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <seed_domain>")
        sys.exit(1)

    seed_domain = sys.argv[1].strip().lower()
    log.info("Pipeline starting — seed domain: %s", seed_domain)
    cfg = load_config()

    log.info("Stage 1 / Apollo.io — finding lookalike companies …")
    domains = find_lookalikes(seed_domain, cfg["APOLLO_API_KEY"])
    if not domains:
        log.error("Stage 1 returned no domains. Aborting.")
        sys.exit(1)
    log.info("Stage 1 done — %d domains found", len(domains))

    log.info("Stage 2 / Prospeo — finding decision-makers + emails …")
    contacts = find_contacts(domains, cfg["PROSPEO_API_KEY"])
    if not contacts:
        log.error("Stage 2 returned no contacts. Aborting.")
        sys.exit(1)
    log.info("Stage 2 done — %d contacts found", len(contacts))

    if not safety_checkpoint(contacts):
        log.info("Aborted by user at safety checkpoint.")
        sys.exit(0)

    log.info("Stage 3 / Brevo — sending outreach emails …")
    sent, failed = send_outreach(contacts, cfg)
    log.info("Stage 3 done — %d sent, %d failed", sent, failed)

    print("\n✓ Pipeline complete.")
    print(f"  Sent: {sent}   Failed: {failed}")

if __name__ == "__main__":
    main()