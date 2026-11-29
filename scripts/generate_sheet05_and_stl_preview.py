import os
import math
import struct
import numpy as np
import cairosvg
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

OUT_CAD = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "deliverables/cad_sheets")
OUT_FAB = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "deliverables/fabrication_kit")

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
    "alabaster": "#E7E2D8",
    "graphite": "#1E293B",
    "pcb": "#064E3B",
}


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def iso_proj(x: float, y: float, z: float, ox: float, oy: float, scale: float) -> tuple[float, float]:
    """True 30-degree Isometric projection:
    x -> right-down (+30 deg), z -> left-down (-30 deg, depth toward viewer), y -> vertical UP.
    """
    c30 = math.cos(math.radians(30))
    s30 = math.sin(math.radians(30))
    sx = ox + (x * c30 - z * c30) * scale
    sy = oy + (x * s30 + z * s30 - y) * scale
    return sx, sy


def draw_iso_box(L: list[str], x0: float, y0: float, z0: float, dx: float, dy: float, dz: float,
                 ox: float, oy: float, sc: float,
                 col_front: str, col_side: str, col_top: str, stroke: str = "#334155", sw: float = 1.5, opacity: float = 1.0):
    # 8 corners: x in [x0, x0+dx], y in [y0, y0+dy], z in [z0, z0+dz]
    # Standard view looks at +X (right face), +Z (front face toward left-down), +Y (top face)
    p = lambda x, y, z: iso_proj(x, y, z, ox, oy, sc)
    # Front face (z = z0 + dz)
    f_pts = [p(x0, y0, z0+dz), p(x0+dx, y0, z0+dz), p(x0+dx, y0+dy, z0+dz), p(x0, y0+dy, z0+dz)]
    # Right face (x = x0 + dx)
    r_pts = [p(x0+dx, y0, z0+dz), p(x0+dx, y0, z0), p(x0+dx, y0+dy, z0), p(x0+dx, y0+dy, z0+dz)]
    # Top face (y = y0 + dy)
    t_pts = [p(x0, y0+dy, z0+dz), p(x0+dx, y0+dy, z0+dz), p(x0+dx, y0+dy, z0), p(x0, y0+dy, z0)]

    for pts, fill in [(r_pts, col_side), (t_pts, col_top), (f_pts, col_front)]:
        pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        L.append(f'<polygon points="{pts_str}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')


def iso_dim_line(L: list[str], p1: tuple[float, float], p2: tuple[float, float], label: str, offset_x: float = 0, offset_y: float = 0, color: str = "#38BDF8"):
    x1, y1 = p1[0] + offset_x, p1[1] + offset_y
    x2, y2 = p2[0] + offset_x, p2[1] + offset_y
    L.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{color}" stroke-width="1" stroke-dasharray="3,3"/>')
    L.append(f'<line x1="{p2[0]:.1f}" y1="{p2[1]:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="1" stroke-dasharray="3,3"/>')
    L.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="1.6" marker-start="url(#arrowStart)" marker-end="url(#arrowEnd)"/>')
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    L.append(f'<rect x="{mx-42:.1f}" y="{my-10:.1f}" width="84" height="20" rx="4" fill="#0B111A" stroke="{color}" stroke-width="0.9"/>')
    L.append(f'<text x="{mx:.1f}" y="{my+4:.1f}" text-anchor="middle" fill="{color}" font-family="DejaVu Sans Mono" font-size="11.5" font-weight="bold">{esc(label)}</text>')


