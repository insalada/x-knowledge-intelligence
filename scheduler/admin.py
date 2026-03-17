"""Minimal admin API for the scheduler.

Exposes two endpoints:
  POST /session/refresh   — upload a new x_session.json (replaces the stored one)
  GET  /session/status    — check whether a valid session file exists

Protected by a static API key passed in the X-API-Key header.

Run locally:
    uvicorn scheduler.admin:app --host 0.0.0.0 --port 8004 --reload

Refresh the session from the command line:
    curl -X POST http://localhost:8004/session/refresh \\
         -H "X-API-Key: changeme" \\
         -F "file=@scheduler/x_session.json"
"""

from __future__ import annotations

import json
from pathlib import Path

import structlog
from fastapi import Depends, FastAPI, HTTPException, Security, UploadFile
from fastapi.security import APIKeyHeader

from scheduler.config import settings

logger = structlog.get_logger()

app = FastAPI(title="Scheduler Admin", docs_url="/docs", redoc_url=None)

_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)


def _require_api_key(key: str = Security(_api_key_header)) -> str:
    if key != settings.admin_api_key:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return key


@app.post("/session/refresh", summary="Replace the stored X session cookies")
async def refresh_session(
    file: UploadFile,
    _: str = Depends(_require_api_key),
) -> dict:
    """Accept a JSON file containing Playwright cookies and persist it.

    The scraper will load this file on the next run instead of attempting
    a fresh login.
    """
    raw = await file.read()
    try:
        cookies: list = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=422, detail=f"Invalid JSON: {exc}") from exc

    path = Path(settings.session_storage_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cookies, indent=2))

    logger.info("session_refreshed", path=str(path), cookies=len(cookies))
    return {"status": "ok", "cookies_count": len(cookies), "path": str(path)}


@app.get("/session/status", summary="Check whether a valid session file exists")
async def session_status(_: str = Depends(_require_api_key)) -> dict:
    path = Path(settings.session_storage_path)
    if not path.exists():
        return {"status": "missing"}
    try:
        cookies = json.loads(path.read_text())
        return {"status": "ok", "cookies_count": len(cookies), "path": str(path)}
    except Exception as exc:
        return {"status": "corrupt", "error": str(exc)}
