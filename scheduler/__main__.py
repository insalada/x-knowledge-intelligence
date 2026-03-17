"""Unified CLI for the scheduler package.

Usage:
    python -m scheduler scrape --username elonmusk
    python -m scheduler scrape --username elonmusk --username sama
    python -m scheduler refresh-session
    python -m scheduler refresh-session --push https://your-app.com
"""

from __future__ import annotations

import argparse
import logging
import sys

import structlog


def _configure_logging(debug: bool = False) -> None:
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(level=level)
    # Suppress noisy DEBUG output from low-level HTTP libraries
    for noisy in ("httpcore", "httpx", "urllib3", "asyncio"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    structlog.configure(
        wrapper_class=structlog.make_filtering_bound_logger(level),
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(),
        ],
    )


def cmd_scrape(args: argparse.Namespace) -> None:
    from scheduler.scraper import run_scraper

    run_scraper(username=args.username)


def cmd_refresh_session(args: argparse.Namespace) -> None:
    from scheduler.config import settings
    from x_scraper import refresh_session

    refresh_session(push_url=args.push, api_key=settings.admin_api_key)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="python -m scheduler",
        description="X-RAG scheduler — scrape accounts or refresh the X session.",
    )
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    sub = parser.add_subparsers(dest="command", required=True)

    # --- scrape ---
    scrape_p = sub.add_parser("scrape", help="Scrape posts and store them in Qdrant")
    scrape_p.add_argument(
        "--username", "-u",
        metavar="USERNAME",
        default=None,
        help="X username to scrape (overrides TARGET_USERNAME env var)",
    )

    # --- refresh-session ---
    session_p = sub.add_parser("refresh-session", help="Capture and save an X browser session")
    session_p.add_argument(
        "--push",
        metavar="ADMIN_URL",
        default=None,
        help="Also push the session to the admin API at this base URL",
    )

    args = parser.parse_args()
    _configure_logging(debug=args.debug)

    if args.command == "scrape":
        cmd_scrape(args)
    elif args.command == "refresh-session":
        cmd_refresh_session(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
