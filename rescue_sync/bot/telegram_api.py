# =============================================================================
# bot/telegram_api.py — Async helpers for sending messages via Telegram API
# =============================================================================
# All outbound communication with Telegram flows through this module.
# We use httpx.AsyncClient (shared via app state) for non-blocking HTTP calls.
# =============================================================================

from __future__ import annotations

import logging
import os
from typing import Any, Dict, Optional

import httpx

logger = logging.getLogger(__name__)

# ── Telegram API base URL ────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_API_BASE: str = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


# ── Public helpers ───────────────────────────────────────────────────────────
async def send_message(
    client: httpx.AsyncClient,
    chat_id: int,
    text: str,
    parse_mode: Optional[str] = "HTML",
) -> Dict[str, Any]:
    """
    Send a text message to a Telegram chat.

    Parameters
    ----------
    client : httpx.AsyncClient
        The shared HTTP client (from app.state.http_client).
    chat_id : int
        Telegram chat ID to send the message to.
    text : str
        The message body.  Supports HTML formatting by default.
    parse_mode : str | None
        Telegram parse mode — "HTML", "Markdown", or None for plain text.

    Returns
    -------
    dict
        The parsed JSON response from the Telegram API.
    """
    url = f"{TELEGRAM_API_BASE}/sendMessage"
    payload: Dict[str, Any] = {
        "chat_id": chat_id,
        "text": text,
    }

    if parse_mode:
        payload["parse_mode"] = parse_mode

    logger.info("📤 Sending message to chat_id=%s", chat_id)

    try:
        response = await client.post(url, json=payload)
        response.raise_for_status()
        data: Dict[str, Any] = response.json()
        logger.info("✅ Message delivered (message_id=%s)", data.get("result", {}).get("message_id"))
        return data

    except httpx.HTTPStatusError as exc:
        logger.error(
            "❌ Telegram API error: %s — %s",
            exc.response.status_code,
            exc.response.text,
        )
        raise

    except httpx.RequestError as exc:
        logger.error("❌ Network error sending message: %s", exc)
        raise
