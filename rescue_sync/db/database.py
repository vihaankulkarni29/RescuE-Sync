# =============================================================================
# db/database.py — Async PostgreSQL engine & session management
# =============================================================================
# Uses SQLAlchemy 2.0 async API with asyncpg as the underlying driver.
# The DATABASE_URL from .env must use the "postgresql+asyncpg://" scheme.
# =============================================================================

from __future__ import annotations

import os
from typing import AsyncGenerator

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

# ── Load environment variables ───────────────────────────────────────────────
load_dotenv()

# ── Build the async connection URL ───────────────────────────────────────────
# The .env file stores the URL in psycopg2 format for compatibility.
# We swap the scheme to asyncpg at runtime so the same .env works everywhere.
_raw_url: str = os.getenv("DATABASE_URL", "")
DATABASE_URL: str = _raw_url.replace(
    "postgresql+psycopg2://", "postgresql+asyncpg://"
).replace(
    "postgresql://", "postgresql+asyncpg://"
)

# ── Async engine ─────────────────────────────────────────────────────────────
engine: AsyncEngine = create_async_engine(
    DATABASE_URL,
    echo=False,           # Set True for SQL debug logging
    pool_size=5,          # Connections kept open in the pool
    max_overflow=10,      # Extra connections beyond pool_size under load
    pool_pre_ping=True,   # Verify connections are alive before using them
)

# ── Session factory ──────────────────────────────────────────────────────────
async_session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevent lazy-load after commit (safer for async)
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that yields an AsyncSession and ensures
    it is properly closed after the request completes.

    Usage in a route::

        @app.get("/example")
        async def example(db: AsyncSession = Depends(get_session)):
            ...
    """
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()
