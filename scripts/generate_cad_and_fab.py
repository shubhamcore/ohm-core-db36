import os
import math
import struct
import numpy as np
import cairosvg

OUT_CAD = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "deliverables/cad_sheets")
OUT_FAB = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "deliverables/fabrication_kit")
os.makedirs(OUT_CAD, exist_ok=True)
os.makedirs(OUT_FAB, exist_ok=True)

W_SHEET = 1920
H_SHEET = 1080

COLORS = {
    "bg": "#0B111A",
    "paper": "#0F1724",
    "grid": "#182436",
    "grid_major": "#21324A",
    "border": "#38BDF8",
    "ink": "#E2E8F0",
    "muted": "#94A3B8",
    "dim": "#38BDF8",
    "accent": "#10B981",
    "warn": "#F59E0B",
    "danger": "#EF4444",
    "phase_r": "#EF4444",
    "phase_y": "#F59E0B",
    "phase_b": "#3B82F6",
    "neutral": "#CBD5E1",
    "earth": "#22C55E",
    "steel": "#334155",
    "alabaster": "#E7E2D8",
    "graphite": "#1E293B",
    "pcb": "#064E3B",
}


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_header(title: str, sheet_no: str, scale: str, subtitle: str) -> list[str]:
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_SHEET}" height="{H_SHEET}" viewBox="0 0 {W_SHEET} {H_SHEET}">',
        '<defs>',
        '  <pattern id="minorGrid" width="24" height="24" patternUnits="userSpaceOnUse">',
        f'    <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{COLORS["grid"]}" stroke-width="0.7"/>',
        '  </pattern>',
        '  <pattern id="majorGrid" width="120" height="120" patternUnits="userSpaceOnUse">',
        '    <rect width="120" height="120" fill="url(#minorGrid)"/>',
        f'    <path d="M 120 0 L 0 0 0 120" fill="none" stroke="{COLORS["grid_major"]}" stroke-width="1.2"/>',
        '  </pattern>',
        '  <pattern id="wallHatch" width="12" height="12" patternTransform="rotate(45 0 0)" patternUnits="userSpaceOnUse">',
        '    <line x1="0" y1="0" x2="0" y2="12" stroke="#334155" stroke-width="1.5"/>',
        '  </pattern>',
        '  <marker id="arrowStart" markerWidth="10" markerHeight="10" refX="2" refY="5" orient="auto">',
        f'    <path d="M 10 1 L 0 5 L 10 9 z" fill="{COLORS["dim"]}"/>',
        '  </marker>',
        '  <marker id="arrowEnd" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto">',
        f'    <path d="M 0 1 L 10 5 L 0 9 z" fill="{COLORS["dim"]}"/>',
        '  </marker>',
        '</defs>',
        f'<rect width="{W_SHEET}" height="{H_SHEET}" fill="{COLORS["bg"]}"/>',
        f'<rect x="24" y="24" width="{W_SHEET-48}" height="{H_SHEET-48}" fill="{COLORS["paper"]}" stroke="{COLORS["border"]}" stroke-width="2"/>',
        f'<rect x="24" y="24" width="{W_SHEET-48}" height="{H_SHEET-148}" fill="url(#majorGrid)"/>',
        f'<rect x="24" y="{H_SHEET-124}" width="{W_SHEET-48}" height="100" fill="#0B1320" stroke="{COLORS["border"]}" stroke-width="2"/>',
        f'<line x1="440" y1="{H_SHEET-124}" x2="440" y2="{H_SHEET-24}" stroke="{COLORS["border"]}" stroke-width="1.5"/>',
        f'<line x1="1270" y1="{H_SHEET-124}" x2="1270" y2="{H_SHEET-24}" stroke="{COLORS["border"]}" stroke-width="1.5"/>',
        f'<line x1="1620" y1="{H_SHEET-124}" x2="1620" y2="{H_SHEET-24}" stroke="{COLORS["border"]}" stroke-width="1.5"/>',
        f'<text x="44" y="{H_SHEET-88}" fill="{COLORS["accent"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="14" font-weight="bold">SUSTLABS × TECHFEST IIT BOMBAY 2026-27</text>',
        f'<text x="44" y="{H_SHEET-58}" fill="{COLORS["ink"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="22" font-weight="bold">OHM·CORE DB-36</text>',
        f'<text x="44" y="{H_SHEET-36}" fill="{COLORS["muted"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="12.5">3-Phase 415V Smart Distribution Board (36-Ch)</text>',
        f'<text x="462" y="{H_SHEET-88}" fill="{COLORS["dim"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="13" font-weight="bold">DRAWING TITLE</text>',
        f'<text x="462" y="{H_SHEET-58}" fill="{COLORS["ink"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="17" font-weight="bold">{esc(title)}</text>',
        f'<text x="462" y="{H_SHEET-36}" fill="{COLORS["muted"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="12">{esc(subtitle)}</text>',
        f'<text x="1290" y="{H_SHEET-88}" fill="{COLORS["dim"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="12.5" font-weight="bold">UNITS / PROJECTION</text>',
        f'<text x="1290" y="{H_SHEET-58}" fill="{COLORS["ink"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="15" font-weight="bold">MILLIMETERS (mm) | 1st ANGLE</text>',
        f'<text x="1290" y="{H_SHEET-36}" fill="{COLORS["muted"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="12">Scale: {esc(scale)} | Rev: 3.1 Concept review</text>',
        f'<text x="1644" y="{H_SHEET-88}" fill="{COLORS["dim"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="12.5" font-weight="bold">SHEET NO.</text>',
        f'<text x="1644" y="{H_SHEET-46}" fill="{COLORS["accent"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="32" font-weight="bold">{sheet_no}</text>',
        f'<text x="1760" y="{H_SHEET-48}" fill="{COLORS["muted"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="14">OF 05</text>',
    ]
    return lines


