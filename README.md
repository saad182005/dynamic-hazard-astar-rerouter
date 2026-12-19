# Dynamic Hazard A* Rerouter — Twin Cities (Islamabad & Rawalpindi)

Autonomous Heuristic Graph Search & Real-Time Spatial Obstacle Mitigation Engine built from scratch in pure Python over the merged OpenStreetMap drivable road network of **Islamabad & Rawalpindi, Pakistan** (**68,817 intersections** · **167,819 directed road segments** · **\$0 routing APIs** · **100% offline pathfinding**).

> **Academic Project — COMSATS University Islamabad**
> - **Course:** Programming for AI
> - **Instructor:** Mr. Ahmed Afzal
> - **Authors:** **Muhammad Saad** (`FA24-BRG-043`) & **Yashal Atif** (`FA24-BRG-068`)

---

## Key Features

- **Pure-Python Search Engine (`core/astar.py`):** Custom `heapq` min-heap implementations of **A\* Search** ($f(n) = g(n) + h(n)$ with admissible great-circle Haversine heuristic), **Dijkstra (UCS)**, and **Greedy Best-First Search** — zero proprietary routing APIs and zero NetworkX shortest-path calls.
- **Non-Mutating Dynamic Hazard Engine (`core/hazard_engine.py`):** Supports 6 Twin Cities incident presets (**Protest / Dharna**, **Riot**, **Flash Flood**, **Landslide**, **Accident**, **VIP Movement / Security Closure**) with hard roadblock pruning ($\text{Cost} = \infty$) and soft radial penalty scaling $L_{(u,v)} \cdot (1 + P \cdot \frac{r - d_{\text{mid}}}{r})$.
- **Offline Twin Cities Road Network (`core/graph_loader.py`):** Pre-cached GraphML (`data/twin_cities_drive.graphml`) with `scipy.spatial.cKDTree` sub-millisecond intersection snapping and precomputed edge midpoints.
- **Warm Cartographic Geospatial Command Center (`app.py`):** Full-bleed dark-sepia map with floating frosted-glass HUD cards, guided 4-step incident confirmation flow, QGIS-style instant cached layer toggles (`A*`, `Dijkstra`, `Greedy`, `Explored Frontiers`), collapsible Plotly comparative audit drawer, and CSV export.

---

## Real Twin Cities Benchmarks (68,817 Nodes · 167,819 Edges)

| Scenario | A\* Distance | A\* Latency | A\* Nodes | Dijkstra Nodes | Node Reduction |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Saddar (RWP) → F-6 (ISB) — Baseline** | `17.23 km` | `69.4 ms` | `7,804` | `64,269` | **-87.9%** |
| **Saddar (RWP) → F-6 (ISB) — Faizabad Blocked (600 m, 237 edges)** | `19.12 km` (`+1.89 km`) | `206.3 ms` | `13,253` | `65,904` | **-79.9%** |

---

## Project Structure

```text
dynamic-hazard-rerouter/
├── app.py                              # Warm cartographic Streamlit + Folium + Plotly command center
├── core/
│   ├── graph_loader.py                 # Twin Cities OSM extraction, GraphML cache & cKDTree snapping
│   ├── hazard_engine.py                # 6 incident presets, Haversine math & sparse penalty_map overlay
│   └── astar.py                        # Custom heapq A*, Dijkstra & Greedy comparative search engine
├── data/
│   └── twin_cities_drive.graphml       # Offline cached Islamabad & Rawalpindi drivable road network
├── tests/
│   └── test_routing.py                 # 5 pytest checks (optimality, admissibility, VIP closure, compounding)
├── doc/
│   ├── report/
│   │   ├── Dynamic_Hazard_AStar_Rerouter_Report.docx
│   │   └── twin_cities_benchmark_chart.png
│   └── presentation/
│       └── Dynamic_Hazard_AStar_Rerouter_TwinCities.pptx
├── requirements.txt
└── pytest.ini
```

---

## Quick Start (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Run automated unit tests (5 tests)
pytest -v

# Launch the interactive WebGIS Command Center
streamlit run app.py
```

---

## Team Contributions

- **Muhammad Saad (`FA24-BRG-043`):** `core/graph_loader.py` (Twin Cities OSM extraction, GraphML offline cache, KD-Tree snapping) & `core/hazard_engine.py` (dynamic cost tensor, 6 incident presets & roadblock pruning)
- **Yashal Atif (`FA24-BRG-068`):** `core/astar.py` (custom min-heap A\*, Haversine admissibility, Dijkstra & Greedy comparative engine)
- **Joint:** `app.py` (warm cartographic WebGIS command center & Plotly audit), `tests/test_routing.py`, project report, and 10-minute presentation
