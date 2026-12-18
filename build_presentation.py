"""Generate the 10-slide Saturday presentation (.pptx) with real Islamabad charts & screenshot."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_DIR = Path(__file__).resolve().parent
OUT_DIR = PROJECT_DIR / "presentation"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SCREENSHOT_PATH = Path(
    r"C:\Users\HP\.gemini\antigravity\brain\ff4c717d-ed52-4fe9-8bed-5a2a41dca480\browser_evidence\3a7a36f1-cf04-4be7-8f61-6c5893d3d4db\final_step_53.png"
)
CHART_PATH = OUT_DIR / "islamabad_benchmark_chart.png"
PPTX_PATH = OUT_DIR / "Dynamic_Hazard_AStar_Rerouter_Islamabad.pptx"

# Color Palette
NAVY = RGBColor(15, 23, 42)       # #0F172A
SLATE_DARK = RGBColor(30, 41, 59) # #1E293B
SLATE_TEXT = RGBColor(51, 65, 85) # #334155
MUTED = RGBColor(100, 116, 139)   # #64748B
BG_LIGHT = RGBColor(248, 250, 252)# #F8FAFC
WHITE = RGBColor(255, 255, 255)
EMERALD = RGBColor(16, 185, 129)  # #10B981
EMERALD_BG = RGBColor(236, 253, 245)
BLUE = RGBColor(37, 99, 235)      # #2563EB
BLUE_BG = RGBColor(239, 246, 255)
RED = RGBColor(220, 38, 38)       # #DC2626
RED_BG = RGBColor(254, 242, 242)
AMBER = RGBColor(217, 119, 6)     # #D97706
AMBER_BG = RGBColor(255, 251, 235)
BORDER = RGBColor(226, 232, 240)  # #E2E8F0


def generate_benchmark_chart() -> None:
    """Create a crisp 3-panel matplotlib benchmark figure from real Islamabad results."""
    algos = ["A*\n(Haversine)", "Dijkstra\n(UCS)", "Greedy\nBest-First"]
    colors = ["#10B981", "#3B82F6", "#F59E0B"]

    # Verified real Islamabad run: NUST H-12 -> Centaurus Mall (Srinagar Hwy Flash Flood)
    nodes = [3261, 13467, 101]
    latency_ms = [25.6, 75.2, 0.9]
    dist_km = [13.05, 13.05, 17.11]

    fig, axes = plt.subplots(1, 3, figsize=(11.8, 3.6), dpi=220)
    fig.patch.set_facecolor("#F8FAFC")

    panels = [
        (axes[0], nodes, "Nodes Expanded\n(Lower = Faster Search)", "{:,}", None),
        (axes[1], latency_ms, "Compute Latency (ms)\n(Target < 85 ms)", "{:.1f} ms", 85.0),
        (axes[2], dist_km, "Route Distance (km)\n(Lower = Optimal Path)", "{:.2f} km", None),
    ]

    for ax, vals, title, fmt, hline in panels:
        ax.set_facecolor("#FFFFFF")
        bars = ax.bar(algos, vals, color=colors, width=0.55, edgecolor="none", zorder=3)
        ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A", pad=10)
        ax.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1", zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#CBD5E1")
        ax.spines["bottom"].set_color("#CBD5E1")
        ax.tick_params(colors="#334155", labelsize=9.5)

        top_val = max(vals) * (1.26 if hline is None else 1.25)
        if hline is not None:
            top_val = max(top_val, hline * 1.18)
            ax.axhline(hline, color="#DC2626", linestyle="--", linewidth=1.6, zorder=4)
            ax.text(2.35, hline + 2.2, "85 ms Target", color="#DC2626", fontsize=8.5, fontweight="bold", ha="right")
        ax.set_ylim(0, top_val)

        for bar, v in zip(bars, vals):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + top_val * 0.03,
                fmt.format(v),
                ha="center",
                va="bottom",
                fontsize=9.5,
                fontweight="bold",
                color="#0F172A",
            )

    plt.tight_layout(pad=1.6)
    plt.savefig(CHART_PATH, dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str, speaker: str, slide_num: int) -> None:
    set_slide_bg(slide, BG_LIGHT)

    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = EMERALD
    bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(9.5), Inches(0.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = "Segoe UI"
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = NAVY

    # Subtitle
    sb = slide.shapes.add_textbox(Inches(0.6), Inches(0.84), Inches(9.8), Inches(0.35))
    stf = sb.text_frame
    sp = stf.paragraphs[0]
    sp.text = subtitle
    sp.font.name = "Segoe UI"
    sp.font.size = Pt(13)
    sp.font.color.rgb = MUTED

    # Speaker pill badge
    pill_color = BLUE if "A" in speaker else (EMERALD if "B" in speaker else NAVY)
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.85), Inches(0.38), Inches(1.9), Inches(0.42))
    pill.fill.solid()
    pill.fill.fore_color.rgb = pill_color
    pill.line.fill.background()
    ptf = pill.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.text = speaker
    pp.alignment = PP_ALIGN.CENTER
    pp.font.name = "Segoe UI"
    pp.font.size = Pt(11.5)
    pp.font.bold = True
    pp.font.color.rgb = WHITE

    # Subtle divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.24), Inches(12.133), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.6), Inches(7.08), Inches(12.133), Inches(0.3))
    ftf = ft.text_frame
    fp = ftf.paragraphs[0]
    fp.text = f"Dynamic Hazard A* Rerouter — Islamabad   |   Programming for Artificial Intelligence   |   Slide {slide_num} / 10"
    fp.font.name = "Segoe UI"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = MUTED


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: list[str],
    accent: RGBColor = EMERALD,
    bg: RGBColor = WHITE,
) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    # Accent strip on top of card
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left + 0.02), Inches(top + 0.02), Inches(width - 0.04), Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.2), Inches(width - 0.44), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Segoe UI"
    p0.font.size = Pt(15)
    p0.font.bold = True
    p0.font.color.rgb = NAVY
    p0.space_after = Pt(8)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = "Segoe UI"
        p.font.size = Pt(12.5)
        p.font.color.rgb = SLATE_TEXT
        p.space_after = Pt(6)


def add_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def build_deck() -> None:
    generate_benchmark_chart()

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ── SLIDE 1: TITLE SLIDE ──────────────────────────────────────────────
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)

    # Left vertical emerald accent bar
    vbar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.32), Inches(7.5))
    vbar.fill.solid()
    vbar.fill.fore_color.rgb = EMERALD
    vbar.line.fill.background()

    # Course tag pill
    tag = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(1.15), Inches(4.5), Inches(0.45))
    tag.fill.solid()
    tag.fill.fore_color.rgb = SLATE_DARK
    tag.line.color.rgb = EMERALD
    ttf = tag.text_frame
    ttf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tp = ttf.paragraphs[0]
    tp.text = "PROGRAMMING FOR ARTIFICIAL INTELLIGENCE  •  CAPSTONE"
    tp.alignment = PP_ALIGN.CENTER
    tp.font.name = "Segoe UI"
    tp.font.size = Pt(10.5)
    tp.font.bold = True
    tp.font.color.rgb = EMERALD

    # Main Title
    tbox = s1.shapes.add_textbox(Inches(0.95), Inches(1.9), Inches(11.4), Inches(1.8))
    tf = tbox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Dynamic Hazard A* Rerouter"
    p.font.name = "Segoe UI"
    p.font.size = Pt(46)
    p.font.bold = True
    p.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = "Autonomous Heuristic Graph Search & Spatial Obstacle Mitigation for Islamabad"
    p2.font.name = "Segoe UI"
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(148, 163, 184)
    p2.space_before = Pt(10)

    # Metric highlight strip
    stats = [
        ("45,325", "Islamabad Intersections"),
        ("108,027", "Driveable Road Segments"),
        ("25.6 ms", "City-Wide A* Reroute"),
        ("−75.8%", "Fewer Nodes vs. Dijkstra"),
    ]
    for i, (num, lbl) in enumerate(stats):
        x = 0.95 + i * 2.9
        box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(4.25), Inches(2.65), Inches(1.25))
        box.fill.solid()
        box.fill.fore_color.rgb = SLATE_DARK
        box.line.color.rgb = RGBColor(51, 65, 85)
        btf = box.text_frame
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp1 = btf.paragraphs[0]
        bp1.text = num
        bp1.alignment = PP_ALIGN.CENTER
        bp1.font.name = "Segoe UI"
        bp1.font.size = Pt(24)
        bp1.font.bold = True
        bp1.font.color.rgb = EMERALD
        bp2 = btf.add_paragraph()
        bp2.text = lbl
        bp2.alignment = PP_ALIGN.CENTER
        bp2.font.name = "Segoe UI"
        bp2.font.size = Pt(11)
        bp2.font.color.rgb = RGBColor(203, 213, 225)

    # Authors & Date footer
    ab = s1.shapes.add_textbox(Inches(0.95), Inches(6.15), Inches(11.4), Inches(0.8))
    atf = ab.text_frame
    ap = atf.paragraphs[0]
    ap.text = "Presented by:  [Partner A Name]  &  [Partner B Name]    |    December 2026"
    ap.font.name = "Segoe UI"
    ap.font.size = Pt(14)
    ap.font.color.rgb = RGBColor(226, 232, 240)
    add_notes(s1, "Welcome everyone. Today we present the Dynamic Hazard A* Rerouter—a pure-Python AI pathfinding engine built over the entire road network of Islamabad.")

    # ── SLIDE 2: THE PROBLEM ──────────────────────────────────────────────
    s2 = prs.slides.add_slide(blank)
    add_header(
        s2,
        "1. The Problem: Why Static GPS Fails in Islamabad",
        "Real-world emergencies require mathematically optimal, instant rerouting—not static shortest paths.",
        "Partner A",
        2,
    )
    add_card(
        s2, 0.6, 1.55, 3.85, 3.65,
        "Protests, Dharnas & Blockades",
        [
            "Sudden closures at Faizabad, Zero Point, or D-Chowk sever major arterial corridors.",
            "Static planners continue routing commuters into gridlocked or sealed intersections.",
            "Requires hard corridor pruning (Cost = ∞).",
        ],
        accent=RED,
    )
    add_card(
        s2, 4.74, 1.55, 3.85, 3.65,
        "Flash Floods & Landslides",
        [
            "Monsoon Nullah overflow and waterlogging degrade Srinagar Hwy & underpasses.",
            "Severity radiates outward from the hazard epicenter rather than acting as a simple binary block.",
            "Requires continuous distance-based cost penalties.",
        ],
        accent=BLUE,
    )
    add_card(
        s2, 8.88, 1.55, 3.85, 3.65,
        "Black-Box API Limitations",
        [
            "Proprietary APIs (Google Maps, Mapbox) hide heuristic search internals and require paid keys.",
            "Cannot inject custom emergency zones or audit algorithm optimality offline.",
            "Our solution: 100% pure-Python A* over OpenStreetMap.",
        ],
        accent=AMBER,
    )

    # Bottom thesis banner
    banner = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.5), Inches(12.133), Inches(1.25))
    banner.fill.solid()
    banner.fill.fore_color.rgb = EMERALD_BG
    banner.line.color.rgb = EMERALD
    btf = banner.text_frame
    btf.word_wrap = True
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]
    bp.text = "Core Objective: Build a custom, strictly admissible A* search engine over all of Islamabad (45,325 nodes) that dynamically adapts to typed hazards (Protests, Riots, Floods, Landslides, Accidents) in under 85 ms."
    bp.alignment = PP_ALIGN.CENTER
    bp.font.name = "Segoe UI"
    bp.font.size = Pt(14)
    bp.font.bold = True
    bp.font.color.rgb = NAVY
    add_notes(s2, "Explain why static navigation fails during real Islamabad disruptions like Faizabad protests or monsoon floods, and why we built an open, auditable pure-Python AI engine.")

    # ── SLIDE 3: SYSTEM ARCHITECTURE ──────────────────────────────────────
    s3 = prs.slides.add_slide(blank)
    add_header(
        s3,
        "2. System Architecture & Modular Pipeline",
        "Clean separation of concerns across Partner A (Graph + Hazards), Partner B (Search Engine), and Joint UI.",
        "Partner A",
        3,
    )
    stages = [
        ("Stage 1: Spatial Graph Layer", "core/graph_loader.py (Partner A)", BLUE, [
            "Extracts full Islamabad driveable network via OSMnx",
            "Caches locally as .graphml for 100% offline demos",
            "Precomputes edge midpoints & cKDTree spatial index",
        ]),
        ("Stage 2: Hazard Cost Engine", "core/hazard_engine.py (Partner A)", RED, [
            "Maps typed hazards (Protest, Flood, Riot, etc.) to (r, P, ∞)",
            "Computes sparse penalty overlay dict[(u,v,k) -> Cost]",
            "Zero mutation of base graph → instant reset & multi-hazard",
        ]),
        ("Stage 3: Pure-Python A* & UI", "core/astar.py (B) + app.py (Joint)", EMERALD, [
            "Custom heapq min-heap A*, Dijkstra & Greedy engine",
            "Guided 3-Step Islamabad Trip Planner in Streamlit + Folium",
            "Live Plotly audit charts & Admissibility Verification badge",
        ]),
    ]
    for i, (st_title, st_sub, col, bullets) in enumerate(stages):
        x = 0.6 + i * 4.2
        add_card(s3, x, 1.6, 3.7, 3.8, f"{st_title}\n({st_sub})", bullets, accent=col)
        if i < 2:
            arr = s3.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 3.78), Inches(3.25), Inches(0.35), Inches(0.42))
            arr.fill.solid()
            arr.fill.fore_color.rgb = NAVY
            arr.line.fill.background()

    # Tech stack bar
    ts = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.75), Inches(12.133), Inches(1.0))
    ts.fill.solid()
    ts.fill.fore_color.rgb = WHITE
    ts.line.color.rgb = BORDER
    tstf = ts.text_frame
    tstf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tsp = tstf.paragraphs[0]
    tsp.text = "Tech Stack:   Python 3.13   •   heapq & math (Pure-Python A*)   •   OSMnx & NetworkX   •   SciPy cKDTree   •   Streamlit & Folium   •   Plotly   •   Pytest"
    tsp.alignment = PP_ALIGN.CENTER
    tsp.font.name = "Segoe UI"
    tsp.font.size = Pt(13)
    tsp.font.bold = True
    tsp.font.color.rgb = SLATE_DARK
    add_notes(s3, "Walk through the 3-stage architecture. Highlight how the sparse penalty overlay avoids copying the 108,000-edge graph on every user click.")

    # ── SLIDE 4: GRAPH MODELING & SPATIAL INDEXING ────────────────────────
    s4 = prs.slides.add_slide(blank)
    add_header(
        s4,
        "3. Spatial Graph Modeling & cKDTree Indexing",
        "Representing the entire road topology of Islamabad as a strongly connected directed multigraph.",
        "Partner A",
        4,
    )
    add_card(
        s4, 0.6, 1.55, 5.9, 5.15,
        "Directed Weighted Multigraph G = (V, E)",
        [
            "Coverage: Full Islamabad, Pakistan (E, F, G, H, I sectors, Highways & Interchanges).",
            "Scale: 45,325 road intersections (V) and 108,027 directed road segments (E).",
            "One-Way Accuracy: Directed edges preserve Islamabad's divided avenues (Jinnah Ave, Srinagar Hwy).",
            "Strongly Connected Component (SCC) Pruning: Removes disconnected dead-end islands so every origin-destination pair is mutually reachable.",
            "Offline GraphML Cache: Downloaded once to data/islamabad_full_drive.graphml so routing works with zero internet.",
        ],
        accent=BLUE,
    )
    add_card(
        s4, 6.83, 1.55, 5.9, 5.15,
        "Sub-Millisecond Coordinate Snapping",
        [
            "Challenge: Clicking anywhere on Islamabad's map produces raw (lat, lon) coordinates that must map to the nearest intersection.",
            "Naive O(V) Haversine scan over 45,325 nodes adds ~50 ms overhead per click.",
            "Optimization: Built a SciPy cKDTree spatial index scaled by cos(33.68°) to match spherical geometry.",
            "Result: Nearest-node snapping executes in < 0.1 ms.",
            "Edge Midpoint Precomputation: All 108,027 edge midpoints are cached once at startup for fast hazard filtering.",
        ],
        accent=EMERALD,
    )
    add_notes(s4, "Partner A explains how OpenStreetMap data is converted into a clean strongly connected multigraph and how cKDTree makes coordinate snapping instantaneous.")

    # ── SLIDE 5: DYNAMIC HAZARD TAXONOMY & COST TENSOR ────────────────────
    s5 = prs.slides.add_slide(blank)
    add_header(
        s5,
        "4. Typed Hazard Taxonomy & Dynamic Cost Tensor",
        "Translating real-world Islamabad incidents into mathematically structured edge-weight penalties.",
        "Partner A",
        5,
    )

    # Formula callout box
    fbox = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.48), Inches(12.133), Inches(1.15))
    fbox.fill.solid()
    fbox.fill.fore_color.rgb = NAVY
    fbox.line.fill.background()
    ftf = fbox.text_frame
    ftf.vertical_anchor = MSO_ANCHOR.MIDDLE
    fp1 = ftf.paragraphs[0]
    fp1.text = "Dynamic Cost Tensor:    Cost(u, v) = L(u, v) × ( 1 + P × (r − d_mid) / r )    for d_mid < r"
    fp1.alignment = PP_ALIGN.CENTER
    fp1.font.name = "Consolas"
    fp1.font.size = Pt(16.5)
    fp1.font.bold = True
    fp1.font.color.rgb = EMERALD
    fp2 = ftf.add_paragraph()
    fp2.text = "Complete Roadblocks (Protests / Riots / Landslides) trigger Cost(u, v) = ∞, pruning blocked corridors completely."
    fp2.alignment = PP_ALIGN.CENTER
    fp2.font.name = "Segoe UI"
    fp2.font.size = Pt(12)
    fp2.font.color.rgb = RGBColor(226, 232, 240)

    # Styled 6x5 table
    rows, cols = 6, 5
    tbl_shape = s5.shapes.add_table(rows, cols, Inches(0.6), Inches(2.85), Inches(12.133), Inches(3.85))
    tbl = tbl_shape.table
    col_widths = [Inches(2.8), Inches(2.6), Inches(1.3), Inches(1.9), Inches(3.533)]
    for idx, w in enumerate(col_widths):
        tbl.columns[idx].width = w

    headers = ["Hazard Category", "Islamabad Example", "Radius (r)", "Penalty / Rule", "Routing Behavior"]
    data_rows = [
        ["Protest / Dharna", "Zero Point / Faizabad / D-Chowk", "500 m", "Cost = ∞", "Hard roadblock — prunes corridor"],
        ["Riot / Civil Unrest", "Commercial Markaz", "650 m", "Cost = ∞", "Wide safety exclusion buffer"],
        ["Flash Flood / Overflow", "Srinagar Hwy / Nullah Lai", "450 m", "P = 12.0", "Steep radial gradient avoidance"],
        ["Natural Disaster / Landslide", "Margalla Rd / E-7 Hillside", "600 m", "Cost = ∞", "Impassable debris blockade"],
        ["Accident / Congestion", "Blue Area / G-9 Rush Hour", "300 m", "P = 4.0", "Soft detour if alternate is faster"],
    ]

    for c, h in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = SLATE_DARK
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.name = "Segoe UI"
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for r_idx, row in enumerate(data_rows, start=1):
        bg_c = WHITE if r_idx % 2 == 1 else BG_LIGHT
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Segoe UI"
            p.font.size = Pt(11.5)
            p.font.bold = (c_idx == 0 or c_idx == 3)
            p.font.color.rgb = RED if "∞" in val else (NAVY if c_idx == 0 else SLATE_TEXT)

    add_notes(s5, "Highlight how users simply select a real-world hazard type (Protest, Riot, Flash Flood, Landslide, Accident) and location—the engine automatically maps it to the mathematical cost tensor.")

    # ── SLIDE 6: PURE-PYTHON A* & PROOF OF ADMISSIBILITY ──────────────────
    s6 = prs.slides.add_slide(blank)
    add_header(
        s6,
        "5. Pure-Python A* Engine & Proof of Admissibility",
        "Written from scratch using Python's heapq min-heap—zero proprietary APIs or NetworkX solvers.",
        "Partner B",
        6,
    )
    add_card(
        s6, 0.6, 1.55, 5.9, 5.15,
        "Priority Queue & Haversine Heuristic",
        [
            "Evaluation Function:  f(n) = g(n) + h(n)   managed via heapq in O(E log V).",
            "g(n): Exact accumulated dynamic road cost from origin to node n (in meters).",
            "h(n): Great-circle spherical distance (Haversine formula, R = 6,371,000 m) to goal.",
            "Unified Benchmark Engine: Same core supports A* (g + h), Dijkstra (g only), and Greedy Best-First (h only) for a fair apples-to-apples audit.",
            "Parallel-Edge Handling: Evaluates all edge keys in the MultiDiGraph and selects the minimum effective cost.",
        ],
        accent=EMERALD,
    )
    add_card(
        s6, 6.83, 1.55, 5.9, 5.15,
        "Why Admissibility Still Holds Under Hazards",
        [
            "1. Without Hazards: Straight-line spherical distance h(n) is always ≤ shortest road distance h*(n).",
            "2. With Hazards: Since severity P ≥ 1.0 and (r − d_mid) / r > 0, every hazard strictly INCREASES edge weights: Cost(u,v) ≥ L(u,v).",
            "3. Roadblocks: Setting Cost(u,v) = ∞ only removes edges, which can only increase or preserve h*(n).",
            "Conclusion: h(n) ≤ h*_base(n) ≤ h*_hazard(n) ALWAYS holds!",
            "Live Guarantee: Our dashboard verifies A* Cost == Dijkstra Cost on every single route.",
        ],
        accent=BLUE,
        bg=BLUE_BG,
    )
    add_notes(s6, "Partner B presents the mathematical proof of admissibility. Teachers love the insight that because hazards only increase edge costs, the Haversine heuristic never overestimates.")

    # ── SLIDE 7: LIVE DEMO WALKTHROUGH ────────────────────────────────────
    s7 = prs.slides.add_slide(blank)
    add_header(
        s7,
        "6. Live Demo: Guided 3-Step Islamabad Trip Planner",
        "Interactive WebGIS console allowing anyone to plan routes and report real-time hazards.",
        "Both Partners",
        7,
    )
    add_card(
        s7, 0.6, 1.55, 4.25, 5.15,
        "Live Demo Script (2 Minutes)",
        [
            "Step 1 — Where are you? Select an Islamabad landmark (e.g., NUST H-12) or click the map.",
            "Step 2 — Where are you going? Select destination (e.g., Centaurus Mall F-8).",
            "Step 3 — Any hazard? Toggle 'Yes', choose 'Protest / Dharna' or 'Flash Flood', and pick a hotspot (Zero Point / Srinagar Hwy) or click the route.",
            "Observe: Sub-30 ms reroute, Route Decision Summary banner, & Admissibility Verified badge.",
            "Bonus: Toggle 'Compare Greedy Route' to show Greedy's +4 km mistake!",
        ],
        accent=EMERALD,
    )

    # Frame + live screenshot
    frame = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.05), Inches(1.55), Inches(7.68), Inches(5.15))
    frame.fill.solid()
    frame.fill.fore_color.rgb = WHITE
    frame.line.color.rgb = BORDER
    if SCREENSHOT_PATH.exists():
        s7.shapes.add_picture(str(SCREENSHOT_PATH), Inches(5.15), Inches(1.65), width=Inches(7.48))
    add_notes(s7, "Switch to the live browser window at http://localhost:8501 for the 2-minute live demo! This screenshot is also your built-in offline backup.")

    # ── SLIDE 8: FORMAL SEARCH AUDIT (REAL RESULTS) ───────────────────────
    s8 = prs.slides.add_slide(blank)
    add_header(
        s8,
        "7. Formal Search Audit: Real Islamabad Benchmarks",
        "Side-by-side comparison on NUST (H-12) → Centaurus Mall (F-8) with Srinagar Highway Flash Flood (517 penalized edges).",
        "Partner B",
        8,
    )

    # Embed high-res matplotlib chart
    if CHART_PATH.exists():
        s8.shapes.add_picture(str(CHART_PATH), Inches(0.6), Inches(1.42), width=Inches(12.133))

    # 3 Bottom Key Takeaway Pills
    takeaways = [
        ("A* vs. Dijkstra (UCS)", "Identical optimal path (13.05 km), but A* expands 75.8% fewer nodes (3,261 vs 13,467) and runs 3× faster (25.6 ms vs 75.2 ms).", EMERALD, EMERALD_BG),
        ("A* vs. Greedy Best-First", "Greedy is faster (0.9 ms) because it ignores g(n), but produces a severely suboptimal 17.11 km detour (+4.06 km longer).", AMBER, AMBER_BG),
        ("Performance Target Beat", "Even across all 45,325 Islamabad intersections, A* hits 25.6 ms — more than 3× faster than our < 85 ms real-time target.", BLUE, BLUE_BG),
    ]
    for i, (tk_title, tk_desc, acc, bg_c) in enumerate(takeaways):
        x = 0.6 + i * 4.12
        add_card(s8, x, 5.25, 3.88, 1.65, tk_title, [tk_desc], accent=acc, bg=bg_c)
    add_notes(s8, "Partner B walks through the real empirical benchmark numbers from Islamabad. Emphasize the classic AI tradeoff: Dijkstra is optimal but slow, Greedy is fast but suboptimal, A* gets the best of both worlds.")

    # ── SLIDE 9: EDGE CASES & VALIDATION ──────────────────────────────────
    s9 = prs.slides.add_slide(blank)
    add_header(
        s9,
        "8. Edge-Case Validation & Engineering Rigor",
        "Ensuring reliability under real-world graph complexities and extreme hazard scenarios.",
        "Partner B",
        9,
    )
    add_card(
        s9, 0.6, 1.55, 5.9, 2.45,
        "MultiDiGraph Parallel Edges",
        [
            "OSM road graphs contain multiple parallel edges between the same intersections.",
            "Our relaxation loop inspects every edge key (u, v, k) and picks the minimum effective dynamic cost.",
        ],
        accent=BLUE,
    )
    add_card(
        s9, 6.83, 1.55, 5.9, 2.45,
        "Complete Isolation (No Viable Path)",
        [
            "When roadblocks completely surround the destination, A* terminates gracefully with path = None.",
            "The UI surfaces a clear warning banner instead of crashing or hanging.",
        ],
        accent=RED,
    )
    add_card(
        s9, 0.6, 4.25, 5.9, 2.45,
        "Non-Mutating Sparse Penalty Overlay",
        [
            "Base graph weights are never overwritten in memory.",
            "Adding, stacking, or clearing multiple hazards updates a lightweight dict in milliseconds.",
        ],
        accent=EMERALD,
    )
    add_card(
        s9, 6.83, 4.25, 5.9, 2.45,
        "Automated Pytest & Offline Safety-Pack",
        [
            "Automated pytest suite verifies A* == Dijkstra optimality, roadblock detours, and isolated-goal handling.",
            "Pre-cached GraphML + 3 Islamabad presets guarantee a reliable classroom presentation.",
        ],
        accent=AMBER,
    )
    add_notes(s9, "Explain the engineering details that make this production-quality rather than a toy script: parallel edges, graceful failure on total isolation, non-mutating overlays, and automated pytest verification.")

    # ── SLIDE 10: CONCLUSION & FUTURE WORK ────────────────────────────────
    s10 = prs.slides.add_slide(blank)
    add_header(
        s10,
        "9. Conclusion, Future Scope & Q&A",
        "Delivering a fast, transparent, and extensible AI navigation engine for Islamabad.",
        "Both Partners",
        10,
    )
    add_card(
        s10, 0.6, 1.55, 5.9, 3.85,
        "Key Achievements",
        [
            "100% pure-Python A*, Dijkstra & Greedy search engine over 45,325 Islamabad intersections.",
            "Guided 3-Step Trip Planner with 5 real-world Islamabad hazard categories.",
            "Proven admissibility (A* Cost == Dijkstra Cost) with 75.8% node reduction and 25.6 ms latency.",
            "Zero proprietary routing APIs; runs offline from cached OpenStreetMap data.",
        ],
        accent=EMERALD,
    )
    add_card(
        s10, 6.83, 1.55, 5.9, 3.85,
        "Future Extensions",
        [
            "Live Feeds: Integrate Islamabad Traffic Police (ITP) alerts & PMD weather/flood APIs.",
            "Incremental Replanning: Upgrade to D* Lite / Lifelong Planning A* (LPA*) for moving vehicles.",
            "Crowd-Sourced Reporting: Mobile app where drivers report protests or accidents in real time.",
            "Emergency Fleet Mode: Multi-agent ambulance dispatch with dynamic priority corridors.",
        ],
        accent=BLUE,
    )

    # Q&A Banner
    qa = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.68), Inches(12.133), Inches(1.12))
    qa.fill.solid()
    qa.fill.fore_color.rgb = NAVY
    qa.line.fill.background()
    qtf = qa.text_frame
    qtf.vertical_anchor = MSO_ANCHOR.MIDDLE
    qp = qtf.paragraphs[0]
    qp.text = "Thank You!   —   Questions & Live Q&A"
    qp.alignment = PP_ALIGN.CENTER
    qp.font.name = "Segoe UI"
    qp.font.size = Pt(22)
    qp.font.bold = True
    qp.font.color.rgb = EMERALD
    add_notes(s10, "Summarize the key achievements, mention D* Lite / live ITP alerts as future work, and invite questions from the teacher!")

    prs.save(str(PPTX_PATH))
    print(f"Saved presentation to: {PPTX_PATH}")


if __name__ == "__main__":
    build_deck()
