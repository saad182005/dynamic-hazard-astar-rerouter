"""Validation & boundary tests for the Dynamic Hazard A* Rerouter."""

from __future__ import annotations

import math

import networkx as nx

from core.astar import run_comparative_audit, run_search
from core.hazard_engine import HAZARD_TYPES, Hazard, compute_penalty_map, haversine_m


def _make_mini_grid() -> nx.MultiDiGraph:
    """Create a small 3x3 synthetic road graph around Islamabad coordinates."""
    G = nx.MultiDiGraph()
    base_lat, base_lon = 33.70, 73.05
    step = 0.005  # ~550 m

    for r in range(3):
        for c in range(3):
            node_id = r * 3 + c
            G.add_node(node_id, y=base_lat + r * step, x=base_lon + c * step)

    for r in range(3):
        for c in range(3):
            u = r * 3 + c
            for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < 3 and 0 <= nc < 3:
                    v = nr * 3 + nc
                    dist = haversine_m(G.nodes[u]["y"], G.nodes[u]["x"], G.nodes[v]["y"], G.nodes[v]["x"])
                    G.add_edge(u, v, length=dist)
    return G


def test_astar_matches_dijkstra_optimality():
    """Verify A* finds the exact same minimum cost as Dijkstra with <= expanded nodes."""
    G = _make_mini_grid()
    audit = run_comparative_audit(G, start_node=0, goal_node=8)
    assert audit["astar"].found
    assert audit["dijkstra"].found
    assert math.isclose(audit["astar"].total_cost, audit["dijkstra"].total_cost, rel_tol=1e-6)
    assert audit["astar"].nodes_expanded <= audit["dijkstra"].nodes_expanded


def test_roadblock_forces_detour_and_isolation_returns_none():
    """Verify roadblocks (Cost = inf) force a valid detour and return None when goal is isolated."""
    G = _make_mini_grid()
    midpoints = {}
    for u, v, k, data in G.edges(keys=True, data=True):
        midpoints[(u, v, k)] = (
            (G.nodes[u]["y"] + G.nodes[v]["y"]) * 0.5,
            (G.nodes[u]["x"] + G.nodes[v]["x"]) * 0.5,
            data["length"],
        )

    # Block center node (4) with a roadblock
    center_hazard = Hazard(
        lat=G.nodes[4]["y"],
        lon=G.nodes[4]["x"],
        radius_m=400.0,
        severity=10.0,
        is_roadblock=True,
    )
    penalties = compute_penalty_map(midpoints, [center_hazard])
    res = run_search(G, start_node=0, goal_node=8, penalty_map=penalties, mode="astar")
    assert res.found
    assert 4 not in res.path

    # Completely isolate goal node (8)
    goal_block = Hazard(
        lat=G.nodes[8]["y"],
        lon=G.nodes[8]["x"],
        radius_m=800.0,
        severity=10.0,
        is_roadblock=True,
    )
    penalties_blocked = compute_penalty_map(midpoints, [goal_block])
    res_blocked = run_search(G, start_node=0, goal_node=8, penalty_map=penalties_blocked, mode="astar")
    assert not res_blocked.found
    assert res_blocked.path is None


def test_haversine_admissibility_across_grid():
    """Verify Haversine h(n) never overestimates true shortest road cost h*(n) for any node."""
    G = _make_mini_grid()
    goal = 8
    glat, glon = G.nodes[goal]["y"], G.nodes[goal]["x"]
    for node_id in G.nodes:
        h_n = haversine_m(G.nodes[node_id]["y"], G.nodes[node_id]["x"], glat, glon)
        true_cost = run_search(G, start_node=node_id, goal_node=goal, mode="dijkstra").total_cost
        assert h_n <= true_cost + 1e-6


def test_vip_security_closure_forces_detour():
    """Verify the VIP Movement / Security Closure preset prunes blocked edges and detours cleanly."""
    G = _make_mini_grid()
    midpoints = {
        (u, v, k): (
            (G.nodes[u]["y"] + G.nodes[v]["y"]) * 0.5,
            (G.nodes[u]["x"] + G.nodes[v]["x"]) * 0.5,
            data["length"],
        )
        for u, v, k, data in G.edges(keys=True, data=True)
    }

    vip_spec = HAZARD_TYPES["VIP Movement / Security Closure"]
    assert vip_spec.default_roadblock is True

    vip_closure = Hazard(
        lat=G.nodes[4]["y"],
        lon=G.nodes[4]["x"],
        radius_m=400.0,
        severity=vip_spec.default_severity,
        is_roadblock=vip_spec.default_roadblock,
        hazard_type=vip_spec.name,
    )
    penalties = compute_penalty_map(midpoints, [vip_closure])
    assert any(math.isinf(c) for c in penalties.values())

    res = run_search(G, start_node=0, goal_node=8, penalty_map=penalties, mode="astar")
    assert res.found
    assert 4 not in res.path


def test_overlapping_soft_hazards_compound_without_mutating_graph():
    """Verify overlapping soft hazards multiply penalties accurately while keeping base graph G immutable."""
    G = _make_mini_grid()
    midpoints = {
        (u, v, k): (
            (G.nodes[u]["y"] + G.nodes[v]["y"]) * 0.5,
            (G.nodes[u]["x"] + G.nodes[v]["x"]) * 0.5,
            data["length"],
        )
        for u, v, k, data in G.edges(keys=True, data=True)
    }
    edge_key = (0, 1, 0)
    mid_lat, mid_lon, base_len = midpoints[edge_key]

    h1 = Hazard(lat=mid_lat, lon=mid_lon, radius_m=300.0, severity=4.0, is_roadblock=False)
    h2 = Hazard(lat=mid_lat, lon=mid_lon, radius_m=500.0, severity=2.0, is_roadblock=False)
    penalties = compute_penalty_map(midpoints, [h1, h2])

    # At d_mid == 0, multipliers are (1 + 4.0) * (1 + 2.0) = 15.0
    assert math.isclose(penalties[edge_key], base_len * 15.0, rel_tol=1e-6)
    # Underlying NetworkX graph must remain unmutated
    assert math.isclose(G[0][1][0]["length"], base_len, rel_tol=1e-9)
