"""Partner A Module: Dynamic obstacle buffer engine & edge-weight penalty matrix.

Implements the proposal's Dynamic Cost Tensor formulation:
    Cost(u, v) = L_(u,v) * (1 + P * (r - d_mid) / r)
and sets Cost(u, v) = inf for complete roadblocks.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Iterable, Tuple

EdgeKey = Tuple[int, int, int]
EARTH_RADIUS_M = 6_371_000.0


@dataclass(frozen=True)
class HazardTypeSpec:
    """Default physical & routing parameters for a named real-world hazard category."""

    name: str
    default_radius_m: float
    default_severity: float
    default_roadblock: bool
    color: str
    fa_icon: str
    description: str


HAZARD_TYPES: Dict[str, HazardTypeSpec] = {
    "Protest / Dharna": HazardTypeSpec(
        name="Protest / Dharna",
        default_radius_m=500.0,
        default_severity=15.0,
        default_roadblock=True,
        color="#C84B31",
        fa_icon="bullhorn",
        description="Sit-in or road blockade (Cost = ∞, hard corridor pruning).",
    ),
    "Riot / Civil Unrest": HazardTypeSpec(
        name="Riot / Civil Unrest",
        default_radius_m=650.0,
        default_severity=20.0,
        default_roadblock=True,
        color="#A62B28",
        fa_icon="exclamation-triangle",
        description="High-risk unsafe zone with wide exclusion buffer (Cost = ∞).",
    ),
    "Flash Flood / Nullah Overflow": HazardTypeSpec(
        name="Flash Flood / Nullah Overflow",
        default_radius_m=450.0,
        default_severity=12.0,
        default_roadblock=False,
        color="#4E8A91",
        fa_icon="tint",
        description="Severe waterlogging — heavy radial cost gradient (P = 12.0).",
    ),
    "Natural Disaster / Landslide": HazardTypeSpec(
        name="Natural Disaster / Landslide",
        default_radius_m=600.0,
        default_severity=18.0,
        default_roadblock=True,
        color="#8C5A3C",
        fa_icon="bolt",
        description="Impassable road due to landslide or earthquake debris (Cost = ∞).",
    ),
    "Accident / Heavy Congestion": HazardTypeSpec(
        name="Accident / Heavy Congestion",
        default_radius_m=300.0,
        default_severity=4.0,
        default_roadblock=False,
        color="#D99B38",
        fa_icon="car",
        description="Slow-moving traffic — soft penalty (P = 4.0), detours if worthwhile.",
    ),
    "VIP Movement / Security Closure": HazardTypeSpec(
        name="VIP Movement / Security Closure",
        default_radius_m=550.0,
        default_severity=16.0,
        default_roadblock=True,
        color="#9E2A2B",
        fa_icon="shield",
        description="VIP protocol convoy or security cordon (Cost = ∞, hard corridor pruning).",
    ),
}


@dataclass(frozen=True)
class Hazard:
    """Represents a circular spatial hazard zone."""

    lat: float
    lon: float
    radius_m: float = 450.0
    severity: float = 10.0  # P >= 1.0
    is_roadblock: bool = False
    label: str = "Hazard"
    hazard_type: str = "Accident / Heavy Congestion"
    location_name: str = "Custom Map Pin"


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle spherical distance between two coordinates in meters."""
    # Convert degree coordinates and deltas to radians
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lam = math.radians(lon2 - lon1)

    # Standard Haversine half-chord formula on a sphere of radius EARTH_RADIUS_M
    sin_dphi = math.sin(d_phi * 0.5)
    sin_dlam = math.sin(d_lam * 0.5)
    a = sin_dphi * sin_dphi + math.cos(phi1) * math.cos(phi2) * sin_dlam * sin_dlam
    # Clamp sqrt(a) to 1.0 to guard against floating-point domain errors in math.asin
    return 2.0 * EARTH_RADIUS_M * math.asin(min(1.0, math.sqrt(a)))


def compute_penalty_map(
    edge_midpoints: Dict[EdgeKey, Tuple[float, float, float]],
    hazards: Iterable[Hazard],
) -> Dict[EdgeKey, float]:
    """Build a sparse overlay dict mapping affected edges (u, v, k) -> dynamic Cost(u, v).

    Does not mutate the base NetworkX graph, allowing instant reset/rerouting.
    When multiple hazards overlap an edge, penalties compound multiplicatively
    (or immediately become inf if any overlapping hazard is a roadblock).
    """
    # Fast exit when no hazards are active (returns empty overlay -> baseline routing)
    hazard_list = list(hazards)
    if not hazard_list:
        return {}

    penalties: Dict[EdgeKey, float] = {}

    # Evaluate every precomputed road edge midpoint against active hazard circles
    for edge_key, (mid_lat, mid_lon, base_len) in edge_midpoints.items():
        effective_cost = base_len
        affected = False

        for hz in hazard_list:
            # Ignore invalid/zero-radius hazards to prevent division by zero
            if hz.radius_m <= 0:
                continue

            # Quick bounding-box pre-filter (~111,320 m per degree latitude)
            # Eliminates >98% of distant edges before calling trigonometric Haversine
            deg_margin = (hz.radius_m / 111_000.0) * 1.25
            if abs(mid_lat - hz.lat) > deg_margin or abs(mid_lon - hz.lon) > deg_margin * 1.3:
                continue

            # Compute exact spherical distance from road midpoint to hazard center
            d_mid = haversine_m(mid_lat, mid_lon, hz.lat, hz.lon)
            if d_mid < hz.radius_m:
                affected = True
                if hz.is_roadblock:
                    # Hard closure: set cost to infinity so A* prunes this branch completely
                    effective_cost = math.inf
                    break
                # Soft radial hazard: peak multiplier (1 + P) at center, decaying smoothly to 1.0 at rim
                p = max(1.0, float(hz.severity))
                multiplier = 1.0 + p * ((hz.radius_m - d_mid) / hz.radius_m)
                # Compound multiplicatively when multiple soft hazards overlap the same edge
                effective_cost *= multiplier

        # Store only affected edges in the sparse overlay dictionary
        if affected:
            penalties[edge_key] = effective_cost

    return penalties
