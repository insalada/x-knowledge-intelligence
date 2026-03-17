"""One-time helper: open a real browser, let you log into X manually,
then save the session cookies locally and optionally push them to the
running admin API (useful when refreshing a remote production session).

Usage:
    # Save locally only:
    python -m scheduler.save_session

    # Save locally AND push to remote admin API:
    python -m scheduler.save_session --push https://your-app.com
"""

from __future__ import annotations

import argparse

from x_scraper import refresh_session

from scheduler.config import settings

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Capture and save an X browser session.")
    parser.add_argument(
        "--push",
        metavar="ADMIN_URL",
        help="Also push the session to the admin API at this base URL (e.g. https://your-app.com)",
    )
    args = parser.parse_args()
    refresh_session(push_url=args.push, api_key=settings.admin_api_key)
