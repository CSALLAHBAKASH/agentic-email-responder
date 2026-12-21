import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from typing import Optional

from dotenv import load_dotenv

load_dotenv(override=True)

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent.agent import run_agent_on_email
from agent.gmail_client import (
    OAuthConfigurationError,
    fetch_unread_emails,
    get_gmail_service,
    send_reply,
)
from database import get_connection, init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("email_responder")

APP_TITLE = "Agentic Email Responder API"
APP_VERSION = "1.0.0"
VOICE_SAMPLE = os.getenv("VOICE_SAMPLE", "")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")

_sync_lock = asyncio.Lock()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await asyncio.to_thread(init_db)
    yield


app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        FRONTEND_URL,
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_methods=["*"],
    allow_headers=["*"],
)


class ApproveRequest(BaseModel):
    draft_text: str


def email_to_dict(row) -> dict:
    return {
        "id": row["id"],
        "gmail_id": row["gmail_id"],
        "thread_id": row["thread_id"],
        "sender": row["sender"],
        "subject": row["subject"],
        "body": row["body"],
        "category": row["category"],
        "category_confidence": row["category_confidence"],
        "is_urgent": bool(row["is_urgent"]) if row["is_urgent"] is not None else None,
        "urgency_reason": row["urgency_reason"],
        "draft_text": row["draft_text"],
        "status": row["status"],
        "synced_at": row["synced_at"],
    }


def _get_existing_gmail_ids() -> set[str]:
    with get_connection() as conn:
        return {r["gmail_id"] for r in conn.execute("SELECT gmail_id FROM emails")}


