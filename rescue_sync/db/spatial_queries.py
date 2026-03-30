# =============================================================================
# db/spatial_queries.py — PostGIS nearest-neighbour queries
# =============================================================================
# Uses ST_DistanceSphere for accurate great-circle distance in METERS between
# WGS-84 points, without the overhead of geography casting.
# =============================================================================

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import List

from geoalchemy2.functions import ST_DistanceSphere, ST_MakePoint
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import RescueResource

logger = logging.getLogger(__name__)


# ── Result data class ────────────────────────────────────────────────────────
@dataclass
class NearbyResource:
    """
    A rescue resource enriched with its distance from the query point.

    Attributes
    ----------
    id : int
        Primary key.
    name : str
        Display name.
    category : str
        One of: emergency_vet, ngo, specialist.
    phone : str | None
        Contact number.
    maps_link : str | None
        Google Maps URL.
    is_24_7 : bool
        24/7 availability flag.
    distance_km : float
        Great-circle distance from the query point, in **kilometres**.
    """
    id: int
    name: str
    category: str
    phone: str | None
    maps_link: str | None
    is_24_7: bool
    distance_km: float


# ── Core query ───────────────────────────────────────────────────────────────
async def get_nearest_resources(
    db: AsyncSession,
    lat: float,
    lon: float,
    limit: int = 3,
) -> List[NearbyResource]:
    """
    Return the ``limit`` closest rescue resources to the given coordinates.

    Parameters
    ----------
    db : AsyncSession
        Active database session.
    lat : float
        Latitude of the query point (WGS-84).
    lon : float
        Longitude of the query point (WGS-84).
    limit : int
        Maximum number of results (default 3).

    Returns
    -------
    list[NearbyResource]
        Ordered by ascending distance.

    Notes
    -----
    ``ST_DistanceSphere`` computes the great-circle distance between two
    WGS-84 points and returns the result in **meters**.  We divide by 1000
    to present the result in **kilometres**.

    The query point is constructed inline with ``ST_MakePoint(lon, lat)``
    — note the (longitude, latitude) order required by PostGIS.
    """
    # Build a reference POINT from the user's coordinates
    user_point = ST_MakePoint(lon, lat)

    # Distance in meters via ST_DistanceSphere (great-circle approximation)
    distance_expr = ST_DistanceSphere(
        RescueResource.location,
        user_point,
    ).label("distance_m")

    stmt = (
        select(
            RescueResource,
            distance_expr,
        )
        .order_by(distance_expr.asc())
        .limit(limit)
    )

    logger.info(
        "🔍 Querying %d nearest resources to (%.6f, %.6f)",
        limit, lat, lon,
    )

    result = await db.execute(stmt)
    rows = result.all()

    resources: List[NearbyResource] = []
    for row in rows:
        resource: RescueResource = row[0]
        distance_m: float = row[1]

        resources.append(
            NearbyResource(
                id=resource.id,
                name=resource.name,
                category=resource.category,
                phone=resource.phone,
                maps_link=resource.maps_link,
                is_24_7=resource.is_24_7,
                distance_km=round(distance_m / 1000, 2),
            )
        )

    logger.info(
        "✅ Found %d resources (closest: %s at %.2f km)",
        len(resources),
        resources[0].name if resources else "N/A",
        resources[0].distance_km if resources else 0.0,
    )

    return resources
