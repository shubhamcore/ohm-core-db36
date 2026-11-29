"""Legacy draft generator. Final deck is patched in place by apply_review_corrections.py.
Do not submit this unreviewed draft without reapplying corrections and visual QA.
"""
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUT_PPTX = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "review_artifacts/UNREVIEWED_DRAFT.pptx")

# Palette
BG_DARK = RGBColor(10, 15, 26)       # #0A0F1A
BG_CARD = RGBColor(17, 25, 40)       # #111928
BG_CARD_ALT = RGBColor(22, 33, 52)   # #162134
BORDER_SUBTLE = RGBColor(45, 62, 88) # #2D3E58
INK_WHITE = RGBColor(241, 245, 249)  # #F1F5F9
INK_MUTED = RGBColor(148, 163, 184)  # #94A3B8
EMERALD = RGBColor(16, 185, 129)     # #10B981
CYAN = RGBColor(56, 189, 248)        # #38BDF8
AMBER = RGBColor(245, 158, 12)       # #F59E0B
ROSE = RGBColor(244, 63, 94)         # #F43F5E

RENDERS = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "deliverables/renders")
CAD = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "deliverables/cad_sheets")
DECK_ASSETS = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "deliverables/deck_assets")


def init_prs():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def set_slide_bg(slide, color=BG_DARK):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, section_tag: str, title: str, slide_num: int):
    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = EMERALD
    bar.line.fill.background()

    # Section tag
    tb_tag = slide.shapes.add_textbox(Inches(0.55), Inches(0.24), Inches(7.5), Inches(0.28))
    tf_tag = tb_tag.text_frame
    tf_tag.word_wrap = True
    tf_tag.margin_left = tf_tag.margin_top = tf_tag.margin_right = tf_tag.margin_bottom = 0
    p_tag = tf_tag.paragraphs[0]
    p_tag.text = section_tag.upper()
    p_tag.font.name = "Calibri"
    p_tag.font.size = Pt(10.5)
    p_tag.font.bold = True
    p_tag.font.color.rgb = EMERALD

    # Title
    tb_title = slide.shapes.add_textbox(Inches(0.55), Inches(0.50), Inches(10.8), Inches(0.52))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = tf_title.margin_top = tf_title.margin_right = tf_title.margin_bottom = 0
    p_title = tf_title.paragraphs[0]
    p_title.text = title
    p_title.font.name = "Calibri"
    p_title.font.size = Pt(24)
    p_title.font.bold = True
    p_title.font.color.rgb = INK_WHITE

    # Right footer/page badge
    tb_pg = slide.shapes.add_textbox(Inches(11.3), Inches(0.28), Inches(1.5), Inches(0.35))
    tf_pg = tb_pg.text_frame
    p_pg = tf_pg.paragraphs[0]
    p_pg.alignment = PP_ALIGN.RIGHT
    p_pg.text = f"OHM·CORE DB-36  |  {slide_num:02d} / 17"
    p_pg.font.name = "Calibri"
    p_pg.font.size = Pt(10)
    p_pg.font.bold = True
    p_pg.font.color.rgb = INK_MUTED

    # Subtle divider line
    div = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.06), Inches(12.23), Inches(0.015))
    div.fill.solid()
    div.fill.fore_color.rgb = BORDER_SUBTLE
    div.line.fill.background()


def add_footer(slide, left_note="SustLabs Smart DB Design Challenge · Techfest IIT Bombay 2026–27"):
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(7.14), Inches(12.23), Inches(0.26))
    tf = tb.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = left_note
    p.font.name = "Calibri"
    p.font.size = Pt(9.5)
    p.font.color.rgb = INK_MUTED


def add_card(slide, x, y, w, h, border_color=BORDER_SUBTLE, fill_color=BG_CARD):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.adjustments[0] = 0.03
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    shp.line.color.rgb = border_color
    shp.line.width = Pt(1.2)
    return shp


def add_bullets(slide, x, y, w, h, heading: str, bullets: list[tuple[str, str]], heading_color=CYAN, font_sz=12):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = heading
    p0.font.name = "Calibri"
    p0.font.size = Pt(font_sz + 2.5)
    p0.font.bold = True
    p0.font.color.rgb = heading_color
    p0.space_after = Pt(8)

    for bold_lead, body in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        r1 = p.add_run()
        r1.text = f"▪ {bold_lead} "
        r1.font.name = "Calibri"
        r1.font.size = Pt(font_sz)
        r1.font.bold = True
        r1.font.color.rgb = INK_WHITE

        r2 = p.add_run()
        r2.text = body
        r2.font.name = "Calibri"
        r2.font.size = Pt(font_sz)
        r2.font.color.rgb = INK_MUTED