def _save_processed_email(email: dict, result: dict) -> bool:
    category = result.get("category") or {}
    urgent = result.get("urgent") or {}
    draft = result.get("draft") or {}

    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT OR IGNORE INTO emails
               (gmail_id, thread_id, sender, subject, body, category,
                category_confidence, is_urgent, urgency_reason, draft_text)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                email["gmail_id"],
                email["thread_id"],
                email["sender"],
                email["subject"],
                email["body"],
                category.get("category"),
                category.get("confidence"),
                int(urgent.get("is_urgent", False)),
                urgent.get("reason"),
                draft.get("draft_text"),
            ),
        )
        email_id = cursor.lastrowid
        if not email_id:
            return False

        for step in result.get("trace", []):
            conn.execute(
                """INSERT INTO agent_trace (email_id, step_number, tool_name, tool_input, tool_output)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    email_id,
                    step["step"],
                    step["tool"],
                    json.dumps(step["input"]),
                    json.dumps(step["output"]),
                ),
            )
        return True


@app.get("/", tags=["Meta"])
async def root():
    return {
        "app": APP_TITLE,
        "version": APP_VERSION,
        "status": "running",
        "docs": {
            "swagger": "/docs",
            "redoc": "/redoc",
            "openapi": "/openapi.json",
        },
        "endpoints": [
            {"method": "GET", "path": "/", "description": "API metadata and available routes"},
            {"method": "GET", "path": "/api/health", "description": "Service health check"},
            {"method": "POST", "path": "/api/sync", "description": "Fetch unread Gmail messages and triage with agent"},
            {"method": "GET", "path": "/api/emails", "description": "List triaged emails with optional filters"},
            {"method": "GET", "path": "/api/emails/{email_id}", "description": "Get single email details and agent trace"},
            {"method": "POST", "path": "/api/emails/{email_id}/approve", "description": "Approve draft and send Gmail reply"},
            {"method": "POST", "path": "/api/emails/{email_id}/dismiss", "description": "Dismiss email without replying"},
        ],
    }


@app.get("/api/health", tags=["Meta"])
async def health():
    return {"status": "ok", "version": APP_VERSION}


@app.post("/api/sync", tags=["Sync"])
async def sync_inbox(max_results: int = Query(default=5, ge=1, le=25)):
    if _sync_lock.locked():
        raise HTTPException(status_code=409, detail="Sync already in progress")

    async with _sync_lock:
        logger.info("Connecting to Gmail service...")
        try:
            service = await asyncio.to_thread(get_gmail_service)
        except OAuthConfigurationError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

        logger.info("Fetching up to %d unread emails...", max_results)
        emails = await asyncio.to_thread(fetch_unread_emails, service, max_results=max_results)
        logger.info("Fetched %d unread emails.", len(emails))

        existing = await asyncio.to_thread(_get_existing_gmail_ids)
        synced, skipped, failed = [], [], []

        for idx, email in enumerate(emails, 1):
            if email["gmail_id"] in existing:
                skipped.append(email["gmail_id"])
                continue

            logger.info("[%d/%d] Running agent on: %s", idx, len(emails), email["subject"])
            try:
                result = await run_agent_on_email(
                    email["subject"], email["body"], VOICE_SAMPLE
                )
            except Exception as exc:
                logger.exception("Agent failed for email %s", email["gmail_id"])
                failed.append({"gmail_id": email["gmail_id"], "error": str(exc)})
                if "429" in str(exc) or "RESOURCE_EXHAUSTED" in str(exc):
                    logger.warning("Rate limit hit; stopping remaining sync batch early.")
                    break
                continue

            inserted = await asyncio.to_thread(_save_processed_email, email, result)
            if inserted:
                synced.append(email["gmail_id"])
                existing.add(email["gmail_id"])
            else:
                skipped.append(email["gmail_id"])

            if idx < len(emails):
                await asyncio.sleep(15)

        logger.info(
            "Sync complete: synced=%d, skipped=%d, failed=%d",
            len(synced),
            len(skipped),
            len(failed),
        )
        return {"synced": len(synced), "skipped": len(skipped), "failed": failed}


@app.get("/api/emails", tags=["Emails"])
async def list_emails(
    status: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    urgent_only: bool = Query(default=False),
):
    def _query():
        clauses, params = [], []
        if status:
            clauses.append("status = ?")
            params.append(status)
        if category:
            clauses.append("category = ?")
            params.append(category)
        if urgent_only:
            clauses.append("is_urgent = 1")

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        query = f"""
            SELECT * FROM emails {where}
            ORDER BY is_urgent DESC, synced_at DESC
        """
        with get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
        return [email_to_dict(r) for r in rows]

    return await asyncio.to_thread(_query)


@app.get("/api/emails/{email_id}", tags=["Emails"])
async def get_email(email_id: int):
    def _query():
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
            if row is None:
                return None
            trace_rows = conn.execute(
                "SELECT * FROM agent_trace WHERE email_id = ? ORDER BY step_number",
                (email_id,),
            ).fetchall()

        return {
            **email_to_dict(row),
            "trace": [
                {
                    "step": t["step_number"],
                    "tool": t["tool_name"],
                    "input": json.loads(t["tool_input"]),
                    "output": json.loads(t["tool_output"]),
                }
                for t in trace_rows
            ],
        }

    data = await asyncio.to_thread(_query)
    if data is None:
        raise HTTPException(status_code=404, detail="Email not found")
    return data

@app.post("/api/emails/{email_id}/approve", tags=["Emails"])
async def approve_email(email_id: int, body: ApproveRequest):
    def _get_email_for_approval():
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM emails WHERE id = ?", (email_id,)).fetchone()
            return dict(row) if row is not None else None

    email_data = await asyncio.to_thread(_get_email_for_approval)
    if email_data is None:
        raise HTTPException(status_code=404, detail="Email not found")
    if email_data["status"] == "sent":
        raise HTTPException(status_code=409, detail="Already sent")

    try:
        service = await asyncio.to_thread(get_gmail_service)
    except OAuthConfigurationError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    try:
        await asyncio.to_thread(
            send_reply,
            service,
            thread_id=email_data["thread_id"],
            to=email_data["sender"],
            subject=email_data["subject"],
            body=body.draft_text,
            in_reply_to_message_id=email_data.get("message_id") or email_data["gmail_id"],
        )
    except Exception as exc:
        logger.exception("Failed to send reply for email %d", email_id)
        raise HTTPException(status_code=502, detail=f"Failed to send email: {exc}") from exc

    def _mark_sent():
        with get_connection() as conn:
            conn.execute(
                "UPDATE emails SET status = 'sent', draft_text = ? WHERE id = ?",
                (body.draft_text, email_id),
            )

    await asyncio.to_thread(_mark_sent)
    return {"status": "sent"}


@app.post("/api/emails/{email_id}/dismiss", tags=["Emails"])
async def dismiss_email(email_id: int):
    def _mark_dismissed() -> bool:
        with get_connection() as conn:
            row = conn.execute("SELECT id FROM emails WHERE id = ?", (email_id,)).fetchone()
            if row is None:
                return False
            conn.execute("UPDATE emails SET status = 'dismissed' WHERE id = ?", (email_id,))
            return True

    updated = await asyncio.to_thread(_mark_dismissed)
    if not updated:
        raise HTTPException(status_code=404, detail="Email not found")
    return {"status": "dismissed"}
