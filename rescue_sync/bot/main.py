# =============================================================================
# bot/main.py — FastAPI application and Telegram webhook endpoint
# =============================================================================
# This is the entry point for the RescuE-Sync backend.  It exposes:
#   GET  /          → health-check
#   POST /webhook   → receives Telegram Update JSON payloads
#
# Run locally with:
#   uvicorn bot.main:app --reload
# =============================================================================

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Any, Dict

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from bot.handlers import process_update

# ── Load environment variables from .env ─────────────────────────────────────
load_dotenv()

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ── Lifespan: manage the shared httpx.AsyncClient ───────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Create a single long-lived httpx.AsyncClient on startup and close it on
    shutdown.  Every outbound call to the Telegram API reuses this client,
    avoiding per-request connection overhead.
    """
    logger.info("🚀 Starting RescuE-Sync bot server …")
    app.state.http_client = httpx.AsyncClient(timeout=30.0)
    yield
    await app.state.http_client.aclose()
    logger.info("🛑 RescuE-Sync bot server shut down.")


# ── FastAPI application ─────────────────────────────────────────────────────
app = FastAPI(
    title="RescuE-Sync Bot",
    description="Location-based Telegram bot for finding 24/7 vets, NGOs, and animal clinics in India.",
    version="0.1.0",
    lifespan=lifespan,
)


# ── Routes ───────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def health_check() -> Dict[str, str]:
    """Simple liveness probe."""
    return {"status": "ok", "service": "rescue-sync"}


@app.post("/webhook", tags=["Telegram"])
async def telegram_webhook(request: Request) -> JSONResponse:
    """
    Receive an Update object from the Telegram Bot API.

    Telegram sends a JSON payload for every event (message, callback, etc.).
    We hand it off to the handler layer which decides what to do with it.
    """
    try:
        update: Dict[str, Any] = await request.json()
        logger.info("📩 Incoming update: update_id=%s", update.get("update_id"))

        # Delegate all business logic to the handler layer
        await process_update(update, request.app.state.http_client)

    except Exception:
        # Never return a 5xx to Telegram — it would trigger retries.
        logger.exception("❌ Error processing Telegram update")

    return JSONResponse(content={"status": "ok"}, status_code=200)