def build_sheet_05():
    L = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_SHEET}" height="{H_SHEET}" viewBox="0 0 {W_SHEET} {H_SHEET}">',
        '<defs>',
        '  <pattern id="minorGrid" width="24" height="24" patternUnits="userSpaceOnUse">',
        f'    <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{COLORS["grid"]}" stroke-width="0.7"/>',
        '  </pattern>',
        '  <pattern id="majorGrid" width="120" height="120" patternUnits="userSpaceOnUse">',
        '    <rect width="120" height="120" fill="url(#minorGrid)"/>',
        f'    <path d="M 120 0 L 0 0 0 120" fill="none" stroke="{COLORS["grid_major"]}" stroke-width="1.2"/>',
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
        # Title block
        f'<rect x="24" y="{H_SHEET-124}" width="{W_SHEET-48}" height="100" fill="#0B1320" stroke="{COLORS["border"]}" stroke-width="2"/>',
        f'<line x1="440" y1="{H_SHEET-124}" x2="440" y2="{H_SHEET-24}" stroke="{COLORS["border"]}" stroke-width="1.5"/>',
        f'<line x1="1270" y1="{H_SHEET-124}" x2="1270" y2="{H_SHEET-24}" stroke="{COLORS["border"]}" stroke-width="1.5"/>',
        f'<line x1="1620" y1="{H_SHEET-124}" x2="1620" y2="{H_SHEET-24}" stroke="{COLORS["border"]}" stroke-width="1.5"/>',
        f'<text x="44" y="{H_SHEET-88}" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="14" font-weight="bold">SUSTLABS × TECHFEST IIT BOMBAY 2026-27</text>',
        f'<text x="44" y="{H_SHEET-58}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="22" font-weight="bold">OHM·CORE DB-36</text>',
        f'<text x="44" y="{H_SHEET-36}" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="12.5">3-Phase 415V Smart Distribution Board (36-Ch)</text>',
        f'<text x="462" y="{H_SHEET-88}" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="13" font-weight="bold">DRAWING TITLE</text>',
        f'<text x="462" y="{H_SHEET-58}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="17" font-weight="bold">2D ISOMETRIC CAD VIEWS: ENCLOSURE, VERTICAL STACK &amp; EXPLODED ASSEMBLY</text>',
        f'<text x="462" y="{H_SHEET-36}" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="12">True 30° Isometric Projection | Overall Dimensions | Stepped Stack Seams &amp; Front-Service Access</text>',
        f'<text x="1290" y="{H_SHEET-88}" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="12.5" font-weight="bold">UNITS / PROJECTION</text>',
        f'<text x="1290" y="{H_SHEET-58}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="15" font-weight="bold">MILLIMETERS (mm) | 30° ISO</text>',
        f'<text x="1290" y="{H_SHEET-36}" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="12">Scale: 1:10 / 1:14 | Rev: 3.1 Concept review</text>',
        f'<text x="1644" y="{H_SHEET-88}" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="12.5" font-weight="bold">SHEET NO.</text>',
        f'<text x="1644" y="{H_SHEET-46}" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="32" font-weight="bold">05</text>',
        f'<text x="1760" y="{H_SHEET-48}" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="14">OF 05</text>',
    ]

    # -------------------------------------------------------------------------
    # VIEW A (Left): Standalone Smart DB Closed Isometric (480 x 860 x 145 mm)
    # -------------------------------------------------------------------------
    L.append(f'<text x="64" y="64" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">VIEW A — STANDALONE SMART DB (30° ISOMETRIC)</text>')
    ox1, oy1, sc1 = 235, 640, 0.48
    # Bezel body (depth 145)
    draw_iso_box(L, 0, 0, 0, 480, 860, 130, ox1, oy1, sc1, "#334155", "#1E293B", "#475569", "#94A3B8", 1.8)
    # Door leaf (14mm thick at front z=130..145)
    draw_iso_box(L, 10, 10, 130, 460, 840, 15, ox1, oy1, sc1, "#E7E2D8", "#C8C1B4", "#F3EFE6", "#334155", 1.5)
    # Ambient vertical light strip on right edge of door
    p_lt = [iso_proj(456, 30, 146, ox1, oy1, sc1), iso_proj(466, 30, 146, ox1, oy1, sc1),
            iso_proj(466, 830, 146, ox1, oy1, sc1), iso_proj(456, 830, 146, ox1, oy1, sc1)]
    L.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x,y in p_lt)}" fill="#10B981"/>')
    # Circular Ora-Link dial projected as tilted ellipse on front face
    dcx, dcy = iso_proj(240, 450, 146, ox1, oy1, sc1)
    L.append(f'<ellipse cx="{dcx:.1f}" cy="{dcy:.1f}" rx="18" ry="20" transform="rotate(-18 {dcx:.1f} {dcy:.1f})" fill="#0B111A" stroke="#10B981" stroke-width="2.5"/>')

    # Dimensions on View A
    iso_dim_line(L, iso_proj(0, 0, 145, ox1, oy1, sc1), iso_proj(480, 0, 145, ox1, oy1, sc1), "480 mm (W)", -16, 46, COLORS["dim"])
    iso_dim_line(L, iso_proj(0, 0, 0, ox1, oy1, sc1), iso_proj(0, 0, 145, ox1, oy1, sc1), "145 mm (D)", -76, -34, COLORS["warn"])
    iso_dim_line(L, iso_proj(480, 0, 0, ox1, oy1, sc1), iso_proj(480, 860, 0, ox1, oy1, sc1), "860 mm (H)", 66, 0, COLORS["accent"])

    L.append(f'<text x="64" y="832" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="12" font-weight="bold">• Concealed left hinge (110° swing)</text>')
    L.append(f'<text x="64" y="854" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="12" font-weight="bold">• Flush magnetic detent push-latch</text>')
    L.append(f'<text x="64" y="876" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="12" font-weight="bold">• Semi-flush trim reduces projection to 38 mm</text>')

    # -------------------------------------------------------------------------
    # VIEW B (Center): Vertical Monolith Stack Isometric (DB + Inverter + Battery)
    # -------------------------------------------------------------------------
    L.append(f'<text x="640" y="64" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">VIEW B — VERTICAL MONOLITH STACK (30° ISOMETRIC)</text>')
    ox2, oy2, sc2 = 795, 768, 0.31
    # Rear continuous stepped spine (z = 0..38)
    draw_iso_box(L, -10, 170, 0, 500, 1870, 38, ox2, oy2, sc2, "#1E293B", "#0F172A", "#334155", "#64748B", 1.4)
    # Battery (y=180..680, z=38..190)
    draw_iso_box(L, 0, 180, 38, 480, 500, 152, ox2, oy2, sc2, "#E7E2D8", "#B8B0A0", "#F3EFE6", "#334155", 1.5)
    # Inverter (y=700..1140, z=38..175)
    draw_iso_box(L, 0, 700, 38, 480, 440, 137, ox2, oy2, sc2, "#E7E2D8", "#C2B9A8", "#F3EFE6", "#334155", 1.5)
    # Smart DB (y=1160..2020, z=38..145)
    draw_iso_box(L, 0, 1160, 38, 480, 860, 107, ox2, oy2, sc2, "#E7E2D8", "#CBC3B4", "#F3EFE6", "#334155", 1.5)

    # Lightbar & dials on stack
    dcx2, dcy2 = iso_proj(240, 1580, 146, ox2, oy2, sc2)
    L.append(f'<ellipse cx="{dcx2:.1f}" cy="{dcy2:.1f}" rx="12" ry="13.5" fill="#0B111A" stroke="#10B981" stroke-width="2"/>')
    dcx3, dcy3 = iso_proj(240, 920, 176, ox2, oy2, sc2)
    L.append(f'<ellipse cx="{dcx3:.1f}" cy="{dcy3:.1f}" rx="10" ry="11.5" fill="#0B111A" stroke="#F59E0B" stroke-width="2"/>')

    iso_dim_line(L, iso_proj(480, 180, 0, ox2, oy2, sc2), iso_proj(480, 2020, 0, ox2, oy2, sc2), "1840 STACK", 64, 0, COLORS["accent"])
    iso_dim_line(L, iso_proj(0, 180, 190, ox2, oy2, sc2), iso_proj(480, 180, 190, ox2, oy2, sc2), "480 DATUM", -14, 40, COLORS["dim"])
    iso_dim_line(L, iso_proj(0, 180, 0, ox2, oy2, sc2), iso_proj(0, 180, 190, ox2, oy2, sc2), "190 mm", -85, -35, COLORS["warn"])
    iso_dim_line(L, iso_proj(0, 2020, 0, ox2, oy2, sc2), iso_proj(0, 2020, 145, ox2, oy2, sc2), "145 mm", -78, -32, COLORS["dim"])

    L.append(f'<text x="620" y="912" fill="{COLORS["muted"]}" font-family="DejaVu Sans" font-size="12">180 mm floor clearance · 20 mm thermal gaps · 3-ch rear spine</text>')

    # -------------------------------------------------------------------------
    # VIEW C (Right): Exploded Internal 30° Isometric Assembly
    # -------------------------------------------------------------------------
    L.append(f'<text x="1150" y="64" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="15.5" font-weight="bold">VIEW C — EXPLODED INTERNAL ASSEMBLY (30° ISOMETRIC)</text>')
    ox3, oy3, sc3 = 1490, 560, 0.36
    layers = [
        ("1. Rear Steel Box", -360, "#1E293B", "#0F172A", "#334155", 40, 0.95),
        ("2. 3× 46,080mm² PCBs", -160, "#065F46", "#064E3B", "#10B981", 22, 0.95),
        ("3. 2mm Dielectric Shield", 20, "#D97706", "#B45309", "#F59E0B", 16, 0.55),
        ("4. DIN + 36 MCB/Relay + 41 CT", 220, "#CBD5E1", "#94A3B8", "#E2E8F0", 72, 0.95),
        ("5. IP2XC Dead-Front", 420, "#38BDF8", "#0284C7", "#7DD3FC", 16, 0.45),
        ("6. Alabaster Outer Door", 620, "#E7E2D8", "#C8C1B4", "#F3EFE6", 20, 0.95),
    ]
    for idx, (lbl, z_off, cf, cs, ct, thick, op) in enumerate(layers):
        if idx == 1:
            # Draw 3 distinct stacked 240x192mm PCBs!
            for py_pcb in [60, 300, 540]:
                draw_iso_box(L, 120, py_pcb, z_off, 240, 192, thick, ox3, oy3, sc3, cf, cs, ct, "#10B981", 1.5, op)
        else:
            draw_iso_box(L, 0, 0, z_off, 480, 860, thick, ox3, oy3, sc3, cf, cs, ct, "#64748B", 1.3, op)

    # Layer callouts cleanly down right/bottom
    L.append(f'<rect x="1150" y="725" width="705" height="202" rx="8" fill="#0D1626" stroke="#334155" stroke-width="1.5"/>')
    L.append(f'<text x="1172" y="754" fill="{COLORS["dim"]}" font-family="DejaVu Sans" font-size="14" font-weight="bold">EXPLODED LAYER ORDER &amp; FRONT-SERVICE ACCESSIBILITY</text>')
    exp_notes = [
        ("Layer 1–2 (Rear SELV):", "1.5 mm CRCA Steel Box → 14 mm Standoffs → 3 × 240×192 mm (46,080 mm²) PCBs."),
        ("Layer 3–4 (Power Core):", "2 mm UL94 V-0 Shield → 35 mm DIN Chassis holding 1×3P MCB, 36×1P MCBs, 36×Relays & 41 CTs."),
        ("Layer 5–6 (User Safety):", "Proposed shroud; 23 mm nominal cavity; 110° door swing requires physical fit verification."),
        ("35° Hinged Tray:", "Phase DIN trays tilt forward 35° on captive pivots to service rear PCBs from the front only."),
    ]
    for i, (k, v) in enumerate(exp_notes):
        yy = 784 + i * 34
        L.append(f'<text x="1172" y="{yy}" fill="{COLORS["accent"]}" font-family="DejaVu Sans" font-size="12" font-weight="bold">{esc(k)}</text>')
        L.append(f'<text x="1348" y="{yy}" fill="{COLORS["ink"]}" font-family="DejaVu Sans" font-size="10.5">{esc(v)}</text>')

    L.append('</svg>')
    svg_str = "\n".join(L)
    svg_path = os.path.join(OUT_CAD, "Sheet_05_Isometric_CAD_and_Maintenance_Access.svg")
    png_path = os.path.join(OUT_CAD, "Sheet_05_Isometric_CAD_and_Maintenance_Access.png")
    with open(svg_path, "w") as f:
        f.write(svg_str)
    cairosvg.svg2png(bytestring=svg_str.encode(), write_to=png_path, output_width=2400, output_height=1348)
    print(f"Generated {svg_path} & {png_path}")