def dim_h(lines: list[str], x1: float, x2: float, y: float, label: str, ext_y: float = None, color: str = None, box_w: float = 96):
    c = color or COLORS["dim"]
    if ext_y is not None:
        lines.append(f'<line x1="{x1}" y1="{ext_y}" x2="{x1}" y2="{y + (10 if y > ext_y else -10)}" stroke="{c}" stroke-width="1" stroke-dasharray="3,3"/>')
        lines.append(f'<line x1="{x2}" y1="{ext_y}" x2="{x2}" y2="{y + (10 if y > ext_y else -10)}" stroke="{c}" stroke-width="1" stroke-dasharray="3,3"/>')
    lines.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{c}" stroke-width="1.6" marker-start="url(#arrowStart)" marker-end="url(#arrowEnd)"/>')
    mx = (x1 + x2) / 2
    lines.append(f'<rect x="{mx-box_w/2}" y="{y-11}" width="{box_w}" height="20" rx="4" fill="{COLORS["paper"]}"/>')
    lines.append(f'<text x="{mx}" y="{y+4}" text-anchor="middle" fill="{c}" font-family="DejaVu Sans Mono, monospace" font-size="12.5" font-weight="bold">{esc(label)}</text>')


def dim_v(lines: list[str], y1: float, y2: float, x: float, label: str, ext_x: float = None, color: str = None):
    c = color or COLORS["dim"]
    if ext_x is not None:
        lines.append(f'<line x1="{ext_x}" y1="{y1}" x2="{x + (10 if x > ext_x else -10)}" y2="{y1}" stroke="{c}" stroke-width="1" stroke-dasharray="3,3"/>')
        lines.append(f'<line x1="{ext_x}" y1="{y2}" x2="{x + (10 if x > ext_x else -10)}" y2="{y2}" stroke="{c}" stroke-width="1" stroke-dasharray="3,3"/>')
    lines.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{c}" stroke-width="1.6" marker-start="url(#arrowStart)" marker-end="url(#arrowEnd)"/>')
    my = (y1 + y2) / 2
    lines.append(f'<rect x="{x-46}" y="{my-10}" width="92" height="20" rx="4" fill="{COLORS["paper"]}"/>')
    lines.append(f'<text x="{x}" y="{my+4}" text-anchor="middle" fill="{c}" font-family="DejaVu Sans Mono, monospace" font-size="12.5" font-weight="bold">{esc(label)}</text>')


def callout(lines: list[str], tx: float, ty: float, lx: float, ly: float, title: str, desc: str = "", align: str = "start", color: str = None):
    c = color or COLORS["accent"]
    lines.append(f'<circle cx="{tx}" cy="{ty}" r="4.5" fill="{c}"/>')
    elbow_x = lx - 14 if align == "start" else lx + 14
    lines.append(f'<polyline points="{tx},{ty} {elbow_x},{ly} {lx},{ly}" fill="none" stroke="{c}" stroke-width="1.5"/>')
    lines.append(f'<text x="{lx + (6 if align=="start" else -6)}" y="{ly-3}" text-anchor="{align}" fill="{COLORS["ink"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="12.5" font-weight="bold">{esc(title)}</text>')
    if desc:
        lines.append(f'<text x="{lx + (6 if align=="start" else -6)}" y="{ly+13}" text-anchor="{align}" fill="{COLORS["muted"]}" font-family="DejaVu Sans, Arial, sans-serif" font-size="11">{esc(desc)}</text>')


def save_svg_png(lines: list[str], name: str):
    lines.append('</svg>')
    svg_str = "\n".join(lines)
    svg_path = os.path.join(OUT_CAD, f"{name}.svg")
    png_path = os.path.join(OUT_CAD, f"{name}.png")
    with open(svg_path, "w") as f:
        f.write(svg_str)
    cairosvg.svg2png(bytestring=svg_str.encode("utf-8"), write_to=png_path, output_width=2400, output_height=1350)
    print(f"Generated {svg_path} & {png_path}")


def build_sheet_01():
    L = svg_header(
        "INDUSTRIAL DESIGN: IN-ROOM INTEGRATION, PROPORTIONS & DOOR SWING",
        "01",
        "1:15 (Room) / 1:5 (Detail)",
        "480 × 860 × 145 mm Architectural Flush/Surface Enclosure | RAL 9002 Alabaster + Anodized Graphite Bezel",
    )

    L.append(f'<text x="64" y="64" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">VIEW A — FOYER WALL ELEVATION (REAL ROOM INTEGRATION)</text>')
    rx, ry, rw, rh = 80, 96, 620, 675
    L.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="#131D2D" stroke="#475569" stroke-width="2"/>')
    for sx in range(rx + 430, rx + rw - 10, 14):
        L.append(f'<rect x="{sx}" y="{ry+2}" width="7" height="{rh-24}" fill="#4A3728" opacity="0.75"/>')
    floor_y = ry + rh
    L.append(f'<rect x="{rx}" y="{floor_y-22}" width="{rw}" height="22" fill="#334155"/>')
    L.append(f'<line x1="{rx-20}" y1="{floor_y}" x2="{rx+rw+20}" y2="{floor_y}" stroke="{COLORS["ink"]}" stroke-width="3"/>')
    L.append(f'<text x="{rx+24}" y="{floor_y-7}" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="11">FINISHED FLOOR LEVEL (FFL ±0.00)</text>')

    db_w, db_h = 120, 215
    db_x = rx + 190
    db_y = floor_y - 290 - db_h
    dial_cy = floor_y - 1580 * 0.25
    dial_cx = db_x + db_w / 2 - 2

    # Eye level datum behind DB and neatly labeled on right side
    L.append(f'<line x1="{rx}" y1="{dial_cy}" x2="{rx+rw}" y2="{dial_cy}" stroke="{COLORS["warn"]}" stroke-width="1" stroke-dasharray="6,4"/>')
    L.append(f'<rect x="{rx+348}" y="{dial_cy-22}" width="256" height="18" rx="3" fill="#0B111A" opacity="0.85"/>')
    L.append(f'<text x="{rx+354}" y="{dial_cy-9}" fill="{COLORS["warn"]}" font-family="DejaVu Sans" font-size="11" font-weight="bold">EYE-LEVEL DIAL DATUM (1580 mm AFF)</text>')

    L.append(f'<rect x="{db_x}" y="{db_y}" width="{db_w}" height="{db_h}" rx="5" fill="#1E293B" stroke="#64748B" stroke-width="2"/>')
    L.append(f'<rect x="{db_x+5}" y="{db_y+5}" width="{db_w-14}" height="{db_h-10}" rx="3" fill="{COLORS["alabaster"]}" stroke="#0F172A" stroke-width="1"/>')
    L.append(f'<rect x="{db_x+db_w-8}" y="{db_y+8}" width="3" height="{db_h-16}" rx="1.5" fill="{COLORS["accent"]}"/>')
    L.append(f'<circle cx="{dial_cx}" cy="{dial_cy}" r="11" fill="#0B111A" stroke="#334155" stroke-width="2"/>')
    L.append(f'<circle cx="{dial_cx}" cy="{dial_cy}" r="8" fill="none" stroke="{COLORS["accent"]}" stroke-width="1.5"/>')

    dim_h(L, db_x, db_x + db_w, db_y - 24, "480 mm", db_y)
    dim_v(L, db_y, db_y + db_h, db_x - 48, "860 mm", db_x)
    dim_v(L, db_y + db_h, floor_y, db_x - 48, "1160 AFF", db_x, COLORS["warn"])
    dim_v(L, db_y, floor_y, db_x - 110, "2020 TOP", db_x, COLORS["accent"])
    dim_v(L, ry, floor_y, rx + rw + 44, "2700 CEILING", rx + rw)

    L.append(f'<text x="800" y="64" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">VIEW B — PLAN VIEW &amp; 110° DOOR SWING CLEARANCE</text>')
    px, py = 830, 185
    L.append(f'<rect x="{px}" y="{py-45}" width="460" height="45" fill="url(#wallHatch)" stroke="#64748B" stroke-width="1.5"/>')
    L.append(f'<text x="{px+16}" y="{py-18}" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="12">STRUCTURAL MASONRY / PARTITION WALL (200 mm)</text>')
    bx, bw, bd = px + 110, 240, 72.5
    L.append(f'<rect x="{bx}" y="{py}" width="{bw}" height="{bd}" fill="#1E293B" stroke="{COLORS["ink"]}" stroke-width="2"/>')
    L.append(f'<text x="{bx+bw/2}" y="{py+bd/2+4}" text-anchor="middle" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="12" font-weight="bold">SMART DB CHASSIS (480 × 145)</text>')
    L.append(f'<rect x="{bx+2}" y="{py+bd}" width="{bw-4}" height="10" fill="{COLORS["alabaster"]}" stroke="#0F172A" stroke-width="1"/>')
    hx, hy = bx + 4, py + bd + 5
    ang = math.radians(110)
    ox = hx + (bw - 8) * math.cos(ang)
    oy = hy + (bw - 8) * math.sin(ang)
    L.append(f'<path d="M {bx+bw-4},{hy} A {bw-8},{bw-8} 0 0 1 {ox:.1f},{oy:.1f}" fill="rgba(56,189,248,0.10)" stroke="{COLORS["dim"]}" stroke-width="1.8" stroke-dasharray="6,4"/>')
    L.append(f'<line x1="{hx}" y1="{hy}" x2="{ox:.1f}" y2="{oy:.1f}" stroke="{COLORS["alabaster"]}" stroke-width="8" stroke-linecap="round"/>')
    L.append(f'<line x1="{hx}" y1="{hy}" x2="{ox:.1f}" y2="{oy:.1f}" stroke="{COLORS["accent"]}" stroke-width="1.5"/>')
    L.append(f'<text x="{hx+75}" y="{hy+120}" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="13" font-weight="bold">110° MAX SWING ARC</text>')
    L.append(f'<text x="{hx+75}" y="{hy+138}" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="12">Clear Corridor Clearance ≥ 750 mm</text>')
    dim_h(L, bx, bx + bw, py - 65, "480 mm", py)
    dim_v(L, py, py + bd + 10, bx + bw + 44, "145 mm", bx + bw)
    dim_v(L, py, py + bd + 240, bx + bw + 115, "625 mm SWING", bx + bw, COLORS["warn"])

    L.append(f'<text x="800" y="555" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">VIEW C — ENLARGED DETAIL: DOOR EDGE, SEAL &amp; TELEMETRY LIGHTBAR (SCALE 1:2)</text>')
    dx, dy = 800, 580
    L.append(f'<rect x="{dx}" y="{dy}" width="1060" height="348" rx="8" fill="#0D1626" stroke="#334155" stroke-width="1.5"/>')
    # Shift section left by 40px so callouts fit with generous margin inside dx..dx+1060
    L.append(f'<polygon points="{dx+40},{dy+75} {dx+175},{dy+75} {dx+175},{dy+130} {dx+95},{dy+130} {dx+95},{dy+260} {dx+40},{dy+260}" fill="#334155" stroke="#94A3B8" stroke-width="2"/>')
    L.append(f'<circle cx="{dx+130}" cy="{dy+148}" r="11" fill="#0F172A" stroke="{COLORS["warn"]}" stroke-width="2"/>')
    L.append(f'<rect x="{dx+179}" y="{dy+87}" width="18" height="44" rx="2" fill="{COLORS["accent"]}" opacity="0.85"/>')
    L.append(f'<rect x="{dx+203}" y="{dy+87}" width="380" height="32" rx="4" fill="{COLORS["alabaster"]}" stroke="#475569" stroke-width="2"/>')
    L.append(f'<rect x="{dx+203}" y="{dy+119}" width="26" height="42" fill="#D6D0C4" stroke="#475569" stroke-width="1.5"/>')
    L.append(f'<rect x="{dx+465}" y="{dy+81}" width="74" height="16" rx="2" fill="#475569" stroke="{COLORS["ink"]}" stroke-width="1.5"/>')
    L.append(f'<rect x="{dx+203}" y="{dy+218}" width="400" height="12" fill="#1E3A5F" stroke="{COLORS["dim"]}" stroke-width="1.5"/>')
    L.append(f'<rect x="{dx+335}" y="{dy+174}" width="42" height="44" fill="#64748B" stroke="{COLORS["ink"]}" stroke-width="1.5"/>')
    dim_v(L, dy + 119, dy + 174, dx + 412, "11 mm NOM.", dx + 377, COLORS["accent"])
    dim_v(L, dy + 119, dy + 218, dx + 520, "23 mm CAVITY", dx + 377, COLORS["dim"])

    callout(L, dx + 95, dy + 97, dx + 640, dy + 56, "6063-T5 Anodized Bezel (Brushed Graphite)", "CNC 45° mitered trim, 1.5 mm shadow reveal", "start", COLORS["dim"])
    callout(L, dx + 188, dy + 109, dx + 640, dy + 114, "Micro-Perforated Telemetry Hairline", "3-color diffused lightguide (Grid / Alert / Backup)", "start", COLORS["accent"])
    callout(L, dx + 502, dy + 89, dx + 640, dy + 172, "Flush Magnetic Detent Latch + Tamper Lock", "Zero protruding hardware; child-safe release", "start", COLORS["warn"])
    callout(L, dx + 130, dy + 148, dx + 640, dy + 230, "EPDM Gasket (IP targets; untested)", "Proposed perimeter seal; ingress tests required", "start", COLORS["warn"])
    callout(L, dx + 356, dy + 196, dx + 640, dy + 288, "11 mm Nominal Gap; IP2XC Target", "Door closes cleanly even when MCBs tripped", "start", COLORS["accent"])

    L.append(f'<rect x="64" y="805" width="700" height="123" rx="8" fill="#0D1626" stroke="#334155" stroke-width="1.5"/>')
    L.append(f'<text x="84" y="833" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="14" font-weight="bold">PRODUCTION MATERIALS &amp; FINISH SPECIFICATION (CMFP)</text>')
    specs = [
        "• Outer Door: 1.6 mm CRCA Steel, Zinc-Phosphate + RAL 9002 Satin Alabaster Powder Coat (75 µm)",
        "• Architectural Bezel: 6063-T5 Extruded Aluminum, Brushed Dark Bronze-Graphite Anodized (15 µm)",
        "• Chassis Box: 1.5 mm CRCA Steel, RAL 7016 Micro-Textured Anthracite Epoxy-Polyester Coat",
        "• Internal Barriers: 2.0 / 2.5 mm UL94 V-0 Smoked Polycarbonate (PC-FR) & Nomex Dielectric Sheet",
    ]
    for idx, s in enumerate(specs):
        L.append(f'<text x="84" y="{858 + idx*20}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="12.5">{esc(s)}</text>')

    save_svg_png(L, "Sheet_01_Industrial_Design_Room_Integration")


def build_sheet_02():
    L = svg_header(
        "INVERTER & BATTERY VERTICAL WALL-MOUNT INTEGRATION",
        "02",
        "1:10",
        "Unified 480 mm Datum Stack | Stepped Depth Management (145→175→190 mm) | Concealed AC/DC Rear Raceway Spine",
    )

    sc = 0.36
    floor_y = 890

    def y_mm(mm): return floor_y - mm * sc

    L.append(f'<text x="72" y="64" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">FRONT ELEVATION (480 mm DATUM)</text>')
    fx = 160
    fw = 480 * sc
    L.append(f'<line x1="64" y1="{floor_y}" x2="460" y2="{floor_y}" stroke="{COLORS["ink"]}" stroke-width="3"/>')
    L.append(f'<rect x="{fx-10}" y="{y_mm(2040)}" width="{fw+20}" height="{(2040-120)*sc}" rx="4" fill="#1E293B" stroke="#475569" stroke-width="1.5"/>')

    L.append(f'<rect x="{fx}" y="{y_mm(680)}" width="{fw}" height="{500*sc}" rx="5" fill="{COLORS["alabaster"]}" stroke="#334155" stroke-width="2.5"/>')
    L.append(f'<text x="{fx+fw/2}" y="{y_mm(440)}" text-anchor="middle" fill="#0F172A" font-family="DejaVu Sans" font-size="13.5" font-weight="bold">LiFePO4 BATTERY</text>')
    L.append(f'<text x="{fx+fw/2}" y="{y_mm(395)}" text-anchor="middle" fill="#475569" font-family="DejaVu Sans" font-size="11">10.24 kWh | 51.2V 200Ah</text>')

    L.append(f'<rect x="{fx}" y="{y_mm(1140)}" width="{fw}" height="{440*sc}" rx="5" fill="{COLORS["alabaster"]}" stroke="#334155" stroke-width="2.5"/>')
    L.append(f'<circle cx="{fx+fw/2}" cy="{y_mm(920)}" r="15" fill="#0B111A" stroke="#334155" stroke-width="2"/>')
    L.append(f'<text x="{fx+fw/2}" y="{y_mm(820)}" text-anchor="middle" fill="#0F172A" font-family="DejaVu Sans" font-size="13" font-weight="bold">HYBRID INVERTER</text>')
    L.append(f'<text x="{fx+fw/2}" y="{y_mm(780)}" text-anchor="middle" fill="#475569" font-family="DejaVu Sans" font-size="11">10 kW 3-Phase MPPT</text>')

    L.append(f'<rect x="{fx}" y="{y_mm(2020)}" width="{fw}" height="{860*sc}" rx="5" fill="{COLORS["alabaster"]}" stroke="#334155" stroke-width="2.5"/>')
    L.append(f'<rect x="{fx+fw-9}" y="{y_mm(2000)}" width="4" height="{820*sc}" rx="2" fill="{COLORS["accent"]}"/>')
    L.append(f'<circle cx="{fx+fw/2}" cy="{y_mm(1580)}" r="17" fill="#0B111A" stroke="#334155" stroke-width="2"/>')
    L.append(f'<text x="{fx+fw/2}" y="{y_mm(1320)}" text-anchor="middle" fill="#0F172A" font-family="DejaVu Sans" font-size="13" font-weight="bold">OHM·CORE DB-36</text>')
    L.append(f'<text x="{fx+fw/2}" y="{y_mm(1275)}" text-anchor="middle" fill="#475569" font-family="DejaVu Sans" font-size="11">36-Ch Smart Board</text>')

    dim_h(L, fx, fx + fw, y_mm(2020) - 28, "480 mm", y_mm(2020))
    dim_v(L, y_mm(680), floor_y, fx - 54, "180 CLEAR", fx, COLORS["warn"])
    dim_v(L, y_mm(1140), y_mm(700), fx - 54, "440 mm", fx)
    dim_v(L, y_mm(2020), y_mm(1160), fx - 54, "860 mm", fx)
    dim_v(L, y_mm(2020), floor_y, fx + fw + 62, "2020 AFF", fx + fw, COLORS["accent"])

    L.append(f'<text x="560" y="64" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">RIGHT PROFILE (STEPPED DEPTH)</text>')
    wx = 860
    L.append(f'<rect x="{wx}" y="120" width="46" height="{floor_y-120}" fill="url(#wallHatch)" stroke="#64748B" stroke-width="1.5"/>')
    L.append(f'<line x1="560" y1="{floor_y}" x2="940" y2="{floor_y}" stroke="{COLORS["ink"]}" stroke-width="3"/>')

    # Draw stepped modules + distinct clear depth callouts to the left of each module
    for label, y_bot, y_top, d_mm, col in [
        ("Battery", 180, 680, 190, COLORS["phase_b"]),
        ("Inverter", 700, 1140, 175, COLORS["warn"]),
        ("Smart DB", 1160, 2020, 145, COLORS["accent"]),
    ]:
        sp_w = 35 * sc
        mod_w = d_mm * sc
        L.append(f'<rect x="{wx - sp_w}" y="{y_mm(y_top)}" width="{sp_w}" height="{(y_top-y_bot)*sc}" fill="#0F172A" stroke="{COLORS["dim"]}" stroke-width="1.2"/>')
        L.append(f'<rect x="{wx - mod_w}" y="{y_mm(y_top)}" width="{mod_w - sp_w}" height="{(y_top-y_bot)*sc}" rx="3" fill="{COLORS["alabaster"]}" stroke="#334155" stroke-width="2"/>')
        mid_y = (y_mm(y_top) + y_mm(y_bot)) / 2
        L.append(f'<line x1="{wx-mod_w-56}" y1="{mid_y}" x2="{wx-mod_w}" y2="{mid_y}" stroke="{col}" stroke-width="1.5"/>')
        L.append(f'<rect x="{wx-mod_w-135}" y="{mid_y-14}" width="84" height="26" rx="4" fill="#0B1320" stroke="{col}" stroke-width="1.2"/>')
        L.append(f'<text x="{wx-mod_w-93}" y="{mid_y+4}" text-anchor="middle" fill="{col}" font-family="DejaVu Sans Mono" font-size="12" font-weight="bold">{d_mm} mm</text>')

    for mm_val in [180, 680, 700, 1140, 1160, 2020]:
        yy = y_mm(mm_val)
        L.append(f'<line x1="{fx+fw}" y1="{yy}" x2="{wx-80}" y2="{yy}" stroke="#334155" stroke-width="0.9" stroke-dasharray="4,4"/>')

    L.append(f'<text x="1030" y="64" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">STEPPED SPINE &amp; RACEWAY CHANNELS</text>')
    sx, sy = 1030, 96
    L.append(f'<rect x="{sx}" y="{sy}" width="830" height="404" rx="8" fill="#0D1626" stroke="#334155" stroke-width="1.5"/>')
    L.append(f'<text x="{sx+24}" y="{sy+34}" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="13.5" font-weight="bold">HORIZONTAL CROSS-SECTION THROUGH REAR MOUNTING SPINE (480 × 38 mm)</text>')
    rx0, ry0 = sx + 26, sy + 64
    L.append(f'<rect x="{rx0}" y="{ry0}" width="778" height="88" fill="#1E293B" stroke="#94A3B8" stroke-width="2"/>')
    L.append(f'<rect x="{rx0+12}" y="{ry0+10}" width="240" height="68" fill="#2A1215" stroke="{COLORS["danger"]}" stroke-width="1.5"/>')
    L.append(f'<text x="{rx0+132}" y="{ry0+38}" text-anchor="middle" fill="{COLORS["danger"]}" font-family="DejaVu Sans" font-size="12" font-weight="bold">CH 1: DC POWER</text>')
    L.append(f'<text x="{rx0+132}" y="{ry0+56}" text-anchor="middle" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="11">Separate battery / PV ducts; size TBD</text>')

    L.append(f'<rect x="{rx0+268}" y="{ry0+10}" width="242" height="68" fill="#1E293B" stroke="{COLORS["warn"]}" stroke-width="1.5"/>')
    L.append(f'<text x="{rx0+389}" y="{ry0+38}" text-anchor="middle" fill="{COLORS["warn"]}" font-family="DejaVu Sans" font-size="12" font-weight="bold">CH 2: AC GRID &amp; BACKUP</text>')
    L.append(f'<text x="{rx0+389}" y="{ry0+56}" text-anchor="middle" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="11">Grid / backup interlock; size TBD</text>')

    L.append(f'<rect x="{rx0+526}" y="{ry0+10}" width="240" height="68" fill="#062822" stroke="{COLORS["accent"]}" stroke-width="1.5"/>')
    L.append(f'<text x="{rx0+646}" y="{ry0+38}" text-anchor="middle" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="12" font-weight="bold">CH 3: SELV COMMS</text>')
    L.append(f'<text x="{rx0+646}" y="{ry0+56}" text-anchor="middle" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="11">CAN-Bus + RS485 + BMS</text>')

    notes = [
        ("1. Stepped Depth Chamfer:", "190 mm (Battery) → 175 mm (Inverter) → 145 mm (DB) stepped via continuous 45° anodized flanges."),
        ("2. 20 mm Shadow-Gap Seals:", "Proposed sealed pass-throughs; ingress performance requires testing of the complete assembly."),
        ("3. Thermal Chimney:", "20 mm visual gap is provisional; thermal spacing must follow the selected inverter and battery."),
        ("4. Tool-Free Modular Dock:", "Connectors and service sequence remain to be selected; isolate all energy sources before service."),
    ]
    for i, (k, v) in enumerate(notes):
        yy = sy + 200 + i * 46
        L.append(f'<text x="{sx+24}" y="{yy}" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="13" font-weight="bold">{esc(k)}</text>')
        L.append(f'<text x="{sx+24}" y="{yy+18}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="12">{esc(v)}</text>')

    bx, by = 1030, 520
    L.append(f'<rect x="{bx}" y="{by}" width="830" height="408" rx="8" fill="#0D1626" stroke="#334155" stroke-width="1.5"/>')
    L.append(f'<text x="{bx+24}" y="{by+34}" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15" font-weight="bold">ILLUSTRATIVE ENERGY MODEL (92% SOC, 15% RESERVE, 92% EFF., 35W IDLE)</text>')
    bars = [
        ("Illustrative heavy load (not fixture)", 1.71, 109.08, COLORS["danger"], "4.2 kW AC load; no solar; calculated only"),
        ("Demo fixture after shedding (2.046 kW)", 3.49, 222.62, COLORS["warn"], "12 initially closed sheddable circuits open; no solar"),
        ("Illustrative low load (not fixture)", 10.19, 650, COLORS["accent"], "0.68 kW hypothetical load; not a measured runtime"),
    ]
    for i, (lbl, hrs, bar_w, col, sub) in enumerate(bars):
        yy = by + 80 + i * 100
        L.append(f'<text x="{bx+24}" y="{yy}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="13.5" font-weight="bold">{esc(lbl)}</text>')
        L.append(f'<rect x="{bx+24}" y="{yy+10}" width="{bar_w}" height="28" rx="4" fill="{col}" opacity="0.88"/>')
        L.append(f'<text x="{bx+34+bar_w}" y="{yy+29}" fill="{col}" font-family="DejaVu Sans Mono" font-size="14" font-weight="bold">{hrs} hrs</text>')
        L.append(f'<text x="{bx+24}" y="{yy+54}" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="12">{esc(sub)}</text>')

    save_svg_png(L, "Sheet_02_Vertical_Inverter_Battery_Stack")


def build_sheet_03():
    L = svg_header(
        "INTERNAL COMPONENT LAYOUT & ENGINEERING ARCHITECTURE (36 CHANNELS)",
        "03",
        "1:3 (Chassis Front) / 1:4 (Rear Plane)",
        "1×3P MCB | 36×1P MCB (12/Ph) | 36×Relays | 3×46,080 mm² PCBs (240×192mm) | 41×CTs (3×12 + 4 Mains + 1 CBCT)",
    )

    sc = 0.90
    cx, cy = 120, 122
    cw, ch = 480 * sc, 860 * sc

    L.append(f'<text x="{cx-30}" y="58" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15" font-weight="bold">FRONT CHASSIS VIEW (480 × 860 mm)</text>')
    L.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="4" fill="#111927" stroke="#64748B" stroke-width="3"/>')
    L.append(f'<rect x="{cx+8}" y="{cy+8}" width="{cw-16}" height="{ch-16}" fill="#0B111A" stroke="#334155" stroke-width="1.5"/>')

    z0_h = 155 * sc
    L.append(f'<rect x="{cx+12}" y="{cy+12}" width="{cw-24}" height="{z0_h-6}" rx="3" fill="#131F30" stroke="#38BDF8" stroke-width="1.2" stroke-dasharray="4,3"/>')
    L.append(f'<text x="{cx+20}" y="{cy+28}" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="10.5" font-weight="bold">ZONE 0 — INCOMER, MAINS CTs, CBCT &amp; GATEWAY (155 mm)</text>')

    mcb3_x, mcb3_y = cx + 22, cy + 40
    L.append(f'<rect x="{mcb3_x}" y="{mcb3_y}" width="{54*sc}" height="{82*sc}" rx="2" fill="#E2E8F0" stroke="#0F172A" stroke-width="1.5"/>')
    for k in range(3):
        L.append(f'<rect x="{mcb3_x+4+k*15}" y="{mcb3_y+24}" width="11" height="20" fill="#334155"/>')
    L.append(f'<text x="{mcb3_x+27*sc}" y="{mcb3_y+66}" text-anchor="middle" fill="#0F172A" font-family="DejaVu Sans" font-size="8.5" font-weight="bold">3P 100A</text>')

    L.append(f'<rect x="{mcb3_x+54*sc+5}" y="{mcb3_y}" width="{18*sc}" height="{82*sc}" rx="2" fill="#94A3B8" stroke="#0F172A" stroke-width="1.5"/>')
    L.append(f'<text x="{mcb3_x+54*sc+13}" y="{mcb3_y+45}" text-anchor="middle" fill="#0F172A" font-family="DejaVu Sans" font-size="9" font-weight="bold">N</text>')

    ct_cols = [COLORS["phase_r"], COLORS["phase_y"], COLORS["phase_b"], COLORS["neutral"]]
    ct_lbls = ["CT-R", "CT-Y", "CT-B", "CT-N"]
    for i in range(4):
        tx = cx + 106 + i * 28
        ty = cy + 42
        L.append(f'<rect x="{tx}" y="{ty}" width="23" height="32" rx="4" fill="#1E293B" stroke="{ct_cols[i]}" stroke-width="2"/>')
        L.append(f'<text x="{tx+11.5}" y="{ty+20}" text-anchor="middle" fill="{ct_cols[i]}" font-family="DejaVu Sans" font-size="8" font-weight="bold">{ct_lbls[i]}</text>')

    cbx, cby = cx + 162, cy + 106
    L.append(f'<circle cx="{cbx}" cy="{cby}" r="18" fill="#1E293B" stroke="{COLORS["accent"]}" stroke-width="2.5"/>')
    L.append(f'<circle cx="{cbx}" cy="{cby}" r="8" fill="#0B111A" stroke="#64748B" stroke-width="1.5"/>')
    L.append(f'<text x="{cbx+52}" y="{cby+4}" text-anchor="middle" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="9.5" font-weight="bold">CBCT (#41)</text>')

    L.append(f'<rect x="{cx+252}" y="{cy+38}" width="158" height="17" rx="2" fill="#CA8A04" stroke="#FEF08A" stroke-width="1"/>')
    L.append(f'<text x="{cx+331}" y="{cy+50}" text-anchor="middle" fill="#0F172A" font-family="DejaVu Sans" font-size="9" font-weight="bold">PE EARTH BAR (38-WAY M6)</text>')
    L.append(f'<rect x="{cx+252}" y="{cy+60}" width="158" height="17" rx="2" fill="#3B82F6" stroke="#93C5FD" stroke-width="1"/>')
    L.append(f'<text x="{cx+331}" y="{cy+72}" text-anchor="middle" fill="#FFFFFF" font-family="DejaVu Sans" font-size="9" font-weight="bold">NEUTRAL BAR (38-WAY)</text>')
    L.append(f'<rect x="{cx+268}" y="{cy+84}" width="142" height="44" rx="3" fill="#064E3B" stroke="{COLORS["accent"]}" stroke-width="1.5"/>')
    L.append(f'<text x="{cx+339}" y="{cy+104}" text-anchor="middle" fill="#FFFFFF" font-family="DejaVu Sans" font-size="9.5" font-weight="bold">OHM EDGE GATEWAY</text>')
    L.append(f'<text x="{cx+339}" y="{cy+118}" text-anchor="middle" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="8.5">+ Dual Isolated 12V/5V PSU</text>')

    duct_w = 40 * sc
    L.append(f'<rect x="{cx+16}" y="{cy+z0_h+10}" width="{duct_w}" height="{3*215*sc-10}" fill="#1E293B" stroke="#475569" stroke-width="1.5"/>')
    L.append(f'<rect x="{cx+cw-16-duct_w}" y="{cy+z0_h+10}" width="{duct_w}" height="{3*215*sc-10}" fill="#1E293B" stroke="#475569" stroke-width="1.5"/>')

    phases = [("PHASE R (L1) — CH 01..12", COLORS["phase_r"]), ("PHASE Y (L2) — CH 13..24", COLORS["phase_y"]), ("PHASE B (L3) — CH 25..36", COLORS["phase_b"])]
    dev_x = cx + (cw - 216 * sc) / 2
    for p_idx, (p_title, p_col) in enumerate(phases):
        py = cy + z0_h + 10 + p_idx * 215 * sc
        ph = 208 * sc
        L.append(f'<rect x="{cx+60}" y="{py}" width="{cw-120}" height="{ph}" rx="3" fill="#0F172A" stroke="{p_col}" stroke-width="1.4"/>')
        L.append(f'<text x="{cx+68}" y="{py+10}" fill="{p_col}" font-family="DejaVu Sans" font-size="8.2" font-weight="bold">{p_title}</text>')

        for ch_i in range(12):
            mx = dev_x + ch_i * 18 * sc
            mw = 16.2 * sc
            L.append(f'<rect x="{mx}" y="{py+16*sc}" width="{mw}" height="{85*sc}" rx="1.5" fill="#E2E8F0" stroke="#0F172A" stroke-width="0.9"/>')
            L.append(f'<rect x="{mx+2.5}" y="{py+42*sc}" width="{mw-5}" height="12" fill="{p_col}"/>')
            L.append(f'<line x1="{mx+mw/2}" y1="{py+101*sc}" x2="{mx+mw/2}" y2="{py+105*sc}" stroke="{p_col}" stroke-width="2"/>')
            L.append(f'<rect x="{mx}" y="{py+105*sc}" width="{mw}" height="{78*sc}" rx="1.5" fill="#CBD5E1" stroke="#0F172A" stroke-width="0.9"/>')
            L.append(f'<circle cx="{mx+mw/2}" cy="{py+128*sc}" r="2.2" fill="#10B981"/>')

        ct_y = py + 186 * sc
        L.append(f'<rect x="{dev_x-4}" y="{ct_y}" width="{224*sc}" height="{26*sc}" rx="3" fill="#020617" stroke="{COLORS["accent"]}" stroke-width="1.5"/>')
        for ch_i in range(12):
            mx = dev_x + ch_i * 18 * sc + 8 * sc
            L.append(f'<circle cx="{mx}" cy="{ct_y+13*sc}" r="4.2" fill="#1E293B" stroke="{COLORS["dim"]}" stroke-width="1"/>')
        # Output terminals are in a lateral service strip; below-row space is insufficient.
        for terminal_i in range(12):
            tx = cx + 372 * sc
            ty = py + (30 + terminal_i * 6.2) * sc
            L.append(f'<rect x="{tx}" y="{ty}" width="{42*sc}" height="{6*sc}" fill="#475569" stroke="#94A3B8" stroke-width="0.4"/>')
        L.append(f'<text x="{cx+393*sc}" y="{py+120*sc}" text-anchor="middle" fill="#94A3B8" font-family="DejaVu Sans" font-size="6.5">TERM ×12</text>')

    z4_y = cy + z0_h + 10 + 3 * 215 * sc
    L.append(f'<rect x="{cx+12}" y="{z4_y}" width="{cw-24}" height="{50*sc}" rx="3" fill="#131F30" stroke="#475569" stroke-width="1.2"/>')
    L.append(f'<text x="{cx+cw/2}" y="{z4_y+26}" text-anchor="middle" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="10.5" font-weight="bold">ZONE 4 — GLAND PLATE &amp; INVERTER UMBILICAL (57 mm)</text>')

    dim_h(L, cx, cx + cw, cy - 26, "480 mm", cy)
    dim_v(L, cy, cy + ch, cx - 54, "860 mm", cx)

    px, py = 650, 96
    pw, ph = 360, 620
    L.append(f'<text x="{px}" y="58" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15" font-weight="bold">REAR SELV PLANE (3 × 46,080 mm²)</text>')
    L.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="4" fill="#0D1626" stroke="#475569" stroke-width="2"/>')
    L.append(f'<text x="{px+pw/2}" y="{py+26}" text-anchor="middle" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="11" font-weight="bold">BEHIND 2 mm UL94 V-0 DIELECTRIC SHIELD</text>')
    for i, lbl in enumerate(["PCB-R (240 × 192 mm = 46,080 mm²)", "PCB-Y (240 × 192 mm = 46,080 mm²)", "PCB-B (240 × 192 mm = 46,080 mm²)"]):
        by = py + 58 + i * 172
        L.append(f'<rect x="{px+44}" y="{by}" width="272" height="148" rx="4" fill="{COLORS["pcb"]}" stroke="{COLORS["accent"]}" stroke-width="2"/>')
        L.append(f'<rect x="{px+62}" y="{by+18}" width="104" height="32" fill="#0F172A" stroke="#34D399" stroke-width="1"/>')
        L.append(f'<text x="{px+114}" y="{by+38}" text-anchor="middle" fill="#34D399" font-family="DejaVu Sans" font-size="9.5" font-weight="bold">Proposed DSP</text>')
        L.append(f'<rect x="{px+182}" y="{by+18}" width="116" height="32" fill="#0F172A" stroke="#38BDF8" stroke-width="1"/>')
        L.append(f'<text x="{px+240}" y="{by+38}" text-anchor="middle" fill="#38BDF8" font-family="DejaVu Sans" font-size="9.5" font-weight="bold">12× H-BRIDGE</text>')
        L.append(f'<rect x="{px+62}" y="{by+62}" width="236" height="26" fill="#0F172A" stroke="#F59E0B" stroke-width="1"/>')
        L.append(f'<text x="{px+180}" y="{by+79}" text-anchor="middle" fill="#F59E0B" font-family="DejaVu Sans" font-size="9.5" font-weight="bold">24-BIT SIMULTANEOUS AFE (12 CT CH)</text>')
        L.append(f'<text x="{px+180}" y="{by+114}" text-anchor="middle" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="10.5" font-weight="bold">{lbl}</text>')
        L.append(f'<text x="{px+180}" y="{by+132}" text-anchor="middle" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="9.5">Isolated RS485 target; untested</text>')
    L.append(f'<text x="{px+pw/2}" y="{py+ph-18}" text-anchor="middle" fill="{COLORS["warn"]}" font-family="DejaVu Sans" font-size="11" font-weight="bold">ZERO AC FIELD WIRING CROSSES SELV PCBs</text>')

    tx, ty = 1050, 96
    L.append(f'<text x="{tx}" y="58" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15" font-weight="bold">COMPONENT ACCOUNTING (CONCEPT)</text>')
    L.append(f'<rect x="{tx}" y="{ty}" width="810" height="432" rx="8" fill="#0D1626" stroke="#334155" stroke-width="1.5"/>')
    headers = [("Component", tx+20), ("PS Req", tx+255), ("Design Qty", tx+350), ("Dimensions / Placement", tx+465)]
    L.append(f'<rect x="{tx}" y="{ty}" width="810" height="40" rx="6" fill="#162235"/>')
    for h_txt, hx in headers:
        L.append(f'<text x="{hx}" y="{ty+26}" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="13" font-weight="bold">{h_txt}</text>')
    rows = [
        ("Three-Pole Main MCB", "1", "1", "54×85×73 mm | Zone 0 Incomer (100A 10kA)"),
        ("Single-Pole MCBs", "12/phase", "36 (12×3)*", "18×85×73 mm ea | 1:1 on R, Y, B top rails"),
        ("Single-Pole Latching Relays", "36", "36", "18×78×62 mm ea | 1:1 below MCBs (0W hold)"),
        ("Phase Intelligence PCBs", "3 (~46,080)", "3", "240×192 mm (46,080 mm² exact) | Rear SELV"),
        ("Channel Current Transf.", "36 (3×12)", "36 (3 Bars)", "3× 12-CT Monoblock (224×26×24 mm)"),
        ("Mains CTs (R, Y, B, N)", "4", "4", "22×28×28 mm toroidal | Zone 0 Riser"),
        ("Earth Leakage CBCT", "1", "1", "48mm OD toroidal | Encompasses R+Y+B+N"),
        ("TOTAL CTs ACCOUNTED", "41", "41 (count only)", "36 Channel + 4 Mains + 1 CBCT = 41"),
    ]
    for i, (c1, c2, c3, c4) in enumerate(rows):
        ry_row = ty + 48 + i * 47
        if i == 7:
            L.append(f'<rect x="{tx+8}" y="{ry_row-10}" width="794" height="38" rx="4" fill="#064E3B" opacity="0.6"/>')
        else:
            L.append(f'<line x1="{tx+12}" y1="{ry_row+30}" x2="{tx+798}" y2="{ry_row+30}" stroke="#1E293B" stroke-width="1"/>')
        col_txt = COLORS["accent"] if i == 7 else COLORS["ink"]
        L.append(f'<text x="{tx+20}" y="{ry_row+16}" fill="{col_txt}" font-family="DejaVu Sans" font-size="12.5" font-weight="bold">{esc(c1)}</text>')
        L.append(f'<text x="{tx+255}" y="{ry_row+16}" fill="{COLORS["muted"]}" font-family="DejaVu Sans Mono" font-size="12.5">{esc(c2)}</text>')
        L.append(f'<text x="{tx+350}" y="{ry_row+16}" fill="{COLORS["accent"]}" font-family="DejaVu Sans Mono" font-size="12.5" font-weight="bold">{esc(c3)}</text>')
        L.append(f'<text x="{tx+465}" y="{ry_row+16}" fill="{col_txt}" font-family="DejaVu Sans" font-size="11.5">{esc(c4)}</text>')

    nx, ny = 1050, 550
    L.append(f'<rect x="{nx}" y="{ny}" width="810" height="378" rx="8" fill="#0D1626" stroke="#334155" stroke-width="1.5"/>')
    L.append(f'<text x="{nx+24}" y="{ny+34}" fill="{COLORS["warn"]}" font-family="DejaVu Sans" font-size="14" font-weight="bold">* ENGINEERING CLARIFICATION &amp; SERVICEABILITY ARCHITECTURE</text>')
    bullets = [
        ("1. Brief Quantity Conflict:", "36 channels imply 36 MCBs; table says 12. Organizer clarification remains open; no alternate topology assumed."),
        ("2. Zero-Spaghetti 1:1 Drop:", "MCB → 15 mm straight copper jumper → Latching Relay → 12-CT Monoblock → Outgoing Spring Terminal."),
        ("3. Front-Only Maintenance:", "Proposed removable shroud and hinged DIN trays; service only after isolation and proving dead."),
        ("4. Nominal Door Closure:", "12 mm assumed toggle projection within 23 mm cavity; confirm 11 mm gap on a tolerance-aware physical build."),
        ("5. Standby Heat Budget:", "Bistable coils need no hold power; contact, driver, MCB and busbar losses still require measurement."),
    ]
    for i, (k, v) in enumerate(bullets):
        yy = ny + 68 + i * 60
        L.append(f'<text x="{nx+24}" y="{yy}" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="12.5" font-weight="bold">{esc(k)}</text>')
        L.append(f'<text x="{nx+24}" y="{yy+19}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="11.5">{esc(v)}</text>')

    save_svg_png(L, "Sheet_03_Internal_Layout_BOM_36Ch")


def build_sheet_04():
    L = svg_header(
        "ELECTRICAL SAFETY, SEPARATION, CLEARANCES & IP TARGETS",
        "04",
        "1:2 (Section) / NTS",
        "IEC 61439-3 / IEC 60664-1 review targets | IP42 / IP2XC proposed | No certification claimed",
    )

    L.append(f'<text x="72" y="58" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">HORIZONTAL SECTION A-A: DEPTH STACKUP &amp; CREEPAGE / CLEARANCE ZONES (145 mm TOTAL)</text>')
    sx, sy = 90, 130
    sc = 4.4
    L.append(f'<rect x="{sx-36}" y="{sy}" width="36" height="450" fill="url(#wallHatch)" stroke="#64748B" stroke-width="2"/>')
    L.append(f'<rect x="{sx}" y="{sy}" width="8" height="450" fill="#475569" stroke="#CBD5E1" stroke-width="1"/>')
    pcb_x = sx + 14 * sc
    L.append(f'<rect x="{sx+8}" y="{sy+75}" width="{14*sc-8}" height="16" fill="#CA8A04"/>')
    L.append(f'<rect x="{sx+8}" y="{sy+360}" width="{14*sc-8}" height="16" fill="#CA8A04"/>')
    L.append(f'<rect x="{pcb_x}" y="{sy+45}" width="10" height="360" fill="{COLORS["pcb"]}" stroke="{COLORS["accent"]}" stroke-width="2"/>')
    L.append(f'<rect x="{sx+12}" y="{sy+110}" width="{26*sc}" height="230" fill="rgba(16,185,129,0.08)" stroke="{COLORS["accent"]}" stroke-dasharray="4,3"/>')
    L.append(f'<text x="{sx+12+13*sc}" y="{sy+220}" text-anchor="middle" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="12.5" font-weight="bold">SELV ZONE</text>')
    L.append(f'<text x="{sx+12+13*sc}" y="{sy+240}" text-anchor="middle" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="10.5">3.3V / 12V Sensing</text>')

    bar_x = sx + 30 * sc
    L.append(f'<rect x="{bar_x}" y="{sy+20}" width="10" height="410" fill="#F59E0B" opacity="0.85"/>')
    din_x = bar_x + 18 * sc
    L.append(f'<rect x="{din_x}" y="{sy+165}" width="12" height="120" fill="#94A3B8"/>')
    mcb_x = din_x + 10
    mcb_w = 56 * sc
    L.append(f'<rect x="{mcb_x}" y="{sy+96}" width="{mcb_w}" height="258" rx="4" fill="#CBD5E1" stroke="#0F172A" stroke-width="2"/>')
    L.append(f'<rect x="{mcb_x+mcb_w}" y="{sy+204}" width="{12*sc}" height="42" rx="3" fill="#EF4444" stroke="#0F172A" stroke-width="1.5"/>')
    L.append(f'<rect x="{bar_x+14}" y="{sy+28}" width="{70*sc}" height="50" fill="rgba(239,68,68,0.09)" stroke="{COLORS["danger"]}" stroke-dasharray="4,3"/>')
    L.append(f'<text x="{bar_x+14+35*sc}" y="{sy+50}" text-anchor="middle" fill="{COLORS["danger"]}" font-family="DejaVu Sans" font-size="12.5" font-weight="bold">LV POWER ZONE (230/415V AC)</text>')
    L.append(f'<text x="{bar_x+14+35*sc}" y="{sy+68}" text-anchor="middle" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="10.5">10 kA Icn | Reinforced Barriers</text>')

    df_x = mcb_x + mcb_w - 4
    L.append(f'<rect x="{df_x}" y="{sy+10}" width="11" height="186" fill="#38BDF8" opacity="0.8"/>')
    L.append(f'<rect x="{df_x}" y="{sy+254}" width="11" height="186" fill="#38BDF8" opacity="0.8"/>')

    door_x = sx + 145 * sc - 16
    L.append(f'<rect x="{door_x}" y="{sy}" width="16" height="450" rx="3" fill="{COLORS["alabaster"]}" stroke="#334155" stroke-width="2"/>')
    L.append(f'<circle cx="{door_x-5}" cy="{sy+14}" r="6" fill="{COLORS["warn"]}"/>')
    L.append(f'<circle cx="{door_x-5}" cy="{sy+436}" r="6" fill="{COLORS["warn"]}"/>')

    dim_h(L, sx, sx + 145 * sc, sy - 26, "145 mm PROPOSED OUTSIDE DEPTH", sy, box_w=240)
    dim_h(L, sx, bar_x, sy + 478, "30 mm SELV", sy + 450, COLORS["accent"], box_w=105)
    dim_h(L, bar_x, df_x, sy + 478, "90 mm LV ZONE", sy + 450, COLORS["danger"], box_w=125)
    dim_h(L, df_x + 11, door_x, sy + 478, "23 mm DOOR GAP", sy + 450, COLORS["dim"], box_w=125)
    dim_h(L, mcb_x + mcb_w + 12 * sc, door_x, sy + 225, "11 mm", sy + 225, COLORS["warn"], box_w=54)

    # All 3 callouts strictly above y=325 so zero collision with matrix box below!
    callout(L, bar_x + 5, sy + 36, sx + 690, sy + 24, "2.0 mm UL94 V-0 Dielectric Barrier + 14 mm Air", "Isolation target; full path assessment required", "start", COLORS["warn"])
    callout(L, df_x + 5, sy + 95, sx + 690, sy + 88, "Proposed IP2XC Polycarbonate Dead-Front", "Captive fixings; verify access protection", "start", COLORS["dim"])
    callout(L, door_x + 8, sy + 165, sx + 690, sy + 152, "EPDM Seal: Indoor IP Targets, Untested", "Braided 6 mm² Cu door-to-chassis PE bonding strap", "start", COLORS["accent"])

    cx0, cy0 = 780, 340
    L.append(f'<rect x="{cx0}" y="{cy0}" width="1080" height="292" rx="8" fill="#0D1626" stroke="#334155" stroke-width="1.5"/>')
    L.append(f'<text x="{cx0+22}" y="{cy0+32}" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15" font-weight="bold">ELECTRICAL SAFETY, IP RATING &amp; STANDARD COMPLIANCE MATRIX</text>')
    s_rows = [
        ("Assembly Standard", "IEC 61439-1 / IEC 61439-3", "Domestic Distribution Board (DBO), 100A Incomer, 415V AC 3P+N+PE"),
        ("Ingress & Impact", "IEC 60529 / IEC 62262", "IP42 / IP2XC / IK08 proposed; physical tests required; no outdoor rating claimed"),
        ("Clearance & Creepage", "IEC 60664-1 (Cat III)", "Proposed 10 mm air / 8 mm creepage; verify insulation conditions and test voltages"),
        ("Residual Monitor / Arc Concept", "IEC 62020-1 / IEC 62606", "CBCT monitoring cannot locate a channel; independent RCD/RCBO protection required"),
        ("Protective Earthing", "IS 3043 / IEC 60364", "Dual M6 Brass Studs + 38-way PE Bar + 6 mm² Braided Door Strap"),
    ]
    for i, (k, std, desc) in enumerate(s_rows):
        yy = cy0 + 66 + i * 46
        L.append(f'<text x="{cx0+22}" y="{yy}" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="13" font-weight="bold">{esc(k)}</text>')
        L.append(f'<text x="{cx0+225}" y="{yy}" fill="{COLORS["warn"]}" font-family="DejaVu Sans Mono" font-size="12.5" font-weight="bold">{esc(std)}</text>')
        L.append(f'<text x="{cx0+465}" y="{yy}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="12">{esc(desc)}</text>')
        if i < 4:
            L.append(f'<line x1="{cx0+20}" y1="{yy+16}" x2="{cx0+1060}" y2="{yy+16}" stroke="#1E293B" stroke-width="1"/>')

    vx, vy = 72, 660
    L.append(f'<rect x="{vx}" y="{vy}" width="1788" height="270" rx="8" fill="#0D1626" stroke="#334155" stroke-width="1.5"/>')
    L.append(f'<text x="{vx+24}" y="{vy+34}" fill="{COLORS["warn"]}" font-family="DejaVu Sans" font-size="15" font-weight="bold">CRITICAL ENGINEERING ASSUMPTIONS &amp; VERIFICATION TEST PLAN (REQUIRED BY CHALLENGE BRIEF)</text>')

    assumptions = [
        ("A1. Environment & IP Target:", "Indoor residential concept. IP42 / IP2XC are targets only; seals, probes and ingress tests remain open. Outdoor use needs a new assessment."),
        ("A2. Load Diversity & Thermal:", "Thermal result withdrawn: contact / MCB / busbar / PSU losses and diversity need validation. No universal 35 K limit or measured temperature rise is claimed."),
        ("A3. Verification Required:", "Competent lab to select dielectric, impulse, thermal, IP, fault coordination and sensor tests. All remain planned, not completed."),
        ("A4. 12 vs 36 SP MCB Scope:", "36 MCBs follow the 36-channel objective and 12-per-phase remark. Table Qty 12 is unresolved. Alternate protection arrangements require redesign."),
    ]
    for i, (k, v) in enumerate(assumptions):
        yy = vy + 72 + i * 48
        L.append(f'<text x="{vx+24}" y="{yy}" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="13" font-weight="bold">{esc(k)}</text>')
        L.append(f'<text x="{vx+270}" y="{yy}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="12.5">{esc(v)}</text>')

    save_svg_png(L, "Sheet_04_Safety_Compliance_Clearances")


def write_box_triangles(tris, x0, y0, z0, x1, y1, z1):
    v = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    faces = [
        (0, 2, 1), (0, 3, 2),
        (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4),
        (2, 3, 7), (2, 7, 6),
        (1, 2, 6), (1, 6, 5),
        (3, 0, 4), (3, 4, 7),
    ]
    for a, b, c in faces:
        tris.append((v[a], v[b], v[c]))


def write_hollow_ring_tris(tris, cx, cy, z0, z1, r_in, r_out, segs=24):
    for i in range(segs):
        t0 = 2 * math.pi * i / segs
        t1 = 2 * math.pi * ((i + 1) % segs) / segs
        c0, s0 = math.cos(t0), math.sin(t0)
        c1, s1 = math.cos(t1), math.sin(t1)
        p_in0_b = (cx + r_in * c0, cy + r_in * s0, z0)
        p_in1_b = (cx + r_in * c1, cy + r_in * s1, z0)
        p_out0_b = (cx + r_out * c0, cy + r_out * s0, z0)
        p_out1_b = (cx + r_out * c1, cy + r_out * s1, z0)
        p_in0_t = (cx + r_in * c0, cy + r_in * s0, z1)
        p_in1_t = (cx + r_in * c1, cy + r_in * s1, z1)
        p_out0_t = (cx + r_out * c0, cy + r_out * s0, z1)
        p_out1_t = (cx + r_out * c1, cy + r_out * s1, z1)
        tris.append((p_in0_t, p_out0_t, p_out1_t))
        tris.append((p_in0_t, p_out1_t, p_in1_t))
        tris.append((p_in0_b, p_out1_b, p_out0_b))
        tris.append((p_in0_b, p_in1_b, p_out1_b))
        tris.append((p_out0_b, p_out1_b, p_out1_t))
        tris.append((p_out0_b, p_out1_t, p_out0_t))
        tris.append((p_in0_b, p_in1_t, p_in1_b))
        tris.append((p_in0_b, p_in0_t, p_in1_t))


def save_binary_stl(path: str, tris: list):
    with open(path, "wb") as f:
        header = b"SustLabs OHM-CORE DB-36 3D Printable CAD Part".ljust(80, b"\0")
        f.write(header)
        f.write(struct.pack("<I", len(tris)))
        for p1, p2, p3 in tris:
            u = np.array(p2) - np.array(p1)
            v = np.array(p3) - np.array(p1)
            n = np.cross(u, v)
            norm = np.linalg.norm(n)
            if norm > 0:
                n = n / norm
            f.write(struct.pack("<12fH", float(n[0]), float(n[1]), float(n[2]),
                                float(p1[0]), float(p1[1]), float(p1[2]),
                                float(p2[0]), float(p2[1]), float(p2[2]),
                                float(p3[0]), float(p3[1]), float(p3[2]), 0))
    print(f"Generated STL: {path} ({len(tris)} triangles)")


def build_fabrication_kit():
    from repair_fabrication import build
    build(OUT_FAB)

    svg_df = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="472mm" height="850mm" viewBox="0 0 472 850">',
        '  <title>OHM-CORE DB-36 1:1 Laser Cut Dead-Front Escutcheon (2.5mm Smoked Acrylic)</title>',
        '  <rect x="0" y="0" width="472" height="850" rx="3" fill="none" stroke="#FF0000" stroke-width="0.3"/>',
    ]
    for hx in [16, 456]:
        for hy in [20, 425, 830]:
            svg_df.append(f'  <circle cx="{hx}" cy="{hy}" r="3" fill="none" stroke="#FF0000" stroke-width="0.3"/>')
    svg_df.append('  <rect x="28" y="42" width="55" height="46" rx="1" fill="none" stroke="#FF0000" stroke-width="0.3"/>')
    svg_df.append('  <text x="55" y="36" text-anchor="middle" fill="#0000FF" font-family="Arial" font-size="5">MAIN 3P MCB 100A</text>')
    for p_idx, pname in enumerate(["PHASE R (CH 01-12)", "PHASE Y (CH 13-24)", "PHASE B (CH 25-36)"]):
        by = 165 + p_idx * 215
        svg_df.append(f'  <text x="236" y="{by-6}" text-anchor="middle" fill="#0000FF" font-family="Arial" font-size="6">{pname}</text>')
        svg_df.append(f'  <rect x="128" y="{by}" width="216" height="46" rx="1" fill="none" stroke="#FF0000" stroke-width="0.3"/>')
        svg_df.append(f'  <rect x="128" y="{by+92}" width="216" height="34" rx="1" fill="none" stroke="#FF0000" stroke-width="0.3"/>')
        for c in range(12):
            svg_df.append(f'  <text x="{137 + c*18}" y="{by+56}" text-anchor="middle" fill="#0000FF" font-family="Arial" font-size="4.2">C{p_idx*12+c+1:02d}</text>')
    svg_df.append('<line x1="32" y1="800" x2="132" y2="800" stroke="#0000FF" stroke-width="0.3"/><text x="32" y="808" fill="#0000FF" font-family="Arial" font-size="5">100 mm scale check (engrave)</text>')
    svg_df.append('</svg>')
    with open(os.path.join(OUT_FAB, "laser_cut_acrylic_deadfront_1to1.svg"), "w") as f:
        f.write("\n".join(svg_df))

    svg_ply = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="480mm" height="860mm" viewBox="0 0 480 860">',
        '  <title>OHM-CORE DB-36 1:1 Plywood Prototype Backplate (12mm SustLabs Plywood)</title>',
        '  <rect x="0" y="0" width="480" height="860" rx="3" fill="none" stroke="#FF0000" stroke-width="0.3"/>',
    ]
    for y_rail, label in [(65, "ZONE 0 DIN RAIL (3P MCB)"), (188, "PHASE R MCB RAIL"), (280, "PHASE R RELAY RAIL"),
                          (403, "PHASE Y MCB RAIL"), (495, "PHASE Y RELAY RAIL"),
                          (618, "PHASE B MCB RAIL"), (710, "PHASE B RELAY RAIL")]:
        svg_ply.append(f'  <line x1="110" y1="{y_rail}" x2="370" y2="{y_rail}" stroke="#0000FF" stroke-width="0.3" stroke-dasharray="3,2"/>')
        svg_ply.append(f'  <circle cx="122" cy="{y_rail}" r="2.2" fill="none" stroke="#FF0000" stroke-width="0.3"/>')
        svg_ply.append(f'  <circle cx="358" cy="{y_rail}" r="2.2" fill="none" stroke="#FF0000" stroke-width="0.3"/>')
        svg_ply.append(f'  <text x="240" y="{y_rail-4}" text-anchor="middle" fill="#0000FF" font-family="Arial" font-size="5">{label}</text>')
    svg_ply.append('<line x1="32" y1="800" x2="132" y2="800" stroke="#0000FF" stroke-width="0.3"/><text x="32" y="808" fill="#0000FF" font-family="Arial" font-size="5">100 mm scale check (engrave)</text>')
    svg_ply.append('</svg>')
    with open(os.path.join(OUT_FAB, "laser_cut_plywood_chassis_1to1.svg"), "w") as f:
        f.write("\n".join(svg_ply))
    print("Generated 1:1 Laser-Cut SVG templates in", OUT_FAB)


if __name__ == "__main__":
    build_sheet_01()
    build_sheet_02()
    build_sheet_03()
    build_sheet_04()
    build_fabrication_kit()
