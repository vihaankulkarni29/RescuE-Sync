# =============================================================================
# db/models.py — SQLAlchemy / GeoAlchemy2 table definitions
# =============================================================================
# Defines the `rescue_resources` table that stores vets, NGOs, and specialist
# clinics with PostGIS POINT geometry for spatial lookups.
# =============================================================================

from __future__ import annotations

import enum

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, Enum, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# ── Declarative base ─────────────────────────────────────────────────────────
class Base(DeclarativeBase):
    """Base class for all ORM models in the project."""
    pass


# ── Category enum ────────────────────────────────────────────────────────────
class ResourceCategory(str, enum.Enum):
    """Allowed resource categories."""
    EMERGENCY_VET = "emergency_vet"
    NGO = "ngo"
    SPECIALIST = "specialist"


# ── The unified resource table ───────────────────────────────────────────────
class RescueResource(Base):
    """
    A single rescue resource — vet, NGO, or specialist clinic.

    The ``location`` column stores a WGS-84 (SRID 4326) POINT geometry,
    enabling sub-millisecond spatial lookups via PostGIS indexes.

    Example insert (raw SQL for reference)::

        INSERT INTO rescue_resources (name, category, phone, maps_link, is_24_7, location)
        VALUES (
            'Mumbai Animal Aid',
            'ngo',
            '+91-98765-43210',
            'https://maps.google.com/?q=19.076,72.8777',
            true,
            ST_SetSRID(ST_MakePoint(72.8777, 19.076), 4326)   -- (lon, lat)
        );
    """

    __tablename__ = "rescue_resources"

    # ── Columns ──────────────────────────────────────────────────────────
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc="Auto-incrementing primary key.",
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc="Display name of the resource (e.g. clinic or NGO name).",
    )

    category: Mapped[str] = mapped_column(
        Enum(ResourceCategory, name="resource_category", create_constraint=True),
        nullable=False,
        doc="One of: emergency_vet, ngo, specialist.",
    )

    phone: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
        doc="Contact phone number (Indian mobile or landline).",
    )

    maps_link: Mapped[str | None] = mapped_column(
        String(512),
        nullable=True,
        doc="Google Maps URL for quick navigation.",
    )

    is_24_7: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        doc="Whether the resource operates around the clock.",
    )

    location: Mapped[str] = mapped_column(
        Geometry(geometry_type="POINT", srid=4326),
        nullable=False,
        doc="PostGIS POINT geometry — ST_MakePoint(longitude, latitude).",
    )

    # ── Repr ─────────────────────────────────────────────────────────────
    def __repr__(self) -> str:
        return (
            f"<RescueResource id={self.id} name={self.name!r} "
            f"category={self.category}>"
        )
