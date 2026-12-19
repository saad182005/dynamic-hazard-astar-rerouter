"""Generate the formatted COMSATS University Islamabad Word Report (.docx) with page borders.

Output:
    report/Dynamic_Hazard_AStar_Rerouter_Report.docx
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_DIR = Path(__file__).resolve().parent
REPORT_DIR = PROJECT_DIR / "report"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

LOGO_PATH = Path(
    r"C:\Users\HP\.gemini\antigravity\brain\eb9a1d29-2583-4687-9455-53a399257ca5\.user_uploaded\media_1797606103577_533f57e0.jpg"
)
APP_SCREENSHOT_PATH = Path(
    r"C:\Users\HP\.gemini\antigravity\brain\eb9a1d29-2583-4687-9455-53a399257ca5\browser_evidence\dd13d8c0-a985-4298-a5b0-6bfb41f30fb3\final_step_79.png"
)
BENCHMARK_CHART_PATH = REPORT_DIR / "twin_cities_benchmark_chart.png"
OUT_DOCX = REPORT_DIR / "Dynamic_Hazard_AStar_Rerouter_Report.docx"

# Academic color palette (COMSATS Navy + Warm Accent)
NAVY = RGBColor(27, 54, 93)       # #1B365D
TEAL = RGBColor(46, 107, 114)     # #2E6B72
CHARCOAL = RGBColor(38, 43, 51)   # #262B33
MUTED = RGBColor(96, 107, 122)    # #606B7A
TERRACOTTA = RGBColor(168, 63, 44)


def generate_benchmark_chart(out_path: Path) -> None:
    """Create a crisp Twin Cities (Saddar -> F-6) A* vs. Dijkstra benchmark chart."""
    scenarios = ["Baseline\n(Saddar -> F-6)", "Faizabad Blocked\n(600 m Protest)"]
    astar_nodes = [7804, 13253]
    dijkstra_nodes = [64269, 65904]

    x = np.arange(len(scenarios))
    width = 0.34

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.6), dpi=220)
    fig.patch.set_facecolor("white")

    # Panel 1: Nodes Expanded
    b1 = ax1.bar(x - width / 2, astar_nodes, width, label="A* (Haversine)", color="#2F8F6B")
    b2 = ax1.bar(x + width / 2, dijkstra_nodes, width, label="Dijkstra (UCS)", color="#4E8A91")
    ax1.set_title("Nodes Expanded (Lower is Better)", fontsize=10.5, fontweight="bold", color="#1B365D", pad=10)
    ax1.set_xticks(x)
    ax1.set_xticklabels(scenarios, fontsize=9)
    ax1.set_ylabel("Expanded Nodes", fontsize=9, color="#262B33")
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=False, fontsize=8.5)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax1.annotate(
            f"{h:,}",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold",
            color="#262B33",
        )

    # Panel 2: Node Reduction % Achieved by A*
    reductions = [87.9, 79.9]
    b3 = ax2.bar(scenarios, reductions, width=0.45, color=["#2F8F6B", "#C84B31"])
    ax2.set_title("Search-Space Reduction by A* vs. Dijkstra (%)", fontsize=10.5, fontweight="bold", color="#1B365D", pad=10)
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Reduction (%)", fontsize=9, color="#262B33")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    for bar in b3:
        h = bar.get_height()
        ax2.annotate(
            f"-{h:.1f}%",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
            color="#1B365D",
        )

    plt.tight_layout(pad=1.6)
    plt.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def add_page_borders(section) -> None:
    """Add a clean double-line academic border around every page in the section."""
    sect_pr = section._sectPr
    pg_borders = OxmlElement("w:pgBorders")
    pg_borders.set(qn("w:offsetFrom"), "page")
    for side in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{side}")
        border.set(qn("w:val"), "double")
        border.set(qn("w:sz"), "6")       # 6 eighths of a point
        border.set(qn("w:space"), "18")   # 18 pt from page edge
        border.set(qn("w:color"), "1B365D")
        pg_borders.append(border)
    sect_pr.append(pg_borders)


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_table_borders(table, color: str = "CBD5E1") -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tbl_pr.append(borders)


def add_page_number_field(run) -> None:
    fld_char1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instr_text = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fld_char2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fld_char3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)
    run._r.append(fld_char3)


def add_heading_1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    # Subtle bottom rule under H1 for readability
    p_pr = p._p.get_or_add_pPr()
    p_bdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="3" w:color="1B365D"/>'
        f'</w:pBdr>'
    )
    p_pr.append(p_bdr)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(15)
    run.font.bold = True
    run.font.color.rgb = NAVY


def add_heading_2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = TEAL


def add_body(doc: Document, text: str, bold_prefix: str | None = None, space_after: float = 6) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.18
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.font.name = "Calibri"
        r0.font.size = Pt(10.5)
        r0.font.bold = True
        r0.font.color.rgb = CHARCOAL
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = CHARCOAL


def add_bullet(doc: Document, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(3.5)
    p.paragraph_format.line_spacing = 1.15
    r0 = p.add_run(bold_prefix)
    r0.font.name = "Calibri"
    r0.font.size = Pt(10.5)
    r0.font.bold = True
    r0.font.color.rgb = NAVY
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = CHARCOAL


def add_callout(doc: Document, title: str, lines: list[str], fill_hex: str = "F4F6F9", accent_hex: str = "1B365D") -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, fill_hex)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=140)
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_bdr = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="D8E0EA"/>'
        f'  <w:left w:val="single" w:sz="18" w:space="0" w:color="{accent_hex}"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="D8E0EA"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="D8E0EA"/>'
        f'</w:tcBorders>'
    )
    tc_pr.append(tc_bdr)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_after = Pt(4)
    rt = p0.add_run(title)
    rt.font.name = "Calibri"
    rt.font.size = Pt(10.5)
    rt.font.bold = True
    rt.font.color.rgb = NAVY

    for idx, line in enumerate(lines):
        p = cell.add_paragraph()
        p.paragraph_format.space_after = Pt(2 if idx < len(lines) - 1 else 0)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(line)
        r.font.name = "Consolas" if ("=" in line or "Cost(" in line or "f(n)" in line or "h(n)" in line) else "Calibri"
        r.font.size = Pt(9.8)
        r.font.color.rgb = CHARCOAL

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="C7D2DF")

    # Header row
    hdr_cells = tbl.rows[0].cells
    for i, h_text in enumerate(headers):
        set_cell_shading(hdr_cells[i], "1B365D")
        set_cell_margins(hdr_cells[i], top=90, bottom=90, left=110, right=110)
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = hdr_cells[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h_text)
        r.font.name = "Calibri"
        r.font.size = Pt(10)
        r.font.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        cells = tbl.rows[r_idx + 1].cells
        bg = "F8FAFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            set_cell_shading(cells[c_idx], bg)
            set_cell_margins(cells[c_idx], top=75, bottom=75, left=110, right=110)
            cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cells[c_idx].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(val)
            r.font.name = "Calibri"
            r.font.size = Pt(9.5)
            if c_idx == 0:
                r.font.bold = True
                r.font.color.rgb = NAVY
            else:
                r.font.color.rgb = CHARCOAL

    if col_widths:
        for row in tbl.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Inches(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)


def build_report() -> None:
    generate_benchmark_chart(BENCHMARK_CHART_PATH)

    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11.0)
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)
    section.different_first_page_header_footer = True
    add_page_borders(section)

    # Running Header & Footer (Pages 2+)
    hdr_p = section.header.paragraphs[0]
    hdr_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hdr_r = hdr_p.add_run("Dynamic Hazard A* Rerouter  |  Programming for AI — COMSATS University Islamabad")
    hdr_r.font.name = "Calibri"
    hdr_r.font.size = Pt(8.5)
    hdr_r.font.color.rgb = MUTED

    ftr_p = section.footer.paragraphs[0]
    ftr_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ftr_r1 = ftr_p.add_run("Muhammad Saad (FA24-BRG-043) & Yashal Atif (FA24-BRG-068)   |   Page ")
    ftr_r1.font.name = "Calibri"
    ftr_r1.font.size = Pt(8.5)
    ftr_r1.font.color.rgb = MUTED
    ftr_r2 = ftr_p.add_run()
    ftr_r2.font.name = "Calibri"
    ftr_r2.font.size = Pt(8.5)
    ftr_r2.font.color.rgb = MUTED
    add_page_number_field(ftr_r2)

    # ═══════════════════════════════════════════════════════════════════════════
    # COVER PAGE
    # ═══════════════════════════════════════════════════════════════════════════
    spacer_top = doc.add_paragraph()
    spacer_top.paragraph_format.space_before = Pt(18)

    if LOGO_PATH.exists():
        logo_p = doc.add_paragraph()
        logo_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        logo_p.paragraph_format.space_after = Pt(10)
        logo_p.add_run().add_picture(str(LOGO_PATH), width=Inches(1.85))

    uni_p = doc.add_paragraph()
    uni_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    uni_p.paragraph_format.space_after = Pt(4)
    r_uni = uni_p.add_run("COMSATS UNIVERSITY ISLAMABAD")
    r_uni.font.name = "Calibri"
    r_uni.font.size = Pt(18)
    r_uni.font.bold = True
    r_uni.font.color.rgb = NAVY

    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_p.paragraph_format.space_after = Pt(28)
    r_sub = sub_p.add_run("SEMESTER PROJECT REPORT  •  PROGRAMMING FOR AI")
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(11)
    r_sub.font.bold = True
    r_sub.font.color.rgb = TEAL

    # Title block inside a subtle framed cover card
    title_tbl = doc.add_table(rows=1, cols=1)
    title_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tcell = title_tbl.cell(0, 0)
    set_cell_shading(tcell, "F4F6FA")
    set_cell_margins(tcell, top=220, bottom=220, left=220, right=220)
    set_table_borders(title_tbl, color="1B365D")

    tp1 = tcell.paragraphs[0]
    tp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp1.paragraph_format.space_after = Pt(8)
    rt1 = tp1.add_run("Dynamic Hazard A* Rerouter")
    rt1.font.name = "Calibri"
    rt1.font.size = Pt(24)
    rt1.font.bold = True
    rt1.font.color.rgb = NAVY

    tp2 = tcell.add_paragraph()
    tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp2.paragraph_format.space_after = Pt(0)
    rt2 = tp2.add_run(
        "Autonomous Heuristic Graph Search & Real-Time Obstacle Mitigation\n"
        "for the Twin Cities (Islamabad & Rawalpindi)"
    )
    rt2.font.name = "Calibri"
    rt2.font.size = Pt(12)
    rt2.font.italic = True
    rt2.font.color.rgb = MUTED

    sp_mid = doc.add_paragraph()
    sp_mid.paragraph_format.space_before = Pt(26)

    # Cover Metadata Table
    meta_tbl = doc.add_table(rows=5, cols=2)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(meta_tbl, color="C7D2DF")
    meta_rows = [
        ("Submitted By", "Muhammad Saad   (FA24-BRG-043)\nYashal Atif   (FA24-BRG-068)"),
        ("Course Name", "Programming for AI"),
        ("Instructor", "Mr. Ahmed Afzal"),
        ("Institution", "COMSATS University Islamabad"),
        ("Submission Date", "December 2026"),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        c0, c1 = meta_tbl.rows[idx].cells
        c0.width = Inches(2.0)
        c1.width = Inches(4.4)
        set_cell_shading(c0, "EBF0F6")
        set_cell_shading(c1, "FFFFFF")
        set_cell_margins(c0, top=100, bottom=100, left=140, right=140)
        set_cell_margins(c1, top=100, bottom=100, left=140, right=140)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        rk = p0.add_run(k)
        rk.font.name = "Calibri"
        rk.font.size = Pt(10.5)
        rk.font.bold = True
        rk.font.color.rgb = NAVY

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.line_spacing = 1.25
        rv = p1.add_run(v)
        rv.font.name = "Calibri"
        rv.font.size = Pt(10.5)
        rv.font.color.rgb = CHARCOAL

    doc.add_page_break()

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 1: EXECUTIVE SUMMARY
    # ═══════════════════════════════════════════════════════════════════════════
    add_heading_1(doc, "1. Executive Summary")
    add_body(
        doc,
        "Commuters, emergency response ambulances, and logistics fleets operating across the Twin Cities "
        "(Islamabad and Rawalpindi) regularly encounter sudden urban road disruptions—including protests and "
        "dharnas (such as Faizabad Interchange blockades), VIP protocol security closures, Nullah Lai flash floods, "
        "and major traffic accidents. Conventional navigation apps depend on paid proprietary routing APIs, react slowly "
        "to sudden local closures, and stop working during telecom blackouts.",
    )
    add_body(
        doc,
        "To address these challenges, we designed and implemented the Dynamic Hazard A* Rerouter—a self-hosted, "
        "offline-capable geospatial routing command center built completely in Python over the real drivable road "
        "network of Islamabad and Rawalpindi (68,817 intersections and 167,819 directed road segments). Rather than "
        "calling Google Maps, Mapbox, OSRM, or NetworkX's built-in shortest-path solvers, we implemented A* Search "
        "(with an admissible great-circle Haversine heuristic), Dijkstra's Algorithm (Uniform Cost Search), and "
        "Greedy Best-First Search from scratch using Python's heapq min-heap priority queue, paired with a dynamic "
        "spatial hazard penalty engine and an interactive warm cartographic WebGIS dashboard.",
    )

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 2: PROBLEM STATEMENT & OBJECTIVES
    # ═══════════════════════════════════════════════════════════════════════════
    add_heading_1(doc, "2. Problem Statement & Project Objectives")
    add_heading_2(doc, "2.1 Real-World Problem")
    add_bullet(
        doc,
        "Slow Reaction to Sudden Disruptions: ",
        "Protests, VIP security cordons, and flash floods can shut down major arteries within minutes before crowdsourced navigation apps update.",
    )
    add_bullet(
        doc,
        "Lack of Custom Dispatcher Control: ",
        "Emergency and logistics teams cannot manually mark custom exclusion zones (radius and severity) around live incidents.",
    )
    add_bullet(
        doc,
        "API Cost & Connectivity Dependency: ",
        "Commercial routing endpoints incur recurring per-request costs and become unavailable during network outages or cellular restrictions.",
    )

    add_heading_2(doc, "2.2 Core Objectives")
    add_bullet(
        doc,
        "Offline Twin Cities Road Topology: ",
        "Extract and locally cache the merged drivable road graph of Islamabad & Rawalpindi in GraphML format (data/twin_cities_drive.graphml).",
    )
    add_bullet(
        doc,
        "From-Scratch AI Search Engine: ",
        "Implement A*, Dijkstra, and Greedy Best-First Search in pure Python (heapq) and benchmark them side-by-side.",
    )
    add_bullet(
        doc,
        "Non-Mutating Dynamic Hazard Engine: ",
        "Support 6 real-world incident categories with hard roadblock pruning (Cost = inf) and soft radial penalty gradients without mutating the underlying graph.",
    )
    add_bullet(
        doc,
        "Interactive Command Center & Verification: ",
        "Deliver a smooth WebGIS dashboard with QGIS-style instant layer toggles, guided reroute confirmation, Plotly audit charts, CSV export, and automated pytest verification.",
    )

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 3: TOOLS, LIBRARIES & TECHNOLOGY STACK
    # ═══════════════════════════════════════════════════════════════════════════
    add_heading_1(doc, "3. Tools, Libraries & Technology Stack")
    add_styled_table(
        doc,
        headers=["Layer", "Tool / Library", "Role in the Project"],
        rows=[
            ["Language", "Python 3.13", "Core search algorithms, spatial hazard math, and WebGIS application"],
            ["OSM Extraction", "OSMnx (v2.2.0)", "Downloads drivable Twin Cities OpenStreetMap network and caches GraphML"],
            ["Graph Engine", "NetworkX", "Stores directed road topology (MultiDiGraph) with coordinates & lengths"],
            ["Priority Queue", "heapq (Python stdlib)", "Min-heap open frontier for custom A*, Dijkstra, and Greedy Best-First"],
            ["Spatial Index", "SciPy cKDTree + NumPy", "Sub-millisecond O(log N) click-to-intersection snapping across 68,817 nodes"],
            ["Web Framework", "Streamlit (v1.68.0)", "Full-bleed warm cartographic command center & session-state route caching"],
            ["Interactive Map", "Folium + streamlit-folium", "Static dark-sepia base map + dynamic FeatureGroup route & hazard overlays"],
            ["Benchmarking", "Plotly", "Collapsible comparative audit bar charts (Nodes, Latency, Dynamic Cost)"],
            ["Unit Testing", "pytest", "Automated validation of optimality, admissibility, VIP closures & compounding"],
        ],
        col_widths=[1.3, 1.85, 3.55],
    )

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 4: SYSTEM ARCHITECTURE & MODULAR DESIGN
    # ═══════════════════════════════════════════════════════════════════════════
    add_heading_1(doc, "4. System Architecture & Modular Design")
    add_body(
        doc,
        "The codebase is structured into four cleanly separated layers so that core AI search algorithms and "
        "spatial hazard mathematics remain completely independent of the Streamlit presentation layer and can "
        "be unit-tested directly:",
    )
    add_styled_table(
        doc,
        headers=["Module / File", "Layer", "Key Responsibilities"],
        rows=[
            [
                "core/graph_loader.py",
                "Graph & Spatial Layer",
                "Downloads and caches the Twin Cities urban bounding box (72.92, 33.52, 73.18, 33.76) into "
                "data/twin_cities_drive.graphml (58.93 MB), keeps the largest strongly connected component (SCC), "
                "builds the cKDTree spatial index, and precomputes edge midpoints.",
            ],
            [
                "core/hazard_engine.py",
                "Dynamic Hazard Engine",
                "Defines 6 incident presets (Protest/Dharna, Riot, Flash Flood, Landslide, Accident, VIP Movement/"
                "Security Closure), computes great-circle Haversine distance, and builds a sparse penalty_map overlay.",
            ],
            [
                "core/astar.py",
                "Custom Search Engine",
                "Pure-Python heapq implementations of A*, Dijkstra (UCS), and Greedy Best-First Search with parallel-edge "
                "selection, infinite-cost roadblock pruning, and side-by-side comparative telemetry.",
            ],
            [
                "app.py",
                "Presentation & UI",
                "Full-bleed warm cartographic command center with floating frosted-glass HUD cards, guided 4-step "
                "incident confirmation, QGIS-style cached layer toggles, Plotly audit drawer, and CSV export.",
            ],
            [
                "tests/test_routing.py",
                "Verification Suite",
                "5 automated pytest checks verifying A* optimality, Haversine admissibility, roadblock & VIP detours, "
                "isolated destination handling, and overlapping soft-hazard math.",
            ],
        ],
        col_widths=[1.6, 1.35, 3.75],
    )

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 5: CORE ALGORITHMS & MATHEMATICAL LOGIC
    # ═══════════════════════════════════════════════════════════════════════════
    add_heading_1(doc, "5. Core Algorithms & Mathematical Logic")

    add_heading_2(doc, "5.1 Sub-Millisecond Node Snapping (cKDTree)")
    add_body(
        doc,
        "At startup, all 68,817 intersection coordinates (lat, lon) are indexed in a SciPy cKDTree with longitude "
        "scaled by cos(33.655°) so 2D Euclidean distance closely approximates spherical Earth distance. Every map "
        "click snaps to the nearest road graph node in O(log N) time.",
    )

    add_heading_2(doc, "5.2 Non-Mutating Dynamic Hazard Cost Tensor")
    add_body(
        doc,
        "Instead of mutating the 167,819-edge NetworkX graph in place (which risks cumulative drift when hazards are "
        "added or undone), compute_penalty_map() builds a sparse dictionary mapping only affected edges (u, v, k) "
        "to their dynamic traversal cost. Edges are first screened by a fast lat/lon bounding box, then evaluated "
        "using great-circle Haversine distance d_mid from each edge's midpoint to the hazard center:",
    )
    add_callout(
        doc,
        "Dynamic Hazard Cost Formulation (core/hazard_engine.py)",
        [
            "1. Complete Roadblock (Protest, Riot, Landslide, VIP / Security Closure):",
            "   Cost(u, v) = inf    (pruned immediately during graph expansion)",
            "",
            "2. Soft Radial Hazard (Flash Flood, Accident; for edges with d_mid < r):",
            "   Cost(u, v) = L_(u,v) * (1 + P * (r - d_mid) / r),   where P >= 1.0",
            "",
            "3. Overlapping Hazards: Multipliers compound multiplicatively (or become inf if any zone is a roadblock).",
        ],
        fill_hex="F9F6F0",
        accent_hex="C84B31",
    )

    add_heading_2(doc, "5.3 Custom Min-Heap Search Engine (A*, Dijkstra & Greedy)")
    add_body(
        doc,
        "All three algorithms run inside run_search() in core/astar.py using a heapq min-heap of tuples "
        "(priority_f, tie_breaker_counter, node_id). Parallel edges between any two intersections (u, v) are resolved "
        "by _best_edge_cost(), which selects the lowest effective cost and skips any edge with Cost = inf.",
    )
    add_styled_table(
        doc,
        headers=["Algorithm", "Priority Function", "Optimal?", "Search Behavior"],
        rows=[
            ["A* Search", "f(n) = g(n) + h(n)", "Yes", "Directional toward goal; expands 80-88% fewer nodes than Dijkstra"],
            ["Dijkstra (UCS)", "f(n) = g(n)", "Yes", "Expands radially in all directions; serves as ground-truth optimality baseline"],
            ["Greedy Best-First", "f(n) = h(n)", "No", "Rushes toward goal ignoring g(n); fast but produces suboptimal detours"],
        ],
        col_widths=[1.35, 1.45, 0.8, 3.1],
    )

    add_heading_2(doc, "5.4 Admissibility Guarantee Under Dynamic Hazards")
    add_callout(
        doc,
        "Why A* Remains Mathematically Optimal Even With Active Hazards",
        [
            "Let h(n) be the great-circle Haversine distance (Earth radius R = 6,371,000 m) from node n to the goal.",
            "On any real road network, the shortest drivable path h*(n) is at least as long as the spherical straight line:",
            "   h(n) <= h*(n)",
            "When hazards are injected, every affected edge is multiplied by >= 1.0 (or set to inf), so:",
            "   h(n) <= h*(n) <= h*_hazard(n)",
            "Because h(n) never overestimates true remaining cost, A* is guaranteed to match Dijkstra's exact optimal cost.",
        ],
        fill_hex="F2F8F5",
        accent_hex="2F8F6B",
    )

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 6: USER INTERFACE & INTERACTIVE WORKFLOW
    # ═══════════════════════════════════════════════════════════════════════════
    add_heading_1(doc, "6. User Interface & Interactive Workflow")
    add_body(
        doc,
        "The web interface (app.py) is designed as a full-bleed warm cartographic geospatial command center "
        "(muted-umber frosted-glass overlays over dark-sepia map tiles, with forest-green A*, slate-teal Dijkstra, "
        "ochre Greedy, and terracotta hazard zones). It follows a guided 4-step operator workflow:",
    )
    add_bullet(doc, "Step 1 & 2 — Origin & Destination: ", "Click anywhere in Rawalpindi or Islamabad to drop Origin and Destination pins; the baseline optimal route computes immediately with OPTIMAL verification.")
    add_bullet(doc, "Step 3 — Report Incident: ", "Select from 6 incident categories (Protest / Dharna, Riot, Flash Flood, Landslide, Accident, VIP / Security), tune radius (100-1500 m) and roadblock toggle, and click the map to mark pending dashed zone(s).")
    add_bullet(doc, "Step 4 — Confirm Reroute & Controls: ", "Click Confirm Reroute to compute the detour around the hazard(s), or manage incidents cleanly via Undo Hazard, Clear Hazards (preserving Origin & Destination), and New Trip.")
    add_bullet(doc, "QGIS-Style Instant Layer Toggles: ", "All three routes and sampled explored frontiers are precomputed once per (origin, destination, active_hazards) signature in st.session_state.route_cache, allowing instant toggling without re-running pathfinding or reloading the base map.")

    if APP_SCREENSHOT_PATH.exists():
        img_p = doc.add_paragraph()
        img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        img_p.paragraph_format.space_before = Pt(6)
        img_p.paragraph_format.space_after = Pt(3)
        img_p.add_run().add_picture(str(APP_SCREENSHOT_PATH), width=Inches(6.4))

        cap_p = doc.add_paragraph()
        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_p.paragraph_format.space_after = Pt(8)
        rc = cap_p.add_run(
            "Figure 1: Live Warm Cartographic Twin Cities Command Center displaying simultaneous A*, Dijkstra, "
            "and Greedy overlays, explored frontiers, and the collapsible Formal Search Audit drawer."
        )
        rc.font.name = "Calibri"
        rc.font.size = Pt(9)
        rc.font.italic = True
        rc.font.color.rgb = MUTED

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 7: EXPERIMENTAL RESULTS & TESTING VERIFICATION
    # ═══════════════════════════════════════════════════════════════════════════
    add_heading_1(doc, "7. Experimental Results & Verification")

    add_heading_2(doc, "7.1 Real Twin Cities Cross-City Benchmarks")
    add_body(
        doc,
        "We evaluated the custom search engine on the full 68,817-node Islamabad & Rawalpindi network across both "
        "programmatic cross-city tests (Saddar, Rawalpindi to F-6, Islamabad) and live browser end-to-end tests:",
    )
    add_styled_table(
        doc,
        headers=["Scenario", "A* Distance", "A* Latency", "A* Nodes", "Dijkstra Nodes", "Node Reduction"],
        rows=[
            ["Saddar (RWP) -> F-6 (ISB) Baseline", "17.23 km", "69.4 ms", "7,804", "64,269", "-87.9%"],
            ["Saddar -> F-6 (Faizabad Blocked, 237 edges)", "19.12 km (+1.89 km)", "206.3 ms", "13,253", "65,904", "-79.9%"],
            ["Live UI Test (RWP -> ISB) Baseline", "11.52 km", "55.8 ms", "6,529", "42,831", "-84.8%"],
            ["Live UI Test (VIP Closure, 960 edges)", "12.19 km (+0.67 km)", "< 100 ms", "Verified", "Verified", "Optimal"],
        ],
        col_widths=[2.15, 1.15, 0.85, 0.8, 0.9, 0.85],
    )

    if BENCHMARK_CHART_PATH.exists():
        ch_p = doc.add_paragraph()
        ch_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        ch_p.paragraph_format.space_before = Pt(4)
        ch_p.paragraph_format.space_after = Pt(3)
        ch_p.add_run().add_picture(str(BENCHMARK_CHART_PATH), width=Inches(6.2))

        cap2 = doc.add_paragraph()
        cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap2.paragraph_format.space_after = Pt(8)
        rc2 = cap2.add_run(
            "Figure 2: Side-by-side node expansion and search-space reduction achieved by Haversine A* "
            "compared to Uniform Cost Dijkstra on the Twin Cities road network."
        )
        rc2.font.name = "Calibri"
        rc2.font.size = Pt(9)
        rc2.font.italic = True
        rc2.font.color.rgb = MUTED

    add_heading_2(doc, "7.2 Automated Unit Tests & End-to-End Verification")
    add_body(
        doc,
        "All 5 automated unit tests in tests/test_routing.py pass cleanly (5 passed in 0.84s), and the live browser "
        "end-to-end check at http://localhost:8501 passed all 7 workflow checks with zero console errors and zero "
        "failed HTTP requests:",
    )
    add_styled_table(
        doc,
        headers=["Test Case", "Verification Target", "Status"],
        rows=[
            ["test_astar_matches_dijkstra_optimality", "A* matches Dijkstra exact optimal cost with <= nodes", "PASSED"],
            ["test_roadblock_forces_detour_and_isolation_returns_none", "Roadblock detour & clean None path when isolated", "PASSED"],
            ["test_haversine_admissibility_across_grid", "h(n) <= h*(n) across all graph nodes to goal", "PASSED"],
            ["test_vip_security_closure_forces_detour", "VIP Movement / Security Closure inf pruning & detour", "PASSED"],
            ["test_overlapping_soft_hazards_compound_without_mutating_graph", "Multiplicative compounding & immutable base graph", "PASSED"],
        ],
        col_widths=[2.75, 3.05, 0.9],
    )

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 8: LIMITATIONS & FUTURE WORK
    # ═══════════════════════════════════════════════════════════════════════════
    add_heading_1(doc, "8. Limitations & Future Work")
    add_bullet(doc, "Distance-Only Edge Weights: ", "The current model minimizes physical road meters rather than speed limits or live traffic ETAs. Future work will weight edges by length / maxspeed for travel-time routing.")
    add_bullet(doc, "Circular Hazard Buffers: ", "Hazards use circular radii around a point. Supporting freehand polygon zones via Shapely point-in-polygon checks will better represent long highway closures or river corridors.")
    add_bullet(doc, "Visual Basemap Tiles: ", "Pathfinding runs 100% offline from data/twin_cities_drive.graphml, while background map tiles fetch from OpenStreetMap. Adding a local MBTiles tile server would enable complete visual offline use.")
    add_bullet(doc, "Fleet-Scale Deployment: ", "Exposing core/astar.py and core/hazard_engine.py via a FastAPI service with R-tree spatial edge indexing would support concurrent multi-vehicle dispatch.")

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 9: CONCLUSION
    # ═══════════════════════════════════════════════════════════════════════════
    add_heading_1(doc, "9. Conclusion")
    add_body(
        doc,
        "The Dynamic Hazard A* Rerouter demonstrates how classical AI heuristic search (A* with an admissible "
        "Haversine heuristic) combined with a non-mutating spatial penalty engine can solve real-world urban "
        "disruption routing across Islamabad and Rawalpindi. Operating completely offline with zero proprietary "
        "routing APIs, our engine achieves an 80-88% reduction in expanded nodes compared to Dijkstra while "
        "maintaining provable optimality and providing operators with an intuitive, responsive geospatial command center.",
    )

    doc.save(OUT_DOCX)
    print(f"Saved Word report to: {OUT_DOCX} ({OUT_DOCX.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_report()
