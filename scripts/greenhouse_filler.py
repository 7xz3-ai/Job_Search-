"""
Phase 2 — Greenhouse ATS Form Filler

Uses Playwright to open a Greenhouse job application page, map your
user_profile.json data to the standard form fields, fill them in,
and STOP right before clicking Submit.

Usage:
    python scripts/greenhouse_filler.py [URL]

If no URL is given, a placeholder Greenhouse URL is used.
"""

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout

PROFILE_PATH = Path(__file__).resolve().parent.parent / "user_profile.json"

DEFAULT_URL = "https://boards.greenhouse.io/example/jobs/0000000"

# Standard Greenhouse field selectors.
# Greenhouse renders input IDs like #first_name, #last_name, etc.
FIELD_MAP = {
    "#first_name":  "first_name",
    "#last_name":   "last_name",
    "#email":       "email",
    "#phone":       "phone",
    "#job_application_location": "location",
}

LINKEDIN_SELECTORS = [
    "input[name*='linkedin' i]",
    "input[placeholder*='linkedin' i]",
    "input[id*='linkedin' i]",
    "input[aria-label*='linkedin' i]",
]


def extract_fields(profile: dict) -> dict:
    """Flatten the profile JSON into the values the form needs."""
    info = profile["user"]["personal_info"]
    parts = info["name"].split(maxsplit=1)
    return {
        "first_name": parts[0],
        "last_name": parts[1] if len(parts) > 1 else "",
        "email": info["email"],
        "phone": info["phone"],
        "linkedin": info["linkedin"],
        "location": "London, UK",
    }


def fill_greenhouse(url: str, fields: dict, *, headless: bool = False):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=headless)
        page = browser.new_page()

        print(f"[filler] Navigating to {url} …")
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=30_000)
        except PwTimeout:
            print("ERROR: Page load timed out.")
            browser.close()
            return

        page.wait_for_timeout(2000)

        for selector, key in FIELD_MAP.items():
            try:
                el = page.query_selector(selector)
                if el:
                    el.click()
                    el.fill(fields[key])
                    print(f"  Filled {selector} → {fields[key]}")
                else:
                    print(f"  SKIP  {selector} (not found on page)")
            except Exception as exc:
                print(f"  ERROR filling {selector}: {exc}")

        linkedin_filled = False
        for sel in LINKEDIN_SELECTORS:
            try:
                el = page.query_selector(sel)
                if el:
                    el.click()
                    el.fill(fields["linkedin"])
                    print(f"  Filled LinkedIn ({sel}) → {fields['linkedin']}")
                    linkedin_filled = True
                    break
            except Exception as exc:
                print(f"  ERROR filling LinkedIn ({sel}): {exc}")
        if not linkedin_filled:
            print("  SKIP  LinkedIn field (not found on page)")

        resume_input = page.query_selector("input[type='file']")
        if resume_input:
            print("  NOTE  Resume upload field detected — skipping (no file path configured)")
        else:
            print("  SKIP  Resume upload (not found)")

        print("\n[filler] All fields filled. NOT clicking Submit.")
        print("[filler] Review the form in the browser, then close it manually.")

        page.wait_for_timeout(60_000)
        browser.close()


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    profile = json.loads(PROFILE_PATH.read_text())
    fields = extract_fields(profile)

    print("[filler] Extracted fields:")
    for k, v in fields.items():
        print(f"  {k}: {v}")
    print()

    fill_greenhouse(url, fields, headless=False)


if __name__ == "__main__":
    main()
