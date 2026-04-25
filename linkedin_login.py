"""
LinkedIn Login Helper — run this ONCE to save your LinkedIn session cookies.
Opens a real browser window. You log in manually, then cookies are saved
to linkedin_cookies.json for the scraper to reuse.

Usage:
    python linkedin_login.py
"""

import json
import os
from playwright.sync_api import sync_playwright

COOKIE_FILE = os.path.join(os.path.dirname(__file__), "linkedin_cookies.json")


def main():
    print("=" * 50)
    print("  LinkedIn Login - MorningPulse")
    print("=" * 50)
    print()
    print("A browser window will open to LinkedIn.")
    print("Log in with your account, then come back here.")
    print()

    with sync_playwright() as p:
        # Launch visible browser (NOT headless) so user can log in
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1280, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0.0.0 Safari/537.36"
            ),
        )
        page = context.new_page()
        page.goto("https://www.linkedin.com/login")

        print("Waiting for you to log in...")
        print("(The script will detect when you reach the feed)")
        print()

        # Wait until the user successfully logs in (feed page loads)
        try:
            page.wait_for_url("**/feed/**", timeout=120000)  # 2 minute timeout
            print("[OK] Login detected! Saving cookies...")
        except Exception:
            # If they land on a different page, still try to save
            print("[WARN] Timeout or unexpected page, attempting to save cookies anyway...")

        # Save cookies
        cookies = context.cookies()
        with open(COOKIE_FILE, "w") as f:
            json.dump(cookies, f, indent=2)

        print(f"[OK] Saved {len(cookies)} cookies to: {COOKIE_FILE}")
        print()
        print("You can close the browser window now.")
        print("The scraper will use these cookies automatically.")

        browser.close()


if __name__ == "__main__":
    main()
