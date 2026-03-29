# =============================================================================
# bot/handlers.py — Core logic: parse Telegram updates and route responses
# =============================================================================
# This module is the "brain" of Phase 1.  It inspects incoming Telegram
# Update dicts, detects Location payloads, extracts coordinates, and
# echoes them back to the user via telegram_api.send_message().
# =============================================================================

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import httpx

from bot.telegram_api import send_message

logger = logging.getLogger(__name__)


# ── Main entry point ─────────────────────────────────────────────────────────
async def process_update(update: Dict[str, Any], client: httpx.AsyncClient) -> None:
    """
    Process a single Telegram Update.

    Currently handles:
      • Location messages  → echoes lat/lng back to the user.
      • Everything else    → sends a help prompt asking for a location.

    Parameters
    ----------
    update : dict
        Raw Telegram Update JSON (already deserialised).
    client : httpx.AsyncClient
        Shared HTTP client for outbound Telegram API calls.
    """
    message: Optional[Dict[str, Any]] = update.get("message")

    if message is None:
        # Could be an edited_message, callback_query, etc. — ignore for now.
        logger.debug("⏭️  Update %s has no 'message' key — skipping.", update.get("update_id"))
        return

    chat_id: int = message["chat"]["id"]
    first_name: str = message.get("from", {}).get("first_name", "Rescuer")

    # ── Location payload ─────────────────────────────────────────────────
    location: Optional[Dict[str, Any]] = message.get("location")

    if location is not None:
        await _handle_location(client, chat_id, first_name, location)
    else:
        await _handle_text_or_other(client, chat_id, first_name)


# ── Private handlers ─────────────────────────────────────────────────────────
async def _handle_location(
    client: httpx.AsyncClient,
    chat_id: int,
    first_name: str,
    location: Dict[str, Any],
) -> None:
    """Extract lat/lng from a Location message and echo it back."""
    latitude: float = location["latitude"]
    longitude: float = location["longitude"]

    logger.info(
        "📍 Location from %s (chat %s): lat=%s, lng=%s",
        first_name, chat_id, latitude, longitude,
    )

    reply_text = (
        f"📍 <b>Location received!</b>\n\n"
        f"Hey <b>{first_name}</b>, I got your coordinates:\n"
        f"• <b>Latitude:</b>  <code>{latitude}</code>\n"
        f"• <b>Longitude:</b> <code>{longitude}</code>\n\n"
        f"🔍 Searching for the nearest 24/7 vets and NGOs…\n"
        f"<i>(Full results coming in Phase 4!)</i>"
    )

    await send_message(client, chat_id, reply_text)


async def _handle_text_or_other(
    client: httpx.AsyncClient,
    chat_id: int,
    first_name: str,
) -> None:
    """Reply with a help message when the user sends anything other than a location."""
    help_text = (
        f"👋 Hey <b>{first_name}</b>!\n\n"
        f"I'm <b>RescuE-Sync</b> — your emergency animal-rescue assistant.\n\n"
        f"📌 <b>Share your location</b> (tap the 📎 attachment icon → Location) "
        f"and I'll find the nearest 24/7 vets, NGOs, and animal clinics for you!\n\n"
        f"<i>Powered by PostGIS 🌍</i>"
    )

    await send_message(client, chat_id, help_text)
