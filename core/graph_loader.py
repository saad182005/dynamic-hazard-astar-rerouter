"""Partner A Module: Spatial graph extraction, node snapping & local GraphML caching.

Configured for the full driveable road network of the Twin Cities (Islamabad & Rawalpindi, Pakistan).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Sequence, Tuple

import networkx as nx
import numpy as np
import osmnx as ox
from scipy.spatial import cKDTree

# Twin Cities (Islamabad & Rawalpindi) configuration
# Bounding box (west, south, east, north) covering urban Islamabad & Rawalpindi:
# Margalla/F-6/D-12/Bhara Kahu (north) to Saddar/Chaklala/DHA/Bahria Town (south)
TWIN_CITIES_BBOX: Tuple[float, float, float, float] = (72.92, 33.52, 73.18, 33.76)
TWIN_CITIES_PLACES: Tuple[str, ...] = ("Islamabad, Pakistan", "Rawalpindi, Pakistan")
TWIN_CITIES_CENTER: Tuple[float, float] = (33.6550, 73.0650)
DEFAULT_CACHE_PATH = Path(__file__).resolve().parent.parent / "data" / "twin_cities_drive.graphml"

# Backward-compatible aliases
ISLAMABAD_PLACE: str = "Islamabad, Pakistan"
ISLAMABAD_CENTER: Tuple[float, float] = TWIN_CITIES_CENTER

EdgeKey = Tuple[int, int, int]


class NodeSpatialIndex:
    """Fast KD-Tree spatial index for sub-millisecond node snapping across Islamabad & Rawalpindi."""

    def __init__(self, G: nx.MultiDiGraph) -> None:
        # Store OSM node IDs as 64-bit integers so KD-Tree index lookups map back cleanly
        self._node_ids = np.array(list(G.nodes), dtype=np.int64)
        # Extract (latitude, longitude) for every road intersection in the graph
        coords = np.array(
            [(float(G.nodes[n]["y"]), float(G.nodes[n]["x"])) for n in self._node_ids],
            dtype=np.float64,
        )
        # Scale longitude by cos(lat) so 2D Euclidean distance closely matches spherical ground distance
        self._cos_lat = float(np.cos(np.radians(TWIN_CITIES_CENTER[0])))
        scaled = np.column_stack((coords[:, 0], coords[:, 1] * self._cos_lat))
        # Build the C-accelerated KD-Tree once at startup for O(log N) nearest-node queries
        self._tree = cKDTree(scaled)

    def nearest(self, lat: float, lon: float) -> int:
        # Query the KD-Tree using the same cos(lat) scaling and return the closest OSM node ID
        _, idx = self._tree.query([lat, lon * self._cos_lat])
        return int(self._node_ids[idx])


def load_twin_cities_graph(
    cache_path: Path | str = DEFAULT_CACHE_PATH,
    bbox: Tuple[float, float, float, float] = TWIN_CITIES_BBOX,
    force_refresh: bool = False,
) -> nx.MultiDiGraph:
    """Load the merged driveable road network of Islamabad & Rawalpindi from local GraphML cache or OSM.

    Uses a tight urban bounding box (west, south, east, north) covering both Twin Cities
    so Nominatim polygon quirks for Rawalpindi are avoided. Downloads once from OpenStreetMap
    and saves to `cache_path` so future runs and live demos work completely offline.
    """
    # Ensure the local data/ cache directory exists before reading or writing
    cache_file = Path(cache_path)
    cache_file.parent.mkdir(parents=True, exist_ok=True)

    if cache_file.exists() and not force_refresh:
        # Offline path: load pre-cached GraphML directly from disk (no internet required)
        G = ox.load_graphml(cache_file)
    else:
        # First-run path: download simplified drivable road topology from OpenStreetMap
        G = ox.graph_from_bbox(bbox=bbox, network_type="drive", simplify=True)
        # Keep only the largest strongly connected component so every pair across both cities is mutually reachable
        largest_scc = max(nx.strongly_connected_components(G), key=len)
        G = G.subgraph(largest_scc).copy()
        # Persist to GraphML so all future runs and demos operate offline
        ox.save_graphml(G, cache_file)

    return G


def load_islamabad_graph(
    cache_path: Path | str = DEFAULT_CACHE_PATH,
    place_name: Sequence[str] | str = TWIN_CITIES_PLACES,
    force_refresh: bool = False,
) -> nx.MultiDiGraph:
    """Backward-compatible wrapper loading the Twin Cities (Islamabad & Rawalpindi) graph."""
    return load_twin_cities_graph(cache_path=cache_path, force_refresh=force_refresh)


def build_spatial_index(G: nx.MultiDiGraph) -> NodeSpatialIndex:
    """Build a KD-Tree index once at startup for instant click-to-node snapping."""
    return NodeSpatialIndex(G)


def precompute_edge_midpoints(G: nx.MultiDiGraph) -> Dict[EdgeKey, Tuple[float, float, float]]:
    """Precompute (mid_lat, mid_lon, base_length_m) for every edge once at startup."""
    midpoints: Dict[EdgeKey, Tuple[float, float, float]] = {}
    nodes = G.nodes
    # Flatten all directed edges into a fast dict so hazard scans avoid repeated NetworkX lookups
    for u, v, k, data in G.edges(keys=True, data=True):
        u_data = nodes[u]
        v_data = nodes[v]
        # Compute geographic midpoint between start intersection (u) and end intersection (v)
        mid_lat = (float(u_data["y"]) + float(v_data["y"])) * 0.5
        mid_lon = (float(u_data["x"]) + float(v_data["x"])) * 0.5
        # Read physical road length in meters (fallback to 1.0 m if an OSM edge omits length)
        length = float(data.get("length", 1.0))
        midpoints[(u, v, k)] = (mid_lat, mid_lon, length)
    return midpoints


def snap_to_nearest_node(
    G: nx.MultiDiGraph,
    lat: float,
    lon: float,
    spatial_index: NodeSpatialIndex | None = None,
) -> int:
    """Snap a clicked (lat, lon) coordinate to the nearest road intersection node."""
    # Reuse the cached KD-Tree when provided for sub-millisecond snapping
    if spatial_index is not None:
        return spatial_index.nearest(lat, lon)

    # Fallback: build a one-off index if caller did not pass one
    idx = NodeSpatialIndex(G)
    return idx.nearest(lat, lon)


def get_node_coords(G: nx.MultiDiGraph, node_id: int) -> Tuple[float, float]:
    """Return (lat, lon) for a given graph node ID."""
    # Note: OSMnx stores latitude under 'y' and longitude under 'x'
    node = G.nodes[node_id]
    return float(node["y"]), float(node["x"])
