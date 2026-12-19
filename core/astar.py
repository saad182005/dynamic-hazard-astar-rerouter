"""Partner B Module: Pure-Python min-heap A*, Dijkstra & Greedy Best-First engine.

Completely independent of proprietary routing APIs and NetworkX's built-in
shortest-path solvers. Uses a strictly admissible Haversine heuristic h(n) <= h*(n).
"""

from __future__ import annotations

import heapq
import math
import time
from dataclasses import dataclass
from typing import Dict, List, Literal, Optional, Tuple

import networkx as nx

from core.hazard_engine import EdgeKey, haversine_m

SearchMode = Literal["astar", "dijkstra", "greedy"]


@dataclass
class SearchResult:
    """Telemetry and path output from a single graph search run."""

    mode: SearchMode
    path: Optional[List[int]]
    total_cost: float
    physical_distance_m: float
    nodes_expanded: int
    runtime_ms: float
    explored_nodes: List[int]

    @property
    def found(self) -> bool:
        return self.path is not None and len(self.path) > 0


def _best_edge_cost(
    G: nx.MultiDiGraph,
    u: int,
    v: int,
    penalty_map: Optional[Dict[EdgeKey, float]],
) -> Tuple[float, float]:
    """Return (min_effective_cost, corresponding_physical_length_m) across parallel edges."""
    # MultiDiGraph can store multiple parallel edges (keys k) between the same two intersections (u, v)
    edge_bundle = G[u][v]
    best_cost = math.inf
    best_phys = math.inf

    for k, data in edge_bundle.items():
        phys_len = float(data.get("length", 1.0))
        # Use dynamic hazard cost if this edge is penalized; otherwise use base physical length
        if penalty_map is not None and (u, v, k) in penalty_map:
            cost = penalty_map[(u, v, k)]
        else:
            cost = phys_len

        # Keep the lowest-cost open lane between u and v
        if cost < best_cost:
            best_cost = cost
            best_phys = phys_len

    return best_cost, best_phys


def run_search(
    G: nx.MultiDiGraph,
    start_node: int,
    goal_node: int,
    penalty_map: Optional[Dict[EdgeKey, float]] = None,
    mode: SearchMode = "astar",
) -> SearchResult:
    """Execute custom min-heap graph search from `start_node` to `goal_node`.

    Modes:
      - "astar":    f(n) = g(n) + h(n)   (optimal & admissible)
      - "dijkstra": f(n) = g(n)          (Uniform Cost Search baseline)
      - "greedy":   f(n) = h(n)          (Greedy Best-First Search baseline)
    """
    # Start high-resolution monotonic timer for latency benchmarking
    t0 = time.perf_counter()

    # Trivial edge case: Origin and Destination snapped to the exact same intersection
    if start_node == goal_node:
        return SearchResult(
            mode=mode,
            path=[start_node],
            total_cost=0.0,
            physical_distance_m=0.0,
            nodes_expanded=0,
            runtime_ms=(time.perf_counter() - t0) * 1000.0,
            explored_nodes=[start_node],
        )

    # Cache destination coordinates once so heuristic evaluations stay fast
    nodes = G.nodes
    goal_lat = float(nodes[goal_node]["y"])
    goal_lon = float(nodes[goal_node]["x"])

    def heuristic(node_id: int) -> float:
        # Dijkstra is uninformed (h = 0); A* and Greedy use admissible great-circle Haversine distance
        if mode == "dijkstra":
            return 0.0
        nd = nodes[node_id]
        return haversine_m(float(nd["y"]), float(nd["x"]), goal_lat, goal_lon)

    # g_score: hazard-weighted dynamic cost minimized by A*/Dijkstra
    # phys_score: true physical road meters driven (so UI reports real km even under soft penalties)
    g_score: Dict[int, float] = {start_node: 0.0}
    phys_score: Dict[int, float] = {start_node: 0.0}
    came_from: Dict[int, int] = {}      # Parent pointers for path reconstruction
    closed: set[int] = set()            # Already-expanded nodes (O(1) membership check)
    explored_order: List[int] = []      # Chronological expansion order for frontier visualization

    h_start = heuristic(start_node)
    f_start = h_start if mode in ("astar", "greedy") else 0.0

    # Min-heap entries: (priority_f, tie_breaker_counter, node_id)
    # `counter` breaks ties deterministically in FIFO order when two nodes share the same f(n)
    counter = 0
    open_heap: List[Tuple[float, int, int]] = [(f_start, counter, start_node)]

    while open_heap:
        # Pop the frontier node with the lowest priority f(n)
        _, _, current = heapq.heappop(open_heap)

        # Lazily skip stale duplicate heap entries (Python heapq has no decrease-key)
        if current in closed:
            continue
        closed.add(current)
        explored_order.append(current)

        # Goal reached: walk backward through parent pointers and reverse to get Start -> Goal path
        if current == goal_node:
            path: List[int] = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()

            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return SearchResult(
                mode=mode,
                path=path,
                total_cost=g_score[goal_node],
                physical_distance_m=phys_score[goal_node],
                nodes_expanded=len(closed),
                runtime_ms=elapsed_ms,
                explored_nodes=explored_order,
            )

        current_g = g_score[current]
        current_phys = phys_score[current]

        # Expand all valid outgoing directed road segments from `current`
        for neighbor in G.neighbors(current):
            if neighbor in closed:
                continue

            edge_cost, edge_phys = _best_edge_cost(G, current, neighbor, penalty_map)
            if math.isinf(edge_cost):
                # Pruned roadblock branch (Cost = inf)
                continue

            # Relaxation step: update neighbor if this path achieves a lower dynamic cost
            tentative_g = current_g + edge_cost
            if tentative_g < g_score.get(neighbor, math.inf):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                phys_score[neighbor] = current_phys + edge_phys

                # Compute priority according to the selected search strategy
                if mode == "astar":
                    priority = tentative_g + heuristic(neighbor)
                elif mode == "dijkstra":
                    priority = tentative_g
                else:  # greedy
                    priority = heuristic(neighbor)

                counter += 1
                heapq.heappush(open_heap, (priority, counter, neighbor))

    # No viable route (e.g., goal completely isolated by roadblocks)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return SearchResult(
        mode=mode,
        path=None,
        total_cost=math.inf,
        physical_distance_m=math.inf,
        nodes_expanded=len(closed),
        runtime_ms=elapsed_ms,
        explored_nodes=explored_order,
    )


def run_comparative_audit(
    G: nx.MultiDiGraph,
    start_node: int,
    goal_node: int,
    penalty_map: Optional[Dict[EdgeKey, float]] = None,
) -> Dict[SearchMode, SearchResult]:
    """Run A*, Dijkstra, and Greedy Best-First side-by-side for benchmarking."""
    return {
        "astar": run_search(G, start_node, goal_node, penalty_map, mode="astar"),
        "dijkstra": run_search(G, start_node, goal_node, penalty_map, mode="dijkstra"),
        "greedy": run_search(G, start_node, goal_node, penalty_map, mode="greedy"),
    }