def preview_stls():
    # Load our 3 binary STL files and render a 3-panel verification sheet for visual inspection; topology is checked separately.
    fig = plt.figure(figsize=(15, 5), facecolor="#0B111A")
    stls = [
        ("12ch_ct_monoblock_housing.stl", "12-CT Carrier (236×26×24 mm overall)", "#38BDF8"),
        ("pcb_46080mm2_carrier_tray.stl", "46,080 mm² PCB Tray (240×192 mm)", "#10B981"),
        ("flush_bezel_latch_handle.stl", "Visual Handle (90×32×14 mm)", "#F59E0B"),
    ]
    for idx, (fname, title, col) in enumerate(stls, 1):
        path = os.path.join(OUT_FAB, fname)
        with open(path, "rb") as f:
            f.read(80)
            count = struct.unpack("<I", f.read(4))[0]
            polys = []
            xs, ys, zs = [], [], []
            for _ in range(count):
                data = struct.unpack("<12fH", f.read(50))
                p1, p2, p3 = data[3:6], data[6:9], data[9:12]
                polys.append([p1, p2, p3])
                for p in (p1, p2, p3):
                    xs.append(p[0]); ys.append(p[1]); zs.append(p[2])
        ax = fig.add_subplot(1, 3, idx, projection="3d", facecolor="#0F1724")
        mesh = Poly3DCollection(polys, alpha=0.85, facecolor=col, edgecolor="#0F172A", linewidth=0.25)
        ax.add_collection3d(mesh)
        max_range = max(max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs)) / 2.0
        mx, my, mz = (max(xs)+min(xs))/2, (max(ys)+min(ys))/2, (max(zs)+min(zs))/2
        ax.set_xlim(mx - max_range, mx + max_range)
        ax.set_ylim(my - max_range, my + max_range)
        ax.set_zlim(mz - max_range, mz + max_range)
        ax.set_title(f"{title}\n({count} tris)", color="#F1F5F9", fontsize=11, fontweight="bold")
        ax.tick_params(colors="#64748B", labelsize=7)
        ax.xaxis.pane.fill = False; ax.yaxis.pane.fill = False; ax.zaxis.pane.fill = False
    plt.tight_layout()
    out_p = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "deliverables/fabrication_kit/STL_Mesh_Verification_Preview.png")
    plt.savefig(out_p, dpi=180, facecolor="#0B111A", bbox_inches="tight", pad_inches=0.25)
    print("Saved STL mesh preview:", out_p)


if __name__ == "__main__":
    build_sheet_05()
    preview_stls()
