"""Generate the 10-slide 10-minute Twin Cities PowerPoint (.pptx) for Muhammad Saad & Yashal Atif.

Warm cartographic + COMSATS academic theme with embedded CUI logo, live Twin Cities
command center screenshot, and real Saddar -> F-6 benchmark chart.

Output:
    presentation/Dynamic_Hazard_AStar_Rerouter_TwinCities.pptx
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_DIR = Path(__file__).resolve().parent
PRES_DIR = PROJECT_DIR / "presentation"
PRES_DIR.mkdir(parents=True, exist_ok=True)

LOGO_PATH = Path(
    r"C:\Users\HP\.gemini\antigravity\brain\eb9a1d29-2583-4687-9455-53a399257ca5\.user_uploaded\media_1797606103577_533f57e0.jpg"
)
SCREENSHOT_PATH = Path(
    r"C:\Users\HP\.gemini\antigravity\brain\eb9a1d29-2583-4687-9455-53a399257ca5\browser_evidence\dd13d8c0-a985-4298-a5b0-6bfb41f30fb3\final_step_79.png"
)
CHART_PATH = PROJECT_DIR / "report" / "twin_cities_benchmark_chart.png"
OUT_PPTX = PRES_DIR / "Dynamic_Hazard_AStar_Rerouter_TwinCities.pptx"

# Warm Cartographic + Editorial Palette
BG_DARK = RGBColor(28, 23, 19)        # #1C1713
CARD_DARK = RGBColor(44, 36, 29)      # #2C241D
BG_LIGHT = RGBColor(249, 246, 240)    # #F9F6F0 (warm parchment)
CARD_LIGHT = RGBColor(255, 253, 249)  # #FFFDF9
BORDER_WARM = RGBColor(214, 200, 180) # #D6C8B4
NAVY = RGBColor(27, 54, 93)           # #1B365D
UMBER = RGBColor(45, 36, 29)          # #2D241D
MUTED = RGBColor(108, 97, 84)         # #6C6154
CREAM = RGBColor(245, 239, 230)       # #F5EFE6
SAND = RGBColor(201, 185, 163)        # #C9B9A3
FOREST = RGBColor(47, 143, 107)       # #2F8F6B
TEAL = RGBColor(78, 138, 145)         # #4E8A91
OCHRE = RGBColor(217, 155, 56)        # #D99B38
TERRACOTTA = RGBColor(200, 75, 49)    # #C84B31
WHITE = RGBColor(255, 255, 255)


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, slide_num: int, title: str, speaker: str, dark: bool = False) -> None:
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TERRACOTTA if dark else NAVY
    bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.32), Inches(9.8), Inches(0.65))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = "Calibri"
    r.font.size = Pt(26)
    r.font.bold = True
    r.font.color.rgb = CREAM if dark else NAVY

    # Speaker pill top-right
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.6), Inches(0.38), Inches(2.1), Inches(0.38))
    pill.fill.solid()
    pill.fill.fore_color.rgb = CARD_DARK if dark else RGBColor(236, 229, 217)
    pill.line.color.rgb = OCHRE if dark else BORDER_WARM
    ptf = pill.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pr = pp.add_run()
    pr.text = speaker
    pr.font.name = "Calibri"
    pr.font.size = Pt(11)
    pr.font.bold = True
    pr.font.color.rgb = OCHRE if dark else UMBER

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.02), Inches(12.0), Inches(0.32))
    ftf = ft.text_frame
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = f"Dynamic Hazard A* Rerouter (Twin Cities)  |  Muhammad Saad & Yashal Atif  |  COMSATS University Islamabad       {slide_num} / 10"
    fr.font.name = "Calibri"
    fr.font.size = Pt(9.5)
    fr.font.color.rgb = SAND if dark else MUTED


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: list[str],
    accent: RGBColor = FOREST,
    dark: bool = False,
) -> None:
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = CARD_DARK if dark else CARD_LIGHT
    box.line.color.rgb = RGBColor(78, 65, 52) if dark else BORDER_WARM
    box.line.width = Pt(1)

    # Left accent stripe
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.14), Inches(0.08), Inches(height - 0.28))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.space_after = Pt(6)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = "Calibri"
    r0.font.size = Pt(15)
    r0.font.bold = True
    r0.font.color.rgb = CREAM if dark else NAVY

    for b in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(5)
        r = p.add_run()
        r.text = f"•  {b}"
        r.font.name = "Calibri"
        r.font.size = Pt(12.5)
        r.font.color.rgb = SAND if dark else UMBER


def build_presentation() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ── SLIDE 1: TITLE SLIDE (Dark Warm Cartographic) ─────────────────────────
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, BG_DARK)

    top_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.14))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = TERRACOTTA
    top_bar.line.fill.background()

    if LOGO_PATH.exists():
        # Subtle white circle/rounded backing so CUI logo pops cleanly on dark background
        bg_logo = s1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.72), Inches(0.55), Inches(1.22), Inches(1.22))
        bg_logo.fill.solid()
        bg_logo.fill.fore_color.rgb = WHITE
        bg_logo.line.color.rgb = OCHRE
        s1.shapes.add_picture(str(LOGO_PATH), Inches(0.78), Inches(0.61), width=Inches(1.1))

    tb_uni = s1.shapes.add_textbox(Inches(2.15), Inches(0.72), Inches(9.5), Inches(0.95))
    tf_u = tb_uni.text_frame
    p_u1 = tf_u.paragraphs[0]
    r_u1 = p_u1.add_run()
    r_u1.text = "COMSATS UNIVERSITY ISLAMABAD"
    r_u1.font.name = "Calibri"
    r_u1.font.size = Pt(17)
    r_u1.font.bold = True
    r_u1.font.color.rgb = OCHRE
    p_u2 = tf_u.add_paragraph()
    r_u2 = p_u2.add_run()
    r_u2.text = "Programming for AI  •  Instructor: Mr. Ahmed Afzal"
    r_u2.font.name = "Calibri"
    r_u2.font.size = Pt(13)
    r_u2.font.color.rgb = SAND

    # Main Title Left
    tb_t = s1.shapes.add_textbox(Inches(0.72), Inches(2.15), Inches(6.2), Inches(3.2))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    pt1 = tf_t.paragraphs[0]
    rt1 = pt1.add_run()
    rt1.text = "Dynamic Hazard\nA* Rerouter"
    rt1.font.name = "Calibri"
    rt1.font.size = Pt(42)
    rt1.font.bold = True
    rt1.font.color.rgb = CREAM

    pt2 = tf_t.add_paragraph()
    pt2.space_before = Pt(12)
    rt2 = pt2.add_run()
    rt2.text = "Autonomous Heuristic Graph Search & Real-Time Obstacle Mitigation for Islamabad & Rawalpindi (Twin Cities)"
    rt2.font.name = "Calibri"
    rt2.font.size = Pt(15)
    rt2.font.color.rgb = SAND

    # Presenters Card Bottom-Left
    pc = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.72), Inches(5.45), Inches(5.9), Inches(1.35))
    pc.fill.solid()
    pc.fill.fore_color.rgb = CARD_DARK
    pc.line.color.rgb = OCHRE
    ptf = pc.text_frame
    ptf.margin_left = Inches(0.22)
    ptf.margin_top = Inches(0.16)
    pp1 = ptf.paragraphs[0]
    rp1 = pp1.add_run()
    rp1.text = "PRESENTED BY"
    rp1.font.name = "Calibri"
    rp1.font.size = Pt(10)
    rp1.font.bold = True
    rp1.font.color.rgb = OCHRE
    pp2 = ptf.add_paragraph()
    pp2.space_before = Pt(4)
    rp2 = pp2.add_run()
    rp2.text = "Muhammad Saad (FA24-BRG-043)  •  Yashal Atif (FA24-BRG-068)"
    rp2.font.name = "Calibri"
    rp2.font.size = Pt(13.5)
    rp2.font.bold = True
    rp2.font.color.rgb = CREAM
    pp3 = ptf.add_paragraph()
    pp3.space_before = Pt(2)
    rp3 = pp3.add_run()
    rp3.text = "68,817 Intersections  |  167,819 Road Segments  |  100% Offline  |  $0 API Fees"
    rp3.font.name = "Calibri"
    rp3.font.size = Pt(10.5)
    rp3.font.color.rgb = FOREST

    # Right Preview Screenshot
    if SCREENSHOT_PATH.exists():
        frame = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.0), Inches(1.95), Inches(5.75), Inches(4.85))
        frame.fill.solid()
        frame.fill.fore_color.rgb = CARD_DARK
        frame.line.color.rgb = OCHRE
        s1.shapes.add_picture(str(SCREENSHOT_PATH), Inches(7.12), Inches(2.55), width=Inches(5.5))
        cap = s1.shapes.add_textbox(Inches(7.15), Inches(2.08), Inches(5.4), Inches(0.4))
        rc = cap.text_frame.paragraphs[0].add_run()
        rc.text = "LIVE TWIN CITIES COMMAND CENTER PREVIEW"
        rc.font.name = "Calibri"
        rc.font.size = Pt(10.5)
        rc.font.bold = True
        rc.font.color.rgb = OCHRE

    # ── SLIDE 2: PROBLEM & WHY TWIN CITIES ────────────────────────────────────
    s2 = prs.slides.add_slide(blank)
    set_bg(s2, BG_LIGHT)
    add_header(s2, 2, "The Problem & Why Islamabad–Rawalpindi?", "Muhammad Saad · 1m")
    add_card(
        s2, 0.65, 1.25, 5.85, 5.4,
        "Why Standard Navigation Apps Fail Locally",
        [
            "Sudden Local Disruptions: Faizabad protests/dharnas, VIP security cordons, Nullah Lai flash floods, and Murree Rd accidents shut arteries in minutes.",
            "No Dispatcher Control: Fleets & 1122 ambulances cannot drop custom exclusion zones (radius + severity) for their own vehicles.",
            "Recurring API Fees: Google Maps & Mapbox Directions APIs cost thousands of dollars/month at fleet scale.",
            "Outage Vulnerability: Cloud routing stops completely during telecom blackouts or emergencies.",
        ],
        accent=TERRACOTTA,
    )
    add_card(
        s2, 6.82, 1.25, 5.85, 5.4,
        "Our Solution: Dynamic Hazard A* Rerouter",
        [
            "Zero Proprietary APIs: Pure-Python A*, Dijkstra & Greedy Best-First written from scratch using heapq.",
            "Merged Twin Cities Graph: 68,817 intersections & 167,819 directed road segments cached offline (58.93 MB GraphML).",
            "6 Real-World Incident Types: Protest/Dharna, Riot, Flash Flood, Landslide, Accident, and VIP / Security Closure.",
            "Instant Operator Rerouting: Mark any radius (100–1500 m), confirm reroute, and compare old vs. new path live.",
        ],
        accent=FOREST,
    )

    # ── SLIDE 3: SYSTEM ARCHITECTURE ──────────────────────────────────────────
    s3 = prs.slides.add_slide(blank)
    set_bg(s3, BG_LIGHT)
    add_header(s3, 3, "4-Layer Modular System Architecture", "Muhammad Saad · 1m")

    layers = [
        ("1. Presentation Layer (app.py)", "Warm cartographic Streamlit + Folium command center, floating frosted-glass HUDs, QGIS-style cached layer toggles, Plotly audit drawer & CSV export.", NAVY),
        ("2. Graph & Spatial Layer (core/graph_loader.py)", "OSMnx urban bbox (72.92, 33.52, 73.18, 33.76) -> largest SCC cached to twin_cities_drive.graphml; SciPy cKDTree O(log N) node snapping; precomputed edge midpoints.", TEAL),
        ("3. Dynamic Hazard Engine (core/hazard_engine.py)", "Non-mutating sparse penalty_map overlay using bounding-box pre-filter + Haversine distance; supports hard roadblocks (inf) and soft radial cost gradients.", TERRACOTTA),
        ("4. Custom Search Engine (core/astar.py)", "Pure-Python heapq min-heap solver running A*, Dijkstra (UCS), and Greedy Best-First side-by-side over NetworkX MultiDiGraph with parallel-edge handling.", FOREST),
    ]
    for i, (lt, ld, col) in enumerate(layers):
        top = 1.22 + i * 1.40
        add_card(s3, 0.65, top, 12.02, 1.22, lt, [ld], accent=col)

    # ── SLIDE 4: DYNAMIC HAZARD ENGINE & MATH ─────────────────────────────────
    s4 = prs.slides.add_slide(blank)
    set_bg(s4, BG_LIGHT)
    add_header(s4, 4, "Spatial Graph & Dynamic Hazard Mathematics", "Muhammad Saad · 1m")

    add_card(
        s4, 0.65, 1.25, 6.2, 2.55,
        "Immutable Base Graph + Sparse Overlay",
        [
            "Base NetworkX graph G is never mutated — Undo Hazard and Clear Hazards are instantaneous with zero drift.",
            "Bounding-box pre-filter skips distant edges before computing spherical Haversine distance d_mid.",
        ],
        accent=TEAL,
    )
    add_card(
        s4, 0.65, 4.02, 6.2, 2.65,
        "6 Twin Cities Incident Categories",
        [
            "Hard Roadblocks (Cost = inf): Protest / Dharna, Riot, Landslide, VIP Movement / Security Closure.",
            "Soft Radial Penalties (P >= 1.0): Flash Flood (P = 12.0), Accident / Congestion (P = 4.0).",
            "Customizable radius slider (100–1500 m) + full roadblock override toggle.",
        ],
        accent=TERRACOTTA,
    )
    add_card(
        s4, 7.12, 1.25, 5.55, 5.42,
        "Dynamic Cost Tensor Formulation",
        [
            "Hard Roadblock (d_mid < r, blocked=True):\n    Cost(u, v) = infinity  (pruned during search)",
            "Soft Radial Hazard (d_mid < r):\n    Cost(u, v) = L_(u,v) * (1 + P * (r - d_mid) / r)",
            "At Center (d_mid = 0): Cost peaks at (1 + P) * L.",
            "At Boundary (d_mid -> r): Smoothly decays to 1.0 * L.",
            "Overlapping Hazards: Multipliers compound multiplicatively (or become infinity if any is a roadblock).",
        ],
        accent=OCHRE,
        dark=True,
    )

    # ── SLIDE 5: CUSTOM SEARCH ENGINE (YASHAL) ────────────────────────────────
    s5 = prs.slides.add_slide(blank)
    set_bg(s5, BG_LIGHT)
    add_header(s5, 5, "Custom Min-Heap Search Engine (core/astar.py)", "Yashal Atif · 1m")

    add_card(
        s5, 0.65, 1.25, 12.02, 1.85,
        "Pure-Python heapq Implementation (Zero External Routing APIs)",
        [
            "Min-heap entries: (priority_f, tie_breaker_counter, node_id) for deterministic O((|V| + |E|) log |V|) execution.",
            "_best_edge_cost() inspects parallel MultiDiGraph edges, applies sparse penalty_map overrides, and prunes Cost = infinity.",
            "Cleanly handles completely isolated destinations by returning SearchResult(path=None, total_cost=inf, found=False).",
        ],
        accent=NAVY,
    )

    algos = [
        ("A* Search (Primary)", ["f(n) = g(n) + h(n)", "Admissible Haversine h(n)", "Optimal: YES", "Directional & fast — expands 80–88% fewer nodes than Dijkstra."], FOREST),
        ("Dijkstra / UCS (Baseline)", ["f(n) = g(n)  (h = 0)", "Uninformed uniform cost", "Optimal: YES", "Expands radially in all directions; verifies A* optimality."], TEAL),
        ("Greedy Best-First", ["f(n) = h(n)  (ignores g)", "Heuristic-only rush", "Optimal: NO", "Fast on open grids, but takes suboptimal detours around hazards."], OCHRE),
    ]
    for i, (at, ab, col) in enumerate(algos):
        add_card(s5, 0.65 + i * 4.10, 3.35, 3.82, 3.32, at, ab, accent=col)

    # ── SLIDE 6: HAVERSINE ADMISSIBILITY (YASHAL) ─────────────────────────────
    s6 = prs.slides.add_slide(blank)
    set_bg(s6, BG_LIGHT)
    add_header(s6, 6, "Mathematical Guarantee: Haversine Admissibility", "Yashal Atif · 1m")

    add_card(
        s6, 0.65, 1.25, 6.0, 5.4,
        "Great-Circle Haversine Heuristic h(n)",
        [
            "Measures spherical shortest distance in meters (Earth radius R = 6,371,000 m) from current node n to destination.",
            "On any real drivable road network, road distance h*(n) is always >= straight-line spherical distance:  h(n) <= h*(n).",
            "Admissibility guarantees A* pops the goal node with the exact minimum cost path.",
        ],
        accent=FOREST,
    )
    add_card(
        s6, 6.95, 1.25, 5.72, 5.4,
        "Why Optimality Holds Under Dynamic Hazards",
        [
            "Every hazard either multiplies edge length by >= 1.0 or sets Cost = infinity.",
            "Therefore true hazard-aware remaining cost can only increase:\n    h(n) <= h*(n) <= h*_hazard(n)",
            "h(n) NEVER overestimates — preserving strict A* optimality even after multiple overlapping hazards.",
            "Verified live on every route via math.isclose(A*, Dijkstra) -> OPTIMAL ✓ badge.",
        ],
        accent=OCHRE,
        dark=True,
    )

    # ── SLIDE 7: TWIN CITIES BENCHMARKS & TESTS (YASHAL) ──────────────────────
    s7 = prs.slides.add_slide(blank)
    set_bg(s7, BG_LIGHT)
    add_header(s7, 7, "Twin Cities Benchmarks & Automated Verification", "Yashal Atif · 1m")

    if CHART_PATH.exists():
        s7.shapes.add_picture(str(CHART_PATH), Inches(0.65), Inches(1.22), width=Inches(7.75))

    add_card(
        s7, 8.62, 1.22, 4.05, 5.45,
        "Verified Metrics & 5/5 Tests",
        [
            "Saddar -> F-6 Baseline: 17.23 km in 69.4 ms (7,804 vs. 64,269 Dijkstra nodes = -87.9%).",
            "Faizabad Blocked (600 m, 237 edges): 19.12 km (+1.89 km detour), -79.9% fewer nodes.",
            "Live Browser Test: 11.52 km in 55.8 ms (-84.8% nodes); VIP closure detour verified.",
            "pytest (5/5 PASSED): Optimality, Admissibility, VIP Closure, Isolation, Compounding.",
        ],
        accent=FOREST,
    )

    # ── SLIDE 8: LIVE DEMO WALKTHROUGH (BOTH) ─────────────────────────────────
    s8 = prs.slides.add_slide(blank)
    set_bg(s8, BG_DARK)
    add_header(s8, 8, "Live Interactive Demo — Twin Cities Command Center", "Saad & Yashal · 1.5m", dark=True)

    if SCREENSHOT_PATH.exists():
        s8.shapes.add_picture(str(SCREENSHOT_PATH), Inches(0.65), Inches(1.25), width=Inches(7.45))

    add_card(
        s8, 8.35, 1.25, 4.32, 5.42,
        "Live Demo Script (localhost:8501)",
        [
            "1. (Saad) Click Rawalpindi Origin & Islamabad Destination -> instant baseline A* route + OPTIMAL ✓.",
            "2. (Saad) Click Report Incident -> VIP / Security or Protest (600 m) -> click Faizabad -> Confirm Reroute.",
            "3. (Yashal) Toggle Dijkstra, Greedy & Explored Frontiers (QGIS-style instant cached layers — zero recompute!).",
            "4. (Yashal) Open bottom Formal Search Audit Plotly drawer & export CSV.",
        ],
        accent=OCHRE,
        dark=True,
    )

    # ── SLIDE 9: LIMITATIONS & FUTURE WORK (YASHAL) ───────────────────────────
    s9 = prs.slides.add_slide(blank)
    set_bg(s9, BG_LIGHT)
    add_header(s9, 9, "Limitations & Engineering Roadmap", "Yashal Atif · 45s")

    add_card(
        s9, 0.65, 1.25, 5.85, 5.4,
        "Current Project Limitations",
        [
            "Distance-Only Weights: Minimizes meters rather than speed limits or live traffic ETAs.",
            "Circular Buffers: Long highway closures require placing multiple circles instead of polygons.",
            "Visual Basemap Tiles: Pathfinding is 100% offline, while background OSM tiles require internet.",
            "Single-User Prototype: Pure-Python Streamlit app rather than multi-vehicle fleet API.",
        ],
        accent=TERRACOTTA,
    )
    add_card(
        s9, 6.82, 1.25, 5.85, 5.4,
        "Natural Next Upgrades",
        [
            "Travel-Time ETAs: Weight edges by length / maxspeed + turn penalties.",
            "Polygon Hazard Zones: Integrate Shapely point-in-polygon drawing for irregular closures.",
            "Full Visual Offline Mode: Bundle local MBTiles vector/raster tile server.",
            "Fleet Production API: Expose core/ via FastAPI + R-tree spatial edge index.",
        ],
        accent=FOREST,
    )

    # ── SLIDE 10: BUSINESS VALUE & CLOSING (SAAD) ─────────────────────────────
    s10 = prs.slides.add_slide(blank)
    set_bg(s10, BG_DARK)
    add_header(s10, 10, "Real-World Impact, Business Value & Q&A", "Muhammad Saad · 45s", dark=True)

    add_card(
        s10, 0.65, 1.25, 5.85, 4.25,
        "Who Benefits Immediately?",
        [
            "Emergency & Rescue (1122 / Ambulances): Shave minutes off response times around protests & floods.",
            "Logistics & E-Commerce Fleets: Avoid gridlock and protect delivery SLAs with $0 routing API bills.",
            "Cash-in-Transit & Security: Enforce private no-go zones without relying on public cloud APIs.",
            "Corporate & School Transport: Safe, auditable detours with CSV compliance logs.",
        ],
        accent=FOREST,
        dark=True,
    )
    add_card(
        s10, 6.82, 1.25, 5.85, 4.25,
        "4 Core Value Pillars",
        [
            "$0 Recurring API Fees — 100% self-hosted open-source stack.",
            "Instant Dispatcher Control — 6 incident presets + custom radius.",
            "Offline Resilience — keeps routing during telecom blackouts.",
            "Provable Efficiency — 80–88% fewer nodes than Dijkstra, OPTIMAL ✓.",
        ],
        accent=OCHRE,
        dark=True,
    )

    qa = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(5.78), Inches(12.02), Inches(0.95))
    qa.fill.solid()
    qa.fill.fore_color.rgb = TERRACOTTA
    qa.line.fill.background()
    qtf = qa.text_frame
    qtf.vertical_anchor = MSO_ANCHOR.MIDDLE
    qp = qtf.paragraphs[0]
    qp.alignment = PP_ALIGN.CENTER
    qr = qp.add_run()
    qr.text = "Thank You!  —  Questions & Answers   (Muhammad Saad · FA24-BRG-043  |  Yashal Atif · FA24-BRG-068)"
    qr.font.name = "Calibri"
    qr.font.size = Pt(16)
    qr.font.bold = True
    qr.font.color.rgb = WHITE

    prs.save(OUT_PPTX)
    print(f"Saved PowerPoint presentation to: {OUT_PPTX} ({OUT_PPTX.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_presentation()