def add_picture_fit(slide, path: str, x: float, y: float, max_w: float, max_h: float, center=True):
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio >= box_ratio:
        w = max_w
        h = max_w / ratio
    else:
        h = max_h
        w = max_h * ratio
    px = x + (max_w - w) / 2 if center else x
    py = y + (max_h - h) / 2 if center else y
    slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(w), Inches(h))


def add_kpi_tile(slide, x, y, w, h, val: str, lbl: str, col=EMERALD):
    add_card(slide, x, y, w, h, border_color=col, fill_color=BG_CARD_ALT)
    tb = slide.shapes.add_textbox(Inches(x + 0.14), Inches(y + 0.12), Inches(w - 0.28), Inches(h - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = val
    p1.font.name = "Calibri"
    p1.font.size = Pt(22)
    p1.font.bold = True
    p1.font.color.rgb = col
    p2 = tf.add_paragraph()
    p2.text = lbl
    p2.font.name = "Calibri"
    p2.font.size = Pt(10.5)
    p2.font.color.rgb = INK_MUTED


def add_styled_table(slide, x, y, w, h, headers: list[str], rows: list[list[str]], col_widths: list[float], font_sz=10.5):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    table = table_shape.table
    for i, cw in enumerate(col_widths):
        table.columns[i].width = Inches(cw)

    # Header row
    for c_idx, h_txt in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(20, 36, 58)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h_txt
        p.font.name = "Calibri"
        p.font.size = Pt(font_sz + 0.5)
        p.font.bold = True
        p.font.color.rgb = CYAN

    # Data rows
    for r_idx, row in enumerate(rows):
        is_last_highlight = ("TOTAL" in row[0].upper())
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(10, 56, 44) if is_last_highlight else (BG_CARD if r_idx % 2 == 0 else BG_CARD_ALT)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Calibri"
            p.font.size = Pt(font_sz)
            p.font.bold = (c_idx == 0 or is_last_highlight)
            p.font.color.rgb = EMERALD if (is_last_highlight or c_idx == 2) else (INK_WHITE if c_idx == 0 else INK_MUTED)


def build_deck():
    prs = init_prs()
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: HERO TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1)
    # Left dark architectural content + Right full bleed hero render
    add_picture_fit(s1, f"{RENDERS}/01_room_closed_foyer.png", 6.2, 0.55, 6.7, 6.4)
    # Frame around render
    add_card(s1, 0.55, 0.65, 5.4, 6.2, border_color=BORDER_SUBTLE, fill_color=BG_CARD)

    tb = s1.shapes.add_textbox(Inches(0.85), Inches(0.95), Inches(4.85), Inches(4.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "SUSTLABS × TECHFEST IIT BOMBAY 2026–27"
    p0.font.name = "Calibri"
    p0.font.size = Pt(12)
    p0.font.bold = True
    p0.font.color.rgb = EMERALD

    p1 = tf.add_paragraph()
    p1.text = "OHM·CORE DB-36"
    p1.font.name = "Calibri"
    p1.font.size = Pt(38)
    p1.font.bold = True
    p1.font.color.rgb = INK_WHITE
    p1.space_before = Pt(8)

    p2 = tf.add_paragraph()
    p2.text = "Three-Phase Smart Distribution Board & Integrated Energy Concept"
    p2.font.name = "Calibri"
    p2.font.size = Pt(16)
    p2.font.color.rgb = CYAN
    p2.space_before = Pt(6)

    p3 = tf.add_paragraph()
    p3.text = "36 Proposed Channels · 41 CT Positions · 3×46,080 mm² PCB Footprints · Inverter & Battery Concept"
    p3.font.name = "Calibri"
    p3.font.size = Pt(12)
    p3.font.color.rgb = INK_MUTED
    p3.space_before = Pt(14)

    add_kpi_tile(s1, 0.85, 4.35, 2.3, 1.0, "36 Ch", "3 Phases × 12 Ways", EMERALD)
    add_kpi_tile(s1, 3.35, 4.35, 2.3, 1.0, "41 CTs", "3×12 + 4 Mains + CBCT", CYAN)
    add_kpi_tile(s1, 0.85, 5.52, 2.3, 1.0, "Simulated", "Fault-Latch Demonstration", AMBER)
    add_kpi_tile(s1, 3.35, 5.52, 2.3, 1.0, "IP targets", "Verification pending", EMERALD)

    tb_team = s1.shapes.add_textbox(Inches(6.25), Inches(6.88), Inches(6.6), Inches(0.32))
    p_tm = tb_team.text_frame.paragraphs[0]
    p_tm.alignment = PP_ALIGN.RIGHT
    p_tm.text = "Smart DB Design Challenge  |  Team ID: [TECHFEST-TEAM-ID]  |  Final Presentation & 1:1 Prototype"
    p_tm.font.name = "Calibri"
    p_tm.font.size = Pt(10.5)
    p_tm.font.color.rgb = INK_MUTED

    # =========================================================================
    # SLIDE 2: FUNCTIONAL PROBLEM STATEMENT
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2)
    add_header(s2, "01 · Industrial Design — Problem Framing", "Why Conventional Distribution Boards Fail Modern Indian Homes", 2)

    problems = [
        ("1. Reactive Instead of Predictive", "Overcurrent protection may not detect every series arc. Arc detection needs a validated sensing and protective-device design.", ROSE),
        ("2. Zero Circuit-Level Visibility", "Homeowners see one monthly utility bill with zero insight into which room, geyser, AC, or degraded motor is wasting energy or leaking current.", AMBER),
        ("3. All-or-Nothing Outage Backup", "Fixed backup groups can include discretionary loads. Priority shedding can preserve essential circuits within the inverter rating.", CYAN),
        ("4. Hidden Industrial Eyesore", "A visible status display can improve access to circuit information in a residential foyer.", EMERALD),
    ]
    for i, (t, d, col) in enumerate(problems):
        cx = 0.55 + (i % 2) * 6.2
        cy = 1.28 + (i // 2) * 1.85
        add_card(s2, cx, cy, 6.0, 1.68, border_color=col)
        add_bullets(s2, cx + 0.22, cy + 0.16, 5.55, 1.4, t, [("", d)], heading_color=col, font_sz=12)

    add_card(s2, 0.55, 5.05, 12.23, 1.95, border_color=BORDER_SUBTLE, fill_color=BG_CARD_ALT)
    add_styled_table(
        s2, 0.72, 5.18, 11.9, 1.68,
        ["Capability Axis", "Legacy 3-Phase DB", "OHM·CORE DB-36 (SustLabs Architecture)"],
        [
            ["Fault Intelligence", "3 basic faults (OC, SC, coarse ELCB)", "Proposed sensing: current, residual current and isolated voltage inputs"],
            ["Circuit Actuation", "Manual breaker toggle only", "36 Bistable Latching Relays (0W hold) + Remote & Autonomous Edge Rules"],
            ["Backup Orchestration", "Static inverter sub-board", "3 priority tiers; calculated runtime with explicit reserve and loss assumptions"],
            ["Industrial Integration", "Exposed grey utility box", "480×860×145 mm Architectural Foyer Monolith + Ora-Link Circular OLED Dial"],
        ],
        [2.4, 3.8, 5.7], font_sz=10.5
    )
    add_footer(s2)

    # =========================================================================
    # SLIDE 3: INDUSTRIAL DESIGN — REAL ROOM INTEGRATION
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3)
    add_header(s3, "01 · Industrial Design — Spatial Integration", "Designed for the Foyer Wall, Not Hidden in a Utility Closet", 3)

    add_card(s3, 0.55, 1.25, 7.25, 5.72, border_color=BORDER_SUBTLE)
    add_picture_fit(s3, f"{RENDERS}/01_room_closed_foyer.png", 0.68, 1.38, 7.0, 4.3)
    tb_cap = s3.shapes.add_textbox(Inches(0.75), Inches(5.82), Inches(6.85), Inches(1.0))
    tf_cap = tb_cap.text_frame
    tf_cap.word_wrap = True
    p = tf_cap.paragraphs[0]
    p.text = "Architectural Proportion & Foyer Context"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = EMERALD
    p2 = tf_cap.add_paragraph()
    p2.text = "Mounted at 1,160–2,020 mm AFF (eye-level circular OLED dial centered at 1,580 mm). Slender 480 × 860 mm portrait ratio (1:1.79 portrait) complements modern Indian apartment foyers alongside limestone plaster & white oak slats."
    p2.font.size = Pt(11)
    p2.font.color.rgb = INK_MUTED

    add_card(s3, 8.0, 1.25, 4.78, 5.72, border_color=CYAN)
    add_bullets(
        s3, 8.22, 1.45, 4.35, 5.3,
        "Spatial & Ergonomic Metrics",
        [
            ("Envelope Dimensions:", "480 mm (W) × 860 mm (H) × 145 mm (D)."),
            ("Semi-Flush Option:", "Recess kit embeds 107 mm into masonry wall, leaving only a 38 mm architectural shadow profile."),
            ("Door Open Swing:", "480 mm radius door sweep: allow up to 625 mm from wall. Verify clear passage and the full swept area at the chosen site."),
            ("Ora-Link Circular Dial:", "68 mm Ø flush smoked-glass OLED shows live kW load, backup % & fault alerts at a glance without opening the door."),
            ("Ambient Edge Hairline:", "4 mm micro-perforated right bezel glows Emerald (Normal), Cyan (Backup), or Amber/Red (Alert)."),
        ],
        heading_color=CYAN, font_sz=11.5
    )
    add_footer(s3)

    # =========================================================================
    # SLIDE 4: INDUSTRIAL DESIGN — CMFP & MACRO DETAILS
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4)
    add_header(s4, "01 · Industrial Design — CMFP & Craftsmanship", "Surface Transitions, Door Edges, Controls & Production Materials", 4)

    add_card(s4, 0.55, 1.25, 6.3, 4.15, border_color=BORDER_SUBTLE)
    add_picture_fit(s4, f"{RENDERS}/04_door_edge_detail_macro.png", 0.68, 1.38, 6.04, 3.88)

    add_card(s4, 0.55, 5.55, 6.3, 1.45, border_color=AMBER, fill_color=BG_CARD_ALT)
    add_bullets(
        s4, 0.75, 5.68, 5.9, 1.25,
        "Tactile & Hardware Detail Highlights",
        [
            ("1.5 mm Uniform Shadow Reveal:", "Zero exposed hinges or screws when closed."),
            ("Magnetic Push-Latch + Tamper Key:", "Child-safe flush detent pops door open 15° smoothly."),
        ],
        heading_color=AMBER, font_sz=11
    )

    add_card(s4, 7.05, 1.25, 5.73, 5.75, border_color=BORDER_SUBTLE)
    add_styled_table(
        s4, 7.22, 1.42, 5.4, 5.38,
        ["Sub-Assembly", "Production Material", "Finish & Spec"],
        [
            ["Outer Door Leaf", "1.6 mm CRCA Steel", "Zinc-phosphate + RAL 9002 Satin Alabaster powder coat (75 µm)"],
            ["Perimeter Bezel", "6063-T5 Extruded Al", "CNC 45° mitered corners, brushed dark graphite anodize (15 µm)"],
            ["Rear Chassis Box", "1.5 mm CRCA Steel", "RAL 7016 Anthracite textured epoxy-polyester + earth studs"],
            ["Concealed Hinges", "SUS-304 Stainless", "Spring-loaded 110° lift-off pins + 6 mm² Cu braided strap"],
            ["Dead-Front Shroud", "2.5 mm UL94 V-0 PC-FR", "Smoked anti-static polycarbonate, quarter-turn nylon locks"],
            ["PCB Dielectric Shield", "2.0 mm PC-FR / Nomex", "CTI ≥ 600 (target) tracking resistance between LV AC & SELV plane"],
            ["Ingress Seal", "Continuous EPDM", "Compression gasket around bezel lip (IP42 / Opt. IP54)"],
        ],
        [1.45, 1.65, 2.3], font_sz=10
    )
    add_footer(s4)

    # =========================================================================
    # SLIDE 5: SHEET 01 CAD ORTHOGRAPHICS
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5)
    add_header(s5, "01 · Industrial Design — 2D Orthographics & Clearances", "Engineering Drawing Sheet 01: Room Elevation, Swing Plan & Edge Section", 5)
    add_card(s5, 0.55, 1.22, 12.23, 5.82, border_color=CYAN)
    add_picture_fit(s5, f"{CAD}/Sheet_01_Industrial_Design_Room_Integration.png", 0.65, 1.30, 12.03, 5.66)
    add_footer(s5)

    # =========================================================================
    # SLIDE 6: SHEET 05 — 2D ISOMETRIC CAD VIEWS (ENCLOSURE, STACK & EXPLODED)
    # =========================================================================
    s5b = prs.slides.add_slide(blank)
    set_slide_bg(s5b)
    add_header(s5b, "01 & 02 · 2D Isometric CAD Projections & Exploded Architecture", "Isometric CAD: Enclosure, Stack & Service Layers", 6)
    add_card(s5b, 0.55, 1.22, 12.23, 5.82, border_color=EMERALD)
    add_picture_fit(s5b, f"{CAD}/Sheet_05_Isometric_CAD_and_Maintenance_Access.png", 0.65, 1.30, 12.03, 5.66)
    add_footer(s5b)

    # =========================================================================
    # SLIDE 6: INVERTER & BATTERY VERTICAL INTEGRATION
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6)
    add_header(s6, "02 · Inverter & Battery Integration", "Unified 480 mm Architectural Monolith & Stepped Depth Architecture", 7)

    # Portrait image on left cleanly fitted!
    add_card(s6, 0.55, 1.25, 3.65, 5.75, border_color=BORDER_SUBTLE)
    add_picture_fit(s6, f"{RENDERS}/02_vertical_stack_inverter_battery.png", 0.65, 1.34, 3.45, 5.56)

    add_card(s6, 4.4, 1.25, 8.38, 2.7, border_color=EMERALD)
    add_bullets(
        s6, 4.6, 1.4, 7.98, 2.45,
        "Seamless Multi-Module Co-Design Strategy",
        [
            ("Shared 480 mm Width Datum:", "Smart DB (860 H), proposed inverter (440 H) and battery (500 H) share a 480 mm width. Total stack height is 1,840 mm; top is 2,020 mm AFF."),
            ("Stepped Depth Transition (190 → 175 → 145 mm):", "Heaviest module sits lowest (190 mm Battery) for wall-shear stability; continuous 45° chamfered graphite spine steps depth gracefully upward with zero awkward overhangs."),
            ("Material & Visual Continuity:", "All three units share RAL 9002 Satin Alabaster steel fascias, dark graphite anodized bezels, and matching circular status displays separated by crisp 20 mm shadow gaps."),
        ],
        heading_color=EMERALD, font_sz=11.5
    )

    add_card(s6, 4.4, 4.12, 4.1, 2.88, border_color=AMBER, fill_color=BG_CARD_ALT)
    add_bullets(
        s6, 4.6, 4.28, 3.7, 2.6,
        "Thermal & Seam Management",
        [
            ("20 mm Convective Break:", "Visual 20 mm module gaps are provisional; use manufacturer thermal and service clearances."),
            ("EPDM Inter-Module Boots:", "Sealed spine entries are proposed; complete-assembly ingress tests remain open."),
        ],
        heading_color=AMBER, font_sz=11
    )

    add_card(s6, 8.68, 4.12, 4.1, 2.88, border_color=CYAN, fill_color=BG_CARD_ALT)
    add_bullets(
        s6, 8.88, 4.28, 3.7, 2.6,
        "3-Channel Segregated Spine",
        [
            ("Left Channel (DC):", "Separate battery / PV ducts; select conductors after inverter sizing."),
            ("Center Channel (AC):", "Grid-In & Backup AC via Harting dock."),
            ("Right Channel (SELV):", "Shielded CAN-Bus + RS485 telemetry."),
        ],
        heading_color=CYAN, font_sz=11
    )
    add_footer(s6)

    # =========================================================================
    # SLIDE 7: SHEET 02 VERTICAL STACK CAD & BACKUP ORCHESTRATION
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7)
    add_header(s7, "02 · Inverter & Battery Integration — Profile & Energy Triage", "Engineering Drawing Sheet 02: Stepped Profile & Calculated Backup Model", 8)
    add_card(s7, 0.55, 1.22, 12.23, 5.82, border_color=CYAN)
    add_picture_fit(s7, f"{CAD}/Sheet_02_Vertical_Inverter_Battery_Stack.png", 0.65, 1.30, 12.03, 5.66)
    add_footer(s7)

    # =========================================================================
    # SLIDE 8: INTERNAL LAYOUT & ENGINEERING ARCHITECTURE
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8)
    add_header(s8, "03 · Internal Layout & Engineering Design", "Segregated Multi-Tier Architecture: Power Front, Intelligence Rear", 9)

    add_card(s8, 0.55, 1.25, 4.35, 5.75, border_color=BORDER_SUBTLE)
    add_picture_fit(s8, f"{RENDERS}/03_open_internal_engineering.png", 0.65, 1.34, 4.15, 5.56)

    add_card(s8, 5.1, 1.25, 7.68, 5.75, border_color=EMERALD)
    add_bullets(
        s8, 5.32, 1.42, 7.25, 5.4,
        "5-Zone Internal Packaging Architecture (480 × 860 × 145 mm)",
        [
            ("Zone 0 — Top Mains & Gateway Header (155 mm H):", "Houses 1×3P Main MCB (100A, 54×85 mm), Main Neutral Link, 4× Mains CTs (R, Y, B, N), 1× CBCT Earth-Leakage Toroid (#41), 38-way PE & Neutral brass bars, Dual Isolated 12V/5V SMPS & Ohm Edge Gateway."),
            ("Zones 1, 2, 3 — Stacked Phase R, Y, B Tiers (3 × 215 mm H):", "Each 215 mm tier reserves 85 mm MCBs, 78 mm relays and a 26 mm CT body with small nominal gaps. Output terminals move to a lateral service strip; fitted wiring and tolerances need validation."),
            ("Rear Isolated SELV Plane (3 × 46,080 mm² PCBs):", "One 240 × 192 mm PCB per phase mounted on 14 mm standoffs behind a 2.0 mm UL94 V-0 dielectric barrier—zero AC power wires cross over PCB electronics."),
            ("Lateral 45×45 mm Slotted Wireways + Zone 4 Gland (57 mm):", "Flanks the central 216 mm module stack so R/Y/B/N field cables dress cleanly without crowding DIN components or obstructing door closure."),
        ],
        heading_color=EMERALD, font_sz=11.5
    )
    add_footer(s8)

    # =========================================================================
    # SLIDE 9: SHEET 03 CAD & EXACT COMPONENT COMPLIANCE
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9)
    add_header(s9, "03 · Internal Layout & Component Accounting", "Engineering Drawing Sheet 03: Layout & Component Accounting", 10)
    add_card(s9, 0.55, 1.22, 12.23, 5.82, border_color=CYAN)
    add_picture_fit(s9, f"{CAD}/Sheet_03_Internal_Layout_BOM_36Ch.png", 0.65, 1.30, 12.03, 5.66)
    add_footer(s9)

    # =========================================================================
    # SLIDE 10: CUSTOM HARDWARE INNOVATION (12-CT MONOBLOCK + 46,080mm² PCB)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10)
    add_header(s10, "03 · Engineering Deep Dive — Custom Electro-Mechanical Design", "12-CT Carrier & 240×192 mm Phase PCB", 11)
    add_card(s10, 0.55, 1.22, 12.23, 5.82, border_color=EMERALD)
    add_picture_fit(s10, f"{DECK_ASSETS}/monoblock_pcb_exploded.png", 0.65, 1.30, 12.03, 5.66)
    add_footer(s10)

    # =========================================================================
    # SLIDE 11: CABLING, ACCESSIBILITY & DOOR CLOSURE VERIFICATION
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11)
    add_header(s11, "03 · Wiring Routing, Serviceability & Door Closure", "Cable Routing, Isolated Service Access & Nominal Clearances", 12)

    cards_11 = [
        ("1. Straight 1:1 Vertical Wiring Drop", [
            ("Top Comb Busbar → 1P MCB:", "One comb feeds each 12-channel phase row; validate its rating and terminals."),
            ("MCB → 15 mm Bridge → Relay → CT Bar:", "Every channel flows vertically in a single 18 mm column directly into push-in spring-cage output terminals."),
            ("45 × 45 mm Lateral Ducts:", "Each duct has 2,025 mm² gross area; combined area 4,050 mm². Fill requires cable outer diameters, conductor count and bend-radius checks."),
        ], CYAN),
        ("2. Safe Front-Only Installation & Service", [
            ("2-Piece Quarter-Turn Dead-Front:", "Proposed removable shroud. Isolate all energy sources and prove dead before accessing terminations."),
            ("35° Hinged Phase DIN Trays:", "Proposed 35° hinged trays permit front access after isolation. Validate conductor flex, tool access and connector retention."),
            ("Lift-Off Outer Door Pins:", "Lift-off hinges and a proposed bonding strap need retention and continuity checks. Disconnect only after isolation."),
        ], EMERALD),
        ("3. Door Closure & Toggle Envelope Check", [
            ("Chassis Cavity Depth:", "145 mm is the proposed outer envelope. A complete stack-up including chassis, PCB, standoff, shield, rails, tolerances and door remains required."),
            ("MCB Toggle Clearance:", "Assumed 12 mm toggle projection within a 23 mm cavity gives 11 mm nominal clearance. Confirm on selected devices and the physical build."),
            ("Ora-Link Dial Pocket:", "68 mm Ø OLED housing sits cleanly above Zone 0 / Zone 1 transition inside a recessed 10 mm door pocket (zero clash with toggles)."),
        ], AMBER),
    ]
    for i, (heading, bullets, col) in enumerate(cards_11):
        cx = 0.55 + i * 4.15
        add_card(s11, cx, 1.28, 3.95, 5.72, border_color=col)
        add_bullets(s11, cx + 0.22, 1.48, 3.52, 5.35, heading, bullets, heading_color=col, font_sz=11.5)
    add_footer(s11)

    # =========================================================================
    # SLIDE 12: SHEET 04 SAFETY, SEPARATION & IP RATING
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12)
    add_header(s12, "04 · Electrical Safety & Compliance", "Engineering Drawing Sheet 04: LV/SELV Separation, Clearances & IP Standards", 13)
    add_card(s12, 0.55, 1.22, 12.23, 5.82, border_color=AMBER)
    add_picture_fit(s12, f"{CAD}/Sheet_04_Safety_Compliance_Clearances.png", 0.65, 1.30, 12.03, 5.66)
    add_footer(s12)

    # =========================================================================
    # SLIDE 13: CRITICAL CLEARANCES, ASSUMPTIONS & VERIFICATION MATRIX
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13)
    add_header(s13, "04 · Safety Verification & Engineering Assumptions", "Safety Targets, Assumptions & Verification Plan", 14)

    add_card(s13, 0.55, 1.25, 12.23, 2.75, border_color=BORDER_SUBTLE)
    add_styled_table(
        s13, 0.72, 1.38, 11.9, 2.48,
        ["Critical Parameter", "Standard Requirement", "OHM·CORE Design Spec", "Safety Margin / Verification Method"],
        [
            ["LV Air Clearance (Phase-to-Chassis)", "Assess Uimp, pollution, altitude", "10 mm proposed air gap", "Impulse level and test method to be selected"],
            ["LV-to-SELV Creepage & Isolation", "Assess material group and paths", "14 mm standoff + 2 mm barrier target", "No dielectric pass claimed; lab verification pending"],
            ["Ingress Protection (Undesignated Env.)", "IEC 60529 Indoor / Utility", "IP42 Closed / IP2XC Dead-Front", "No IP rating proven; enclosure tests pending"],
            ["Internal Temperature Rise (ΔT)", "Component-specific limits apply", "Loaded loss and temperature rise unverified", "Include contacts, MCBs, busbars, PSU and electronics"],
            ["Short-Circuit & Earth Leakage", "IEC 61439-3 / IEC 62020-1", "10 kA Icn MCB + 15–300 mA CBCT", "Independent residual-current protection required"],
        ],
        [2.9, 2.7, 2.9, 3.4], font_sz=10
    )

    add_card(s13, 0.55, 4.18, 6.0, 2.82, border_color=AMBER, fill_color=BG_CARD_ALT)
    add_bullets(
        s13, 0.75, 4.32, 5.6, 2.55,
        "Explicit Engineering Assumptions",
        [
            ("Installation Environment:", "Indoor residential foyer concept. Environmental assumptions and IP42 / IP2XC targets require verification. Outdoor suitability is unproven."),
            ("Load Diversity Factor:", "0.45 residential diversity across 36 channels (100A/phase incomer cap)."),
            ("12 vs 36 SP MCB Note:", "36 MCBs follow the channel objective and 12-per-phase remark. Table Qty 12 remains an organizer clarification; no alternate protection topology assumed."),
        ],
        heading_color=AMBER, font_sz=10.8
    )

    add_card(s13, 6.78, 4.18, 6.0, 2.82, border_color=EMERALD, fill_color=BG_CARD_ALT)
    add_bullets(
        s13, 6.98, 4.32, 5.6, 2.55,
        "Pre-Production Verification Roadmap",
        [
            ("HV & Isolation Lab:", "Qualified lab to select dielectric and impulse tests for complete insulation paths."),
            ("CT Linearity & Saturation:", "0.5A–100A automated bench sweep verifying Class 0.5 phase accuracy."),
            ("Arc Protection Verification:", "Evaluate a protection design against applicable IEC 62606 requirements; no trip-time result claimed."),
            ("Thermal Chamber:", "Measure loaded losses and hotspots; compare with applicable component temperature limits."),
        ],
        heading_color=EMERALD, font_sz=10.8
    )
    add_footer(s13)

    # =========================================================================
    # SLIDE 14: OHM OS INTELLIGENCE LAYER
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    set_slide_bg(s14)
    add_header(s14, "05 · Ohm OS Edge Intelligence — Software & Autonomous Safety", "Explainable Fault Scenarios & Local Software Demonstration", 15)
    add_card(s14, 0.55, 1.22, 12.23, 4.25, border_color=CYAN)
    add_picture_fit(s14, f"{DECK_ASSETS}/ohm_os_arc_waveform.png", 0.65, 1.28, 12.03, 4.13)

    add_kpi_tile(s14, 0.55, 5.62, 2.9, 1.35, "Scenario", "Synthetic Arc Fixture; No Prediction Claim", AMBER)
    add_kpi_tile(s14, 3.66, 5.62, 2.9, 1.35, "Unproven", "Savings Require a Measured Baseline", EMERALD)
    add_kpi_tile(s14, 6.77, 5.62, 2.9, 1.35, "Local demo", "Browser Logic; Hardware Safety Unverified", CYAN)
    add_kpi_tile(s14, 9.88, 5.62, 2.9, 1.35, "Consent", "In-memory Event Log · JSON Export", EMERALD)
    add_footer(s14)

    # =========================================================================
    # SLIDE 15: PHYSICAL PROTOTYPE REALIZATION PLAN (IIT BOMBAY)
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    set_slide_bg(s15)
    add_header(s15, "05 · Physical Prototype Plan — IIT Bombay Finals Ready", "1:1 Scale Hybrid Physical + Digital Twin Rig Built on SustLabs Materials", 16)

    steps_15 = [
        ("Phase 1 · Enclosure & Door", [
            ("SustLabs 12 mm Plywood:", "Cut 480×860×145 mm cabinet using our 1:1 SVG template (laser_cut_plywood_chassis_1to1.svg)."),
            ("Architectural Finish:", "Wrap bezel in brushed anthracite vinyl & door leaf in satin alabaster matte wrap; mount concealed hinges & magnetic latch."),
            ("Door Display:", "Embed 3.5\" circular OLED/tablet cutout showing live Ora-Link dial."),
        ], EMERALD),
        ("Phase 2 · 3× PCB & Dielectric Plane", [
            ("3× 240×192 mm Mock/Dev PCBs:", "3D-print 3× pcb_46080mm2_carrier_tray.stl with green FR-4 faces, status LEDs, and ESP32/STM32 node headers."),
            ("Dielectric Shield:", "Mount 2 mm clear/amber polycarbonate sheet on 14 mm brass standoffs separating rear PCB plane from front DIN rails."),
        ], CYAN),
        ("Phase 3 · Switchgear & 41 CTs", [
            ("7 DIN Rails + SustLabs MCBs:", "Mount 1× 3P MCB + 36× 1P MCBs + 36× latching relay modules in exact 3-tier R/Y/B columns."),
            ("3D-Printed 12-CT Monoblocks:", "Print 3× 12ch_ct_monoblock_housing.stl bars + 4 Mains CTs + 1 CBCT; dress R/Y/B color-coded wires neatly in slotted ducts."),
            ("Laser-Cut Acrylic Escutcheon:", "Snap 2.5 mm smoked acrylic dead-front (laser_cut_acrylic_deadfront_1to1.svg) onto quarter-turn posts."),
        ], AMBER),
    ]
    for i, (h, b, col) in enumerate(steps_15):
        cx = 0.55 + i * 4.15
        add_card(s15, cx, 1.28, 3.95, 4.35, border_color=col)
        add_bullets(s15, cx + 0.22, 1.46, 3.52, 4.0, h, b, heading_color=col, font_sz=11)

    add_card(s15, 0.55, 5.8, 12.23, 1.2, border_color=EMERALD, fill_color=BG_CARD_ALT)
    add_bullets(
        s15, 0.78, 5.92, 11.8, 0.95,
        "Live Jury Demonstration Advantage: Physical 1:1 Hardware Rig + Synchronized 3D Web Digital Twin",
        [("Interactive Stage Demo:", "Build the physical enclosure and demonstrate fit, access and door closure. Use the browser for clearly labelled synthetic scenarios; no hardware sensing or synchronized physical actuation is implemented.")],
        heading_color=EMERALD, font_sz=11
    )
    add_footer(s15)

    # =========================================================================
    # SLIDE 16: PRODUCTION READINESS, COSTING & CLOSING IMPACT
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    set_slide_bg(s16)
    add_header(s16, "06 · Production Readiness, Economics & Impact", "Production Concept: Indicative Costs & Verification Gates", 17)

    add_card(s16, 0.55, 1.25, 6.8, 3.65, border_color=BORDER_SUBTLE)
    add_styled_table(
        s16, 0.72, 1.4, 6.45, 3.35,
        ["Production Subsystem", "Target Volume Cost (INR)", "Scale / DFM Lever"],
        [
            ["CRCA Steel Box + Anodized Bezel", "₹ 3,850", "Progressive sheet-metal stamping + extruded Al trim"],
            ["3 × 46,080 mm² PCBs (Populated)", "₹ 4,900", "Identical 3× replicated BOM across R, Y, B phases"],
            ["3 × 12-CT Monoblocks + 5 Mains/CBCT", "₹ 3,400", "Single injection-molded housing eliminates 72 harnesses"],
            ["36 × Bistable Latching Relays", "₹ 6,480", "Bulk Tier-1 relay sourcing + wave-soldering option"],
            ["Gateway + Ora-Link OLED + PSU", "₹ 2,600", "Standard ESP32-S3 / STM32 + circular glass module"],
            ["TOTAL SMART HARDWARE ADDER", "₹ 21,230 concept subtotal", "Unquoted estimate; excludes MCBs, ESS, testing, installation and margin"],
        ],
        [2.3, 1.65, 2.5], font_sz=10
    )

    add_card(s16, 7.55, 1.25, 5.23, 3.65, border_color=EMERALD)
    add_bullets(
        s16, 7.75, 1.42, 4.82, 3.3,
        "Market Deployment Segments",
        [
            ("Premium Apartments & Villas:", "Architectural foyer monolith turns safety compliance into a visible luxury amenity for developers."),
            ("Solar + EV Prosumer Homes:", "Seamless 480 mm Inverter + LiFePO4 stack eliminates tangled wall conduits."),
            ("Commercial & Light Industrial:", "Consent-led Ohm Native API feeds multi-site facility dashboards & predictive maintenance."),
        ],
        heading_color=EMERALD, font_sz=11.5
    )

    add_kpi_tile(s16, 0.55, 5.15, 2.9, 1.75, "480×860×145", "Compact 3-Phase Architectural Footprint (mm)", CYAN)
    add_kpi_tile(s16, 3.66, 5.15, 2.9, 1.75, "41 / 41 CTs", "Component Positions Accounted; Fit Unverified", EMERALD)
    add_kpi_tile(s16, 6.77, 5.15, 2.9, 1.75, "3.49 h model", "2.046 kW / 92% SOC / No PV; Calculated", AMBER)
    add_kpi_tile(s16, 9.88, 5.15, 2.9, 1.75, "Build + Test", "CAD + STL/SVG Fab Kit + Live 3D Digital Twin", EMERALD)
    add_footer(s16, "Thank You!  |  OHM·CORE DB-36 — SustLabs Smart DB Design Challenge  |  Techfest, IIT Bombay 2026–27")

    prs.save(OUT_PPTX)
    print(f"Successfully built 17-slide presentation: {OUT_PPTX} ({os.path.getsize(OUT_PPTX)//1024} KB)")


if __name__ == "__main__":
    build_deck()
