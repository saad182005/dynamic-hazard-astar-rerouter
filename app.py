"""Joint Module: Dark-Mode Geospatial Command Center — Twin Cities (Islamabad & Rawalpindi) Dynamic Hazard A* Rerouter.

Full-bleed dark-mode map with floating frosted-glass HUD overlays:
  - Top-Left Card: Compact title, primary action buttons & guided incident-reporting flow.
  - Top-Right Card: Live telemetry KPIs & map layer toggles.
  - Bottom Docked Drawer: Collapsible Formal Search Audit (A* vs. Dijkstra vs. Greedy).

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import csv
import io
import math
from typing import Dict, List, Optional, Tuple

import folium
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from core.astar import SearchResult, run_comparative_audit, run_search
from core.graph_loader import (
    TWIN_CITIES_CENTER,
    build_spatial_index,
    get_node_coords,
    load_twin_cities_graph,
    precompute_edge_midpoints,
    snap_to_nearest_node,
)
from core.hazard_engine import HAZARD_TYPES, Hazard, compute_penalty_map

st.set_page_config(
    page_title="Dynamic Hazard A* Rerouter — Islamabad & Rawalpindi",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed",
)

COMMAND_CENTER_CSS = """
<style>
    /* Remove default Streamlit chrome, header, footer, sidebar, and outer spacing */
    header[data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    [data-testid="stSidebar"],
    [data-testid="collapsedControl"],
    footer,
    #MainMenu {
        display: none !important;
    }

    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        margin: 0 !important;
        padding: 0 !important;
        background-color: #1c1713 !important;
        color: #f5efe6 !important;
        overflow: hidden !important;
        height: 100vh !important;
        width: 100vw !important;
    }

    .stMainBlockContainer,
    .block-container {
        padding: 0 !important;
        margin: 0 !important;
        max-width: 100vw !important;
        width: 100vw !important;
        height: 100vh !important;
    }

    /* Full-bleed 100vw x 100vh map canvas behind all floating HUD cards */
    div.st-key-map_canvas {
        position: fixed !important;
        inset: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        z-index: 1 !important;
        margin: 0 !important;
        padding: 0 !important;
        gap: 0 !important;
    }

    div.st-key-map_canvas > div,
    div.st-key-map_canvas [data-testid="stElementContainer"],
    div.st-key-map_canvas [data-testid="stCustomComponentV1"],
    div.st-key-map_canvas iframe {
        width: 100vw !important;
        height: 100vh !important;
        min-height: 100vh !important;
        margin: 0 !important;
        padding: 0 !important;
        border: none !important;
        display: block !important;
    }

    /* Shared warm cartographic frosted-glass card styling */
    div.st-key-hud_top_left,
    div.st-key-hud_top_right {
        position: fixed !important;
        top: 16px !important;
        z-index: 1000 !important;
        background: rgba(36, 30, 24, 0.84) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(226, 206, 178, 0.18) !important;
        border-radius: 14px !important;
        padding: 14px 16px !important;
        box-shadow: 0 14px 36px rgba(10, 7, 4, 0.58) !important;
        color: #f5efe6 !important;
    }

    div.st-key-hud_top_left {
        left: 16px !important;
        width: 432px !important;
        max-width: calc(100vw - 32px) !important;
        max-height: calc(100vh - 110px) !important;
        overflow-y: auto !important;
    }

    div.st-key-hud_top_right {
        right: 16px !important;
        width: 416px !important;
        max-width: calc(100vw - 32px) !important;
    }

    @media (max-width: 900px) {
        div.st-key-hud_top_left,
        div.st-key-hud_top_right {
            width: calc(50vw - 22px) !important;
            padding: 10px 12px !important;
        }
    }

    /* Floating route comparison legend badge (bottom-left above search audit drawer) */
    div.st-key-hud_route_legend {
        position: fixed !important;
        bottom: 68px !important;
        left: 58px !important;
        z-index: 990 !important;
        width: fit-content !important;
        max-width: calc(100vw - 84px) !important;
        background: rgba(36, 30, 24, 0.86) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(226, 206, 178, 0.18) !important;
        border-radius: 10px !important;
        padding: 7px 13px !important;
        box-shadow: 0 10px 26px rgba(10, 7, 4, 0.52) !important;
        color: #f5efe6 !important;
    }

    .route-legend-text {
        font-size: 0.77rem;
        font-weight: 500;
        color: #efe6d8;
        white-space: nowrap;
        overflow-x: auto;
        font-variant-numeric: tabular-nums;
    }
    .route-legend-sep {
        color: rgba(201, 185, 163, 0.45);
        margin: 0 8px;
    }

    /* Bottom docked collapsible audit drawer */
    div.st-key-hud_bottom_drawer {
        position: fixed !important;
        bottom: 14px !important;
        left: 50% !important;
        transform: translateX(-50%) !important;
        z-index: 1010 !important;
        width: min(1080px, calc(100vw - 32px)) !important;
        max-height: 58vh !important;
        overflow-y: auto !important;
    }

    div.st-key-hud_bottom_drawer [data-testid="stExpander"] {
        background: rgba(36, 30, 24, 0.86) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(226, 206, 178, 0.18) !important;
        border-radius: 14px !important;
        box-shadow: 0 14px 36px rgba(10, 7, 4, 0.58) !important;
    }

    div.st-key-hud_bottom_drawer [data-testid="stExpander"] summary {
        color: #f5efe6 !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        padding: 10px 16px !important;
    }

    div.st-key-hud_bottom_drawer [data-testid="stExpander"] summary:hover {
        color: #d99b38 !important;
    }

    /* Tighten vertical rhythm inside HUD cards */
    div.st-key-hud_top_left [data-testid="stVerticalBlock"],
    div.st-key-hud_top_right [data-testid="stVerticalBlock"] {
        gap: 0.5rem !important;
    }

    /* Warm cartographic buttons inside HUD cards */
    div.st-key-hud_top_left button[kind="secondary"],
    div.st-key-hud_bottom_drawer button[kind="secondary"] {
        background: rgba(54, 45, 36, 0.86) !important;
        color: #f0e7da !important;
        border: 1px solid rgba(226, 206, 178, 0.16) !important;
        border-radius: 9px !important;
        font-size: 0.75rem !important;
        padding: 0.28rem 0.45rem !important;
        min-height: 2.05rem !important;
        white-space: nowrap !important;
        transition: all 0.15s ease !important;
    }

    div.st-key-hud_top_left button[kind="secondary"]:hover:not(:disabled),
    div.st-key-hud_bottom_drawer button[kind="secondary"]:hover:not(:disabled) {
        background: rgba(74, 61, 49, 0.95) !important;
        border-color: rgba(217, 155, 56, 0.48) !important;
        color: #fffaf2 !important;
    }

    div.st-key-hud_top_left button[kind="primary"] {
        background: linear-gradient(135deg, #c84b31, #9f3322) !important;
        color: #fffaf2 !important;
        border: 1px solid rgba(245, 226, 204, 0.20) !important;
        border-radius: 9px !important;
        font-size: 0.75rem !important;
        font-weight: 600 !important;
        padding: 0.28rem 0.45rem !important;
        min-height: 2.05rem !important;
        white-space: nowrap !important;
    }

    div.st-key-hud_top_left button[kind="primary"]:hover:not(:disabled) {
        filter: brightness(1.08) !important;
    }

    div.st-key-hud_top_left button:disabled {
        opacity: 0.42 !important;
    }

    /* Checkboxes & slider text legibility in warm HUD */
    div.st-key-hud_top_left label,
    div.st-key-hud_top_right label,
    div.st-key-hud_top_left p,
    div.st-key-hud_top_right p {
        color: #ede3d5 !important;
        font-size: 0.82rem !important;
    }

    /* Custom HTML HUD typography & KPI grid */
    .hud-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 2px;
    }
    .hud-title {
        font-size: 0.98rem;
        font-weight: 700;
        letter-spacing: -0.01em;
        color: #f8f2e9;
        line-height: 1.2;
    }
    .hud-subtitle {
        font-size: 0.67rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #d99b38;
    }
    .hud-pill {
        font-size: 0.66rem;
        font-weight: 600;
        padding: 2px 9px;
        border-radius: 999px;
        letter-spacing: 0.04em;
        white-space: nowrap;
        flex-shrink: 0;
    }
    .pill-ready { background: rgba(217, 155, 56, 0.16); color: #e8be72; border: 1px solid rgba(217, 155, 56, 0.36); }
    .pill-ok { background: rgba(60, 168, 124, 0.18); color: #7ad3ae; border: 1px solid rgba(60, 168, 124, 0.42); }
    .pill-warn { background: rgba(217, 155, 56, 0.20); color: #f0c97e; border: 1px solid rgba(217, 155, 56, 0.45); }
    .pill-err { background: rgba(200, 75, 49, 0.22); color: #f2a493; border: 1px solid rgba(200, 75, 49, 0.48); }

    .hud-status-box {
        background: rgba(54, 45, 36, 0.72);
        border: 1px solid rgba(226, 206, 178, 0.12);
        border-left: 3px solid #d99b38;
        border-radius: 8px;
        padding: 8px 10px;
        font-size: 0.78rem;
        line-height: 1.38;
        color: #e4d8c8;
    }
    .hud-status-box.warn { border-left-color: #d99b38; background: rgba(112, 74, 24, 0.32); }
    .hud-status-box.ok { border-left-color: #3ca87c; background: rgba(30, 76, 58, 0.32); }
    .hud-status-box.err { border-left-color: #c84b31; background: rgba(118, 38, 25, 0.36); }
    .hud-status-box b { color: #fbf6ee; }

    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 7px;
        margin-top: 4px;
    }
    .kpi-tile {
        background: rgba(54, 45, 36, 0.68);
        border: 1px solid rgba(226, 206, 178, 0.12);
        border-radius: 10px;
        padding: 7px 10px;
        min-width: 0;
    }
    .kpi-tile.span-2 {
        grid-column: span 2;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
    }
    .kpi-label {
        font-size: 0.66rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #c9b9a3;
        font-weight: 600;
        white-space: nowrap;
    }
    .kpi-val {
        font-size: 1.02rem;
        font-weight: 700;
        color: #faf4eb;
        margin-top: 2px;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }
    .kpi-sub {
        font-size: 0.69rem;
        color: #7ad3ae;
        margin-top: 1px;
    }
    .kpi-sub.muted { color: #b5a48e; }
    .kpi-sub.warn { color: #e8be72; }
</style>
"""

st.markdown(COMMAND_CENTER_CSS, unsafe_allow_html=True)

# Incident buttons rendered in the 3x2 grid when "Report Incident" mode is active
# Maps internal HAZARD_TYPES key -> compact button label
HAZARD_BUTTONS = [
    ("Protest / Dharna", "Protest / Dharna"),
    ("Riot / Civil Unrest", "Riot"),
    ("Flash Flood / Nullah Overflow", "Flash Flood"),
    ("Natural Disaster / Landslide", "Landslide"),
    ("Accident / Heavy Congestion", "Accident"),
    ("VIP Movement / Security Closure", "VIP / Security"),
]


# Load the 68,817-node Twin Cities road network, edge midpoints, and KD-Tree once into server RAM
@st.cache_resource(show_spinner="Loading Twin Cities road network (Islamabad & Rawalpindi)...")
def get_cached_graph():
    G = load_twin_cities_graph()
    midpoints = precompute_edge_midpoints(G)
    spatial_index = build_spatial_index(G)
    return G, midpoints, spatial_index


def init_state() -> None:
    """Initialize all per-user interactive session variables on first page load."""
    # Selected Origin & Destination OSM node IDs
    if "start_node" not in st.session_state:
        st.session_state.start_node = None
    if "goal_node" not in st.session_state:
        st.session_state.goal_node = None
    # Active hazards (already applied to routes) vs. pending hazards (awaiting Confirm Reroute)
    if "hazards" not in st.session_state:
        st.session_state.hazards = []
    if "pending_hazards" not in st.session_state:
        st.session_state.pending_hazards = []
    # Incident-reporting controls (active tool, radius slider, roadblock toggle)
    if "reporting_hazard" not in st.session_state:
        st.session_state.reporting_hazard = False
    if "selected_hazard_type" not in st.session_state:
        st.session_state.selected_hazard_type = "Accident / Heavy Congestion"
    if "hazard_radius_m" not in st.session_state:
        st.session_state.hazard_radius_m = int(HAZARD_TYPES["Accident / Heavy Congestion"].default_radius_m)
    if "hazard_is_roadblock" not in st.session_state:
        st.session_state.hazard_is_roadblock = True
    # QGIS-style map overlay visibility toggles (A* ON by default)
    if "show_astar" not in st.session_state:
        st.session_state.show_astar = True
    if "show_dijkstra" not in st.session_state:
        st.session_state.show_dijkstra = False
    if "show_greedy" not in st.session_state:
        st.session_state.show_greedy = False
    if "show_explored" not in st.session_state:
        st.session_state.show_explored = False
    # Cached routing results & click deduplication / map reset counter
    if "route_cache" not in st.session_state:
        st.session_state.route_cache = None
    if "last_click_sig" not in st.session_state:
        st.session_state.last_click_sig = None
    if "map_reset_id" not in st.session_state:
        st.session_state.map_reset_id = 0


def _make_route_signature(
    start_node: int,
    goal_node: int,
    hazards: List[Hazard],
) -> Tuple:
    """Deterministic key for caching precomputed routes and frontier geometries."""
    hz_sig = tuple(
        (
            round(h.lat, 6),
            round(h.lon, 6),
            round(float(h.radius_m), 1),
            round(float(h.severity), 2),
            bool(h.is_roadblock),
        )
        for h in hazards
    )
    return (start_node, goal_node, hz_sig)


def _sample_node_coords(G, node_ids: List[int], max_pts: int) -> List[Tuple[float, float]]:
    if not node_ids:
        return []
    step = max(1, len(node_ids) // max_pts)
    return [get_node_coords(G, nid) for nid in node_ids[::step]]


def get_or_compute_route_bundle(
    G,
    edge_midpoints,
    start_node: int,
    goal_node: int,
    hazards: List[Hazard],
) -> Dict:
    """Precompute & cache all three routes, metrics, and geometries for instant QGIS-style toggling."""
    # Return cached bundle immediately if origin, destination, and active hazards have not changed
    sig = _make_route_signature(start_node, goal_node, hazards)
    cached = st.session_state.route_cache
    if cached is not None and cached.get("sig") == sig:
        return cached

    # Cache miss: compute sparse hazard overlay, hazard-free baseline, and A*/Dijkstra/Greedy audit
    penalty_map = compute_penalty_map(edge_midpoints, hazards)
    baseline_res = run_search(G, start_node, goal_node, penalty_map=None, mode="astar")
    audit = run_comparative_audit(G, start_node, goal_node, penalty_map=penalty_map)
    astar_res = audit["astar"]
    dijkstra_res = audit["dijkstra"]
    greedy_res = audit["greedy"]

    # Pre-convert node paths to (lat, lon) polylines (plus a ~8 m offset copy for Dijkstra overlap visibility)
    baseline_coords = path_to_coords(G, baseline_res.path) if (baseline_res.found and baseline_res.path) else []
    astar_coords = path_to_coords(G, astar_res.path) if (astar_res.found and astar_res.path) else []
    dijkstra_coords = path_to_coords(G, dijkstra_res.path) if (dijkstra_res.found and dijkstra_res.path) else []
    dijkstra_offset_coords = [(lat + 0.00008, lon + 0.00008) for lat, lon in dijkstra_coords]
    greedy_coords = path_to_coords(G, greedy_res.path) if (greedy_res.found and greedy_res.path) else []

    # Pre-sample explored frontier coordinates so toggling "Explored Frontiers" is instantaneous
    explored_coords = {
        "dijkstra": _sample_node_coords(G, dijkstra_res.explored_nodes, 450),
        "greedy": _sample_node_coords(G, greedy_res.explored_nodes, 350),
        "astar": _sample_node_coords(G, astar_res.explored_nodes, 350),
    }

    bundle = {
        "sig": sig,
        "penalty_map": penalty_map,
        "baseline_res": baseline_res,
        "audit": audit,
        "astar_res": astar_res,
        "dijkstra_res": dijkstra_res,
        "greedy_res": greedy_res,
        "baseline_coords": baseline_coords,
        "astar_coords": astar_coords,
        "dijkstra_coords": dijkstra_coords,
        "dijkstra_offset_coords": dijkstra_offset_coords,
        "greedy_coords": greedy_coords,
        "explored_coords": explored_coords,
    }
    st.session_state.route_cache = bundle
    return bundle


def path_to_coords(G, path: List[int]) -> List[Tuple[float, float]]:
    return [get_node_coords(G, n) for n in path]


def build_base_map() -> folium.Map:
    # CartoDB dark_matter now returns an "API KEY REQUIRED" watermark without a paid key.
    # Use keyless OpenStreetMap tiles styled into a crisp dark-matter palette via CSS on
    # .leaflet-tile-pane only (keeping routes, hazard circles, and markers true-color).
    m = folium.Map(
        location=list(TWIN_CITIES_CENTER),
        zoom_start=12,
        tiles="OpenStreetMap",
        control_scale=False,
    )
    m.get_root().header.add_child(
        folium.Element(
            """
            <style>
                html, body, .folium-map, #map_div {
                    width: 100vw !important;
                    height: 100vh !important;
                    margin: 0 !important;
                    padding: 0 !important;
                    background: #1c1713 !important;
                    overflow: hidden !important;
                }
                .leaflet-container {
                    background: #1c1713 !important;
                }
                .leaflet-tile-pane {
                    filter: invert(94%) hue-rotate(180deg) sepia(26%) brightness(88%) contrast(92%) saturate(78%);
                }
                .leaflet-top.leaflet-left {
                    position: fixed !important;
                    top: auto !important;
                    bottom: 76px !important;
                    left: 16px !important;
                }
                .leaflet-control-zoom a {
                    background: rgba(36, 30, 24, 0.88) !important;
                    color: #f5efe6 !important;
                    border-color: rgba(226, 206, 178, 0.18) !important;
                }
                .leaflet-control-attribution {
                    position: fixed !important;
                    bottom: 4px !important;
                    right: 8px !important;
                    background: rgba(36, 30, 24, 0.72) !important;
                    color: #c9b9a3 !important;
                    font-size: 10px !important;
                }
                .leaflet-control-attribution a { color: #d99b38 !important; }
            </style>
            """
        )
    )
    return m


def build_overlay_group(
    G,
    start_node: Optional[int],
    goal_node: Optional[int],
    hazards: List[Hazard],
    pending_hazards: List[Hazard],
    route_bundle: Optional[Dict],
    show_astar: bool,
    show_dijkstra: bool,
    show_greedy: bool,
    show_explored: bool,
) -> folium.FeatureGroup:
    fg = folium.FeatureGroup(name="Dynamic Layers")

    if route_bundle is not None:
        baseline_res: SearchResult = route_bundle["baseline_res"]
        astar_res: SearchResult = route_bundle["astar_res"]
        dijkstra_res: SearchResult = route_bundle["dijkstra_res"]
        greedy_res: SearchResult = route_bundle["greedy_res"]

        # Color-coded explored search frontiers for each active algorithm (pre-sampled coordinates)
        # Drawn in order Dijkstra (slate-teal) -> Greedy (ochre) -> A* (forest/emerald)
        if show_explored:
            explored_coords = route_bundle["explored_coords"]
            frontier_specs = [
                (show_dijkstra, explored_coords["dijkstra"], "#5C9CA3", 0.30),
                (show_greedy, explored_coords["greedy"], "#D99B38", 0.38),
                (show_astar, explored_coords["astar"], "#3CA87C", 0.52),
            ]
            for enabled, coords, dot_color, dot_opacity in frontier_specs:
                if enabled and coords:
                    for lat, lon in coords:
                        folium.CircleMarker(
                            location=[lat, lon],
                            radius=2.5,
                            color=dot_color,
                            fill=True,
                            fill_color=dot_color,
                            fill_opacity=dot_opacity,
                            weight=0,
                        ).add_to(fg)

        # Original hazard-free route (dashed warm stone/khaki, shown when hazards exist)
        if hazards and route_bundle["baseline_coords"]:
            folium.PolyLine(
                route_bundle["baseline_coords"],
                color="#B8A894",
                weight=3.5,
                opacity=0.62,
                dash_array="8 6",
                tooltip=f"Original Route ({baseline_res.physical_distance_m / 1000:.2f} km)",
            ).add_to(fg)

        # Greedy Best-First route (dotted ochre/amber, weight 4)
        if show_greedy and route_bundle["greedy_coords"]:
            folium.PolyLine(
                route_bundle["greedy_coords"],
                color="#D99B38",
                weight=4,
                opacity=0.90,
                dash_array="2 7",
                tooltip=(
                    f"Greedy Best-First | {greedy_res.physical_distance_m / 1000:.2f} km | "
                    f"{greedy_res.nodes_expanded:,} nodes | {greedy_res.runtime_ms:.1f} ms"
                ),
            ).add_to(fg)

        # Dijkstra route (dashed slate-teal, weight 4, slightly offset when overlapping with A*)
        if show_dijkstra and route_bundle["dijkstra_coords"]:
            dijk_coords = (
                route_bundle["dijkstra_offset_coords"] if show_astar else route_bundle["dijkstra_coords"]
            )
            folium.PolyLine(
                dijk_coords,
                color="#5C9CA3",
                weight=4,
                opacity=0.84,
                dash_array="9 6",
                tooltip=(
                    f"Dijkstra (UCS) | {dijkstra_res.physical_distance_m / 1000:.2f} km | "
                    f"{dijkstra_res.nodes_expanded:,} nodes | {dijkstra_res.runtime_ms:.1f} ms"
                ),
            ).add_to(fg)

        # Active optimal A* route (solid forest/emerald, weight 5, drawn last for highest z-index)
        if show_astar and route_bundle["astar_coords"]:
            folium.PolyLine(
                route_bundle["astar_coords"],
                color="#3CA87C",
                weight=5,
                opacity=0.96,
                tooltip=(
                    f"Optimal A* Route | {astar_res.physical_distance_m / 1000:.2f} km | "
                    f"{astar_res.nodes_expanded:,} nodes | {astar_res.runtime_ms:.1f} ms"
                ),
            ).add_to(fg)

    # Active hazard circles + markers
    for idx, hz in enumerate(hazards, start=1):
        spec = HAZARD_TYPES.get(hz.hazard_type)
        color = spec.color if spec else ("#EF4444" if hz.is_roadblock else "#F97316")
        icon_name = spec.fa_icon if spec else "exclamation-triangle"
        rule_txt = "ROADBLOCK (Cost = ∞)" if hz.is_roadblock else f"Penalty P = {hz.severity:.0f}"

        folium.Circle(
            location=[hz.lat, hz.lon],
            radius=hz.radius_m,
            color=color,
            weight=2,
            fill=True,
            fill_color=color,
            fill_opacity=0.28,
            tooltip=f"#{idx} {hz.hazard_type} ({rule_txt}, r = {hz.radius_m:.0f} m)",
        ).add_to(fg)

        folium.Marker(
            location=[hz.lat, hz.lon],
            popup=f"<b>{hz.hazard_type}</b><br>{rule_txt}<br>Radius: {hz.radius_m:.0f} m",
            icon=folium.Icon(color="red" if hz.is_roadblock else "orange", icon=icon_name, prefix="fa"),
        ).add_to(fg)

    # Pending hazard circles (awaiting user "Yes, Make New Route" confirmation)
    for idx, hz in enumerate(pending_hazards, start=1):
        spec = HAZARD_TYPES.get(hz.hazard_type)
        color = spec.color if spec else "#EF4444"
        icon_name = spec.fa_icon if spec else "exclamation-triangle"
        rule_txt = "ROADBLOCK (Cost = ∞)" if hz.is_roadblock else f"Penalty P = {hz.severity:.0f}"

        folium.Circle(
            location=[hz.lat, hz.lon],
            radius=hz.radius_m,
            color=color,
            weight=3,
            dash_array="6 6",
            fill=True,
            fill_color=color,
            fill_opacity=0.22,
            tooltip=f"Pending #{idx}: {hz.hazard_type} ({rule_txt}, r = {hz.radius_m:.0f} m) — click Yes to reroute",
        ).add_to(fg)

        folium.Marker(
            location=[hz.lat, hz.lon],
            popup=f"<b>Pending: {hz.hazard_type}</b><br>{rule_txt}<br>Radius: {hz.radius_m:.0f} m",
            icon=folium.Icon(color="darkred", icon=icon_name, prefix="fa"),
        ).add_to(fg)

    # Start & Goal markers
    if start_node is not None:
        slat, slon = get_node_coords(G, start_node)
        folium.Marker(
            location=[slat, slon],
            popup="<b>Origin (Where you are)</b>",
            icon=folium.Icon(color="blue", icon="play", prefix="fa"),
        ).add_to(fg)

    if goal_node is not None:
        glat, glon = get_node_coords(G, goal_node)
        folium.Marker(
            location=[glat, glon],
            popup="<b>Destination (Where you want to go)</b>",
            icon=folium.Icon(color="green", icon="flag-checkered", prefix="fa"),
        ).add_to(fg)

    return fg


def build_benchmark_csv(audit: Dict[str, SearchResult], hazards: List[Hazard]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Active_Hazards", "Algorithm", "Found", "Nodes_Expanded", "Runtime_ms", "Distance_m", "Dynamic_Cost"])
    hz_summary = "; ".join(h.hazard_type for h in hazards) or "None"
    for key, label in (("astar", "A* (Haversine)"), ("dijkstra", "Dijkstra (UCS)"), ("greedy", "Greedy Best-First")):
        r = audit[key]
        writer.writerow([
            hz_summary,
            label,
            r.found,
            r.nodes_expanded,
            round(r.runtime_ms, 3),
            round(r.physical_distance_m, 1) if math.isfinite(r.physical_distance_m) else "inf",
            round(r.total_cost, 1) if math.isfinite(r.total_cost) else "inf",
        ])
    return buf.getvalue()


def _style_dark_fig(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=13, color="#f5efe6")),
        height=230,
        margin=dict(l=16, r=16, t=38, b=18),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e4d8c8", size=11),
        xaxis=dict(showgrid=False, color="#e4d8c8"),
        yaxis=dict(gridcolor="rgba(226, 206, 178, 0.14)", zerolinecolor="rgba(226, 206, 178, 0.22)", color="#c9b9a3"),
    )
    return fig


def render_audit_charts(audit: Dict[str, SearchResult]) -> None:
    labels = ["A* (Haversine)", "Dijkstra (UCS)", "Greedy Best-First"]
    keys = ["astar", "dijkstra", "greedy"]
    colors = ["#3CA87C", "#5C9CA3", "#D99B38"]

    nodes_vals = [audit[k].nodes_expanded for k in keys]
    time_vals = [round(audit[k].runtime_ms, 2) for k in keys]
    cost_vals = [
        round(audit[k].total_cost, 1) if math.isfinite(audit[k].total_cost) else 0.0
        for k in keys
    ]

    plot_cfg = {"displayModeBar": False}
    c1, c2, c3 = st.columns(3)
    with c1:
        fig_nodes = go.Figure(
            go.Bar(x=labels, y=nodes_vals, marker_color=colors, text=nodes_vals, textposition="auto")
        )
        _style_dark_fig(fig_nodes, "Nodes Expanded (Lower is Better)")
        st.plotly_chart(fig_nodes, width="stretch", config=plot_cfg)

    with c2:
        fig_time = go.Figure(
            go.Bar(x=labels, y=time_vals, marker_color=colors, text=time_vals, textposition="inside")
        )
        fig_time.add_hline(
            y=85.0,
            line_dash="dash",
            line_color="#C84B31",
            annotation_text="85 ms Target",
            annotation_position="top right",
            annotation_font_color="#F2A493",
        )
        _style_dark_fig(fig_time, "Compute Latency (ms)")
        st.plotly_chart(fig_time, width="stretch", config=plot_cfg)

    with c3:
        fig_cost = go.Figure(
            go.Bar(x=labels, y=cost_vals, marker_color=colors, text=cost_vals, textposition="auto")
        )
        _style_dark_fig(fig_cost, "Effective Path Cost (Dynamic Weight)")
        st.plotly_chart(fig_cost, width="stretch", config=plot_cfg)


def main() -> None:
    G, edge_midpoints, spatial_index = get_cached_graph()
    init_state()

    # Precompute & cache all 3 routes + frontiers once per (origin, destination, active hazards) signature.
    # Toggling map layers reuses this cache instantly without re-running pathfinding.
    route_bundle: Optional[Dict] = None
    baseline_res: Optional[SearchResult] = None
    audit: Optional[Dict[str, SearchResult]] = None
    astar_res: Optional[SearchResult] = None
    dijkstra_res: Optional[SearchResult] = None
    greedy_res: Optional[SearchResult] = None
    penalty_map: Dict[Tuple[int, int, int], float] = {}

    route_ready = st.session_state.start_node is not None and st.session_state.goal_node is not None
    if route_ready:
        route_bundle = get_or_compute_route_bundle(
            G,
            edge_midpoints,
            st.session_state.start_node,
            st.session_state.goal_node,
            st.session_state.hazards,
        )
        penalty_map = route_bundle["penalty_map"]
        baseline_res = route_bundle["baseline_res"]
        audit = route_bundle["audit"]
        astar_res = route_bundle["astar_res"]
        dijkstra_res = route_bundle["dijkstra_res"]
        greedy_res = route_bundle["greedy_res"]
    else:
        st.session_state.route_cache = None

    # ── FULL-BLEED 100vw x 100vh DARK-MODE MAP CANVAS ──────────────────────────
    with st.container(key="map_canvas"):
        base_map = build_base_map()
        overlay_group = build_overlay_group(
            G,
            st.session_state.start_node,
            st.session_state.goal_node,
            st.session_state.hazards,
            st.session_state.pending_hazards,
            route_bundle,
            show_astar=st.session_state.show_astar,
            show_dijkstra=st.session_state.show_dijkstra,
            show_greedy=st.session_state.show_greedy,
            show_explored=st.session_state.show_explored,
        )
        map_event = st_folium(
            base_map,
            feature_group_to_add=overlay_group,
            key=f"islamabad_map_{st.session_state.map_reset_id}",
            height=960,
            use_container_width=True,
            returned_objects=["last_clicked"],
        )

    # ── FLOATING TOP-LEFT CARD: TITLE + PRIMARY ACTIONS + INCIDENT CONTROLS ───
    with st.container(key="hud_top_left"):
        st.markdown(
            """
            <div class="hud-header">
                <div>
                    <div class="hud-subtitle">Islamabad &amp; Rawalpindi Command</div>
                    <div class="hud-title">Dynamic Hazard A* Rerouter</div>
                </div>
                <span class="hud-pill pill-ready">OFFLINE A*</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Clean 2x2 Action Grid: separate hazard controls from full trip reset
        has_any_hz = len(st.session_state.hazards) > 0 or len(st.session_state.pending_hazards) > 0
        r1_c1, r1_c2 = st.columns([1.35, 1.0])
        with r1_c1:
            can_report = route_ready and not st.session_state.pending_hazards
            if st.button(
                "Report Incident",
                type="primary" if (can_report and not st.session_state.reporting_hazard) else "secondary",
                disabled=not route_ready,
                width="stretch",
            ):
                st.session_state.reporting_hazard = not st.session_state.reporting_hazard
                st.rerun()
        with r1_c2:
            if st.button("New Trip", width="stretch"):
                st.session_state.start_node = None
                st.session_state.goal_node = None
                st.session_state.hazards = []
                st.session_state.pending_hazards = []
                st.session_state.reporting_hazard = False
                st.session_state.route_cache = None
                st.session_state.last_click_sig = None
                st.session_state.map_reset_id += 1
                st.rerun()

        r2_c1, r2_c2 = st.columns(2)
        with r2_c1:
            if st.button("Undo Hazard", disabled=not has_any_hz, width="stretch"):
                if st.session_state.pending_hazards:
                    st.session_state.pending_hazards.pop()
                elif st.session_state.hazards:
                    st.session_state.hazards.pop()
                st.rerun()
        with r2_c2:
            if st.button("Clear Hazards", disabled=not has_any_hz, width="stretch"):
                st.session_state.hazards = []
                st.session_state.pending_hazards = []
                st.session_state.reporting_hazard = False
                st.rerun()

        # Contextual Step / Incident Guidance inside the Top-Left Card
        if st.session_state.start_node is None:
            st.markdown(
                '<div class="hud-status-box"><b>Step 1 · Origin:</b> Click anywhere on the map to set your starting point.</div>',
                unsafe_allow_html=True,
            )
        elif st.session_state.goal_node is None:
            st.markdown(
                '<div class="hud-status-box"><b>Step 2 · Destination:</b> Click on the map to set where you want to go.</div>',
                unsafe_allow_html=True,
            )
        elif st.session_state.pending_hazards:
            hz_summary = ", ".join(f"{h.hazard_type} ({int(h.radius_m)} m)" for h in st.session_state.pending_hazards)
            st.markdown(
                f'<div class="hud-status-box warn"><b>Blocked Zone Marked:</b> {hz_summary}<br>'
                f'Calculate a new route avoiding this area?</div>',
                unsafe_allow_html=True,
            )
            c_yes, c_no = st.columns([1.4, 1.0])
            with c_yes:
                if st.button("Confirm Reroute", type="primary", width="stretch"):
                    st.session_state.hazards.extend(st.session_state.pending_hazards)
                    st.session_state.pending_hazards = []
                    st.session_state.reporting_hazard = False
                    st.rerun()
            with c_no:
                if st.button("Cancel", width="stretch"):
                    st.session_state.pending_hazards = []
                    st.session_state.reporting_hazard = False
                    st.rerun()
        elif st.session_state.reporting_hazard:
            st.markdown(
                '<div class="hud-status-box warn"><b>Incident Placement Active:</b> Select hazard type and radius, then click on the map.</div>',
                unsafe_allow_html=True,
            )
            row1 = st.columns(3)
            row2 = st.columns(3)
            all_cols = row1 + row2
            for idx, (hz_key, hz_label) in enumerate(HAZARD_BUTTONS):
                is_sel = st.session_state.selected_hazard_type == hz_key
                if all_cols[idx].button(
                    hz_label,
                    key=f"hz_btn_{idx}",
                    type="primary" if is_sel else "secondary",
                    width="stretch",
                ):
                    spec = HAZARD_TYPES[hz_key]
                    st.session_state.selected_hazard_type = hz_key
                    st.session_state.hazard_radius_m = int(spec.default_radius_m)
                    st.session_state.hazard_is_roadblock = bool(spec.default_roadblock)
                    st.rerun()

            st.session_state.hazard_radius_m = st.slider(
                "Hazard Radius (m)",
                min_value=100,
                max_value=1500,
                value=int(st.session_state.hazard_radius_m),
                step=50,
            )
            st.session_state.hazard_is_roadblock = st.checkbox(
                "Completely Closed (Cost = ∞)",
                value=bool(st.session_state.hazard_is_roadblock),
            )
        else:
            if astar_res and not astar_res.found:
                st.markdown(
                    '<div class="hud-status-box err"><b>Destination Isolated:</b> Roadblocks cut off all paths. Use <b>Undo Hazard</b> or <b>Clear Hazards</b>.</div>',
                    unsafe_allow_html=True,
                )
            elif st.session_state.hazards:
                detour_km = (astar_res.physical_distance_m - baseline_res.physical_distance_m) / 1000.0
                detour_txt = f"+{detour_km:.2f} km detour" if detour_km > 0.05 else "corridor intact"
                st.markdown(
                    f'<div class="hud-status-box ok"><b>Rerouted</b> ({detour_txt}) around {len(st.session_state.hazards)} active hazard(s). '
                    f'Select <b>Report Incident</b> to add another zone.</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="hud-status-box ok"><b>Baseline Route Ready.</b> Select <b>Report Incident</b> to mark a blocked or hazardous area.</div>',
                    unsafe_allow_html=True,
                )

    # ── FLOATING TOP-RIGHT CARD: LIVE TELEMETRY KPIs ──────────────────────────
    with st.container(key="hud_top_right"):
        if audit and astar_res and dijkstra_res:
            admissible_ok = (
                astar_res.found
                and dijkstra_res.found
                and math.isclose(astar_res.total_cost, dijkstra_res.total_cost, rel_tol=1e-5)
            )
            reduction_pct = (
                (1.0 - astar_res.nodes_expanded / dijkstra_res.nodes_expanded) * 100.0
                if dijkstra_res.nodes_expanded > 0
                else 0.0
            )
            pill_cls = "pill-err" if not astar_res.found else ("pill-ok" if admissible_ok else "pill-warn")
            pill_txt = "NO PATH" if not astar_res.found else ("OPTIMAL ✓" if admissible_ok else "ACTIVE")

            lat_val = f"{astar_res.runtime_ms:.1f} ms"
            lat_sub_cls = "" if astar_res.runtime_ms < 85.0 else "warn"
            lat_sub = "Target < 85 ms"

            nodes_val = f"{astar_res.nodes_expanded:,}"
            nodes_sub = f"-{reduction_pct:.1f}% vs Dijkstra"

            dist_val = f"{astar_res.physical_distance_m / 1000:.2f} km" if astar_res.found else "No Path"
            if astar_res.found and baseline_res and baseline_res.found and st.session_state.hazards:
                detour_km = (astar_res.physical_distance_m - baseline_res.physical_distance_m) / 1000.0
                dist_sub = f"+{detour_km:.2f} km detour" if detour_km > 0.05 else "Baseline length"
            else:
                dist_sub = "Shortest road path"

            cost_val = f"{astar_res.total_cost:,.0f}" if astar_res.found else "∞"
            cost_sub = "Dynamic weight"
            pen_val = f"{len(penalty_map):,}"
            pen_sub = f"{len(st.session_state.hazards)} active hazard(s)"
        else:
            pill_cls, pill_txt = "pill-ready", "STANDBY"
            lat_val, lat_sub, lat_sub_cls = "—", "Target < 85 ms", "muted"
            nodes_val, nodes_sub = "—", "Awaiting route"
            dist_val, dist_sub = "—", "Select Origin & Goal"
            cost_val, cost_sub = "—", "Dynamic weight"
            pen_val, pen_sub = "0", "0 active hazards"

        st.markdown(
            f"""
            <div class="hud-header">
                <div>
                    <div class="hud-subtitle">Real-Time Engine Metrics</div>
                    <div class="hud-title">Live Telemetry</div>
                </div>
                <span class="hud-pill {pill_cls}">{pill_txt}</span>
            </div>
            <div class="kpi-grid">
                <div class="kpi-tile">
                    <div class="kpi-label">Latency</div>
                    <div class="kpi-val">{lat_val}</div>
                    <div class="kpi-sub {lat_sub_cls}">{lat_sub}</div>
                </div>
                <div class="kpi-tile">
                    <div class="kpi-label">Nodes Expanded</div>
                    <div class="kpi-val">{nodes_val}</div>
                    <div class="kpi-sub">{nodes_sub}</div>
                </div>
                <div class="kpi-tile">
                    <div class="kpi-label">Distance</div>
                    <div class="kpi-val">{dist_val}</div>
                    <div class="kpi-sub muted">{dist_sub}</div>
                </div>
                <div class="kpi-tile">
                    <div class="kpi-label">Dynamic Cost</div>
                    <div class="kpi-val">{cost_val}</div>
                    <div class="kpi-sub muted">{cost_sub}</div>
                </div>
                <div class="kpi-tile span-2">
                    <div>
                        <div class="kpi-label">Penalized Edges</div>
                        <div class="kpi-sub muted">{pen_sub}</div>
                    </div>
                    <div class="kpi-val">{pen_val}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # QGIS-Style Instant Multi-Algorithm Layer Toggles (bound directly to session_state keys)
        t1, t2 = st.columns(2)
        with t1:
            st.checkbox("🟢 A* Route", key="show_astar", disabled=not route_ready)
            st.checkbox("🟠 Greedy Best-First", key="show_greedy", disabled=not route_ready)
        with t2:
            st.checkbox("🔵 Dijkstra Route", key="show_dijkstra", disabled=not route_ready)
            st.checkbox("Explored Frontiers", key="show_explored", disabled=not route_ready)

    # ── BOTTOM-LEFT ROUTE COMPARISON LEGEND BADGE (WHEN >1 ROUTE ENABLED) ────
    active_routes_count = sum(
        [
            bool(st.session_state.show_astar),
            bool(st.session_state.show_dijkstra),
            bool(st.session_state.show_greedy),
        ]
    )
    if audit and active_routes_count > 1:
        legend_items = []
        for enabled, icon, name, res in (
            (st.session_state.show_astar, "🟢", "A*", astar_res),
            (st.session_state.show_dijkstra, "🔵", "Dijkstra", dijkstra_res),
            (st.session_state.show_greedy, "🟠", "Greedy", greedy_res),
        ):
            if enabled and res is not None:
                dist_txt = f"{res.physical_distance_m / 1000:.2f} km" if res.found else "No Path"
                legend_items.append(f"{icon} <b>{name}:</b> {dist_txt} ({res.nodes_expanded:,} nodes)")

        if legend_items:
            legend_html = '<span class="route-legend-sep">|</span>'.join(legend_items)
            with st.container(key="hud_route_legend"):
                st.markdown(f'<div class="route-legend-text">{legend_html}</div>', unsafe_allow_html=True)

    # ── BOTTOM DOCKED COLLAPSIBLE AUDIT DRAWER ────────────────────────────────
    with st.container(key="hud_bottom_drawer"):
        with st.expander("Formal Search Audit: A* vs. Dijkstra vs. Greedy", expanded=False):
            if audit and astar_res and dijkstra_res:
                hdr_l, hdr_r = st.columns([4, 1])
                with hdr_l:
                    st.caption(
                        "Side-by-side pure-Python benchmark on the active Twin Cities road network "
                        "(Haversine A* vs. Uniform Cost Dijkstra vs. Greedy Best-First)."
                    )
                with hdr_r:
                    st.download_button(
                        "Export CSV",
                        data=build_benchmark_csv(audit, st.session_state.hazards),
                        file_name="twin_cities_astar_audit.csv",
                        mime="text/csv",
                        width="stretch",
                    )
                render_audit_charts(audit)
            else:
                st.caption("Select an Origin and Destination on the map to generate the live A* vs. Dijkstra vs. Greedy audit.")

    # ── MAP CLICK HANDLER (DEDUPLICATED STRICTLY BY COORDINATE) ───────────────
    # st_folium keeps returning the previous last_clicked after st.rerun(); comparing rounded
    # (lat, lon) guarantees each click is processed exactly once with zero rerun loops.
    if map_event and map_event.get("last_clicked"):
        click = map_event["last_clicked"]
        click_sig = (round(click["lat"], 6), round(click["lng"], 6))
        if st.session_state.last_click_sig != click_sig:
            st.session_state.last_click_sig = click_sig
            lat, lon = click["lat"], click["lng"]

            if st.session_state.start_node is None:
                # Step 1: Snap first click to nearest Twin Cities road intersection as Origin
                st.session_state.start_node = snap_to_nearest_node(G, lat, lon, spatial_index=spatial_index)
                st.rerun()
            elif st.session_state.goal_node is None:
                # Step 2: Snap second click as Destination and trigger baseline route computation
                st.session_state.goal_node = snap_to_nearest_node(G, lat, lon, spatial_index=spatial_index)
                st.rerun()
            elif st.session_state.reporting_hazard or st.session_state.pending_hazards:
                # Step 3: Stage a pending hazard circle on the map awaiting Confirm Reroute
                spec = HAZARD_TYPES[st.session_state.selected_hazard_type]
                st.session_state.pending_hazards.append(
                    Hazard(
                        lat=lat,
                        lon=lon,
                        radius_m=float(st.session_state.hazard_radius_m),
                        severity=spec.default_severity,
                        is_roadblock=bool(st.session_state.hazard_is_roadblock),
                        label=spec.name,
                        hazard_type=spec.name,
                        location_name=f"({lat:.4f}, {lon:.4f})",
                    )
                )
                st.rerun()


if __name__ == "__main__":
    main()
