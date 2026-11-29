import os
import math
import cairosvg

from pathlib import Path
OUT = str(Path(__file__).resolve().parents[1] / "deliverables/deck_assets")
os.makedirs(OUT, exist_ok=True)


def make_monoblock_diagram():
    # 1400 x 860 diagram showing 1-to-1 vertical drop + 12-CT Monoblock + 240x192mm PCB
    L = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="860" viewBox="0 0 1400 860">',
        '<rect width="1400" height="860" rx="14" fill="#0B1220" stroke="#1E293B" stroke-width="2"/>',
        '<text x="40" y="52" fill="#10B981" font-family="DejaVu Sans" font-size="22" font-weight="bold">PHASE MODULE HARDWARE ARCHITECTURE: ZERO-SPAGHETTI 1:1 STACK</text>',
        '<text x="40" y="78" fill="#94A3B8" font-family="DejaVu Sans" font-size="14">Each Phase Tier (R / Y / B) integrates 12 MCBs + 12 Relays + 1×12-CT Monoblock + 1×46,080 mm² Rear PCB</text>',

        # Left side: Front 1:1 channel stack (x=60..660)
        '<rect x="50" y="110" width="600" height="700" rx="10" fill="#0F172A" stroke="#334155" stroke-width="2"/>',
        '<text x="74" y="142" fill="#38BDF8" font-family="DejaVu Sans" font-size="16" font-weight="bold">FRONT LV POWER PLANE (230V AC, 216 mm MODULE WIDTH)</text>',

        # Insulated Copper Comb Busbar
        '<rect x="110" y="166" width="480" height="24" rx="4" fill="#D97706" stroke="#FBBF24" stroke-width="1.5"/>',
        '<text x="350" y="183" text-anchor="middle" fill="#0F172A" font-family="DejaVu Sans" font-size="12" font-weight="bold">100A INSULATED PHASE COMB BUSBAR</text>',
    ]
    # 12 MCBs
    for i in range(12):
        x = 114 + i * 39
        L.append(f'<line x1="{x+16}" y1="190" x2="{x+16}" y2="210" stroke="#FBBF24" stroke-width="3"/>')
        L.append(f'<rect x="{x}" y="210" width="33" height="126" rx="3" fill="#E2E8F0" stroke="#0F172A" stroke-width="1.5"/>')
        L.append(f'<rect x="{x+6}" y="264" width="21" height="22" fill="#EF4444"/>')
        L.append(f'<text x="{x+16.5}" y="325" text-anchor="middle" fill="#0F172A" font-family="DejaVu Sans" font-size="10" font-weight="bold">M{i+1:02d}</text>')
        # Straight vertical jumper
        L.append(f'<line x1="{x+16.5}" y1="336" x2="{x+16.5}" y2="372" stroke="#EF4444" stroke-width="3.5"/>')
        # 12 Latching Relays
        L.append(f'<rect x="{x}" y="372" width="33" height="118" rx="3" fill="#CBD5E1" stroke="#0F172A" stroke-width="1.5"/>')
        L.append(f'<circle cx="{x+16.5}" cy="404" r="4.5" fill="#10B981"/>')
        L.append(f'<text x="{x+16.5}" y="476" text-anchor="middle" fill="#0F172A" font-family="DejaVu Sans" font-size="10" font-weight="bold">R{i+1:02d}</text>')
        # Output wire passing through 12-CT Monoblock
        L.append(f'<line x1="{x+16.5}" y1="490" x2="{x+16.5}" y2="620" stroke="#EF4444" stroke-width="3"/>')

    # 12-CT Monoblock Housing
    L.append('<rect x="102" y="528" width="496" height="62" rx="6" fill="#020617" stroke="#10B981" stroke-width="2.5"/>')
    for i in range(12):
        cx = 130.5 + i * 39
        L.append(f'<circle cx="{cx}" cy="559" r="11" fill="#1E293B" stroke="#38BDF8" stroke-width="2"/>')
        L.append(f'<circle cx="{cx}" cy="559" r="5" fill="#0F172A"/>')
    L.append('<rect x="102" y="597" width="496" height="22" rx="4" fill="#0F172A"/><text x="350" y="613" text-anchor="middle" fill="#10B981" font-family="DejaVu Sans" font-size="12.5" font-weight="bold">CUSTOM 12-CT MONOBLOCK (224 mm BODY / 236 mm WITH TABS · 18 mm PITCH)</text>')

    # Spring cage terminals
    L.append('<rect x="110" y="636" width="480" height="44" rx="4" fill="#1E293B" stroke="#64748B" stroke-width="1.5"/>')
    L.append('<text x="350" y="663" text-anchor="middle" fill="#E2E8F0" font-family="DejaVu Sans" font-size="13" font-weight="bold">12 × PUSH-IN SPRING-CAGE FIELD TERMINALS → LOADS</text>')

    # Benefits summary inside left panel
    L.append('<rect x="74" y="704" width="552" height="82" rx="6" fill="#062822" stroke="#10B981" stroke-width="1.2"/>')
    L.append('<text x="92" y="730" fill="#10B981" font-family="DejaVu Sans" font-size="13.5" font-weight="bold">WHY THE 12-CT MONOBLOCK WINS PRODUCTION:</text>')
    L.append('<text x="92" y="752" fill="#E2E8F0" font-family="DejaVu Sans" font-size="11">• Eliminates 24 loose CT leads/phase (72 total) → 1 blind-mate ribbon header</text>')
    L.append('<text x="92" y="772" fill="#E2E8F0" font-family="DejaVu Sans" font-size="11">• Assembly-time benefit and CT accuracy require measurement; neither is guaranteed</text>')

    # Right side: Segregated Rear PCB (240 × 192 mm = 46,080 mm²)
    L.append('<rect x="690" y="110" width="660" height="700" rx="10" fill="#0F172A" stroke="#334155" stroke-width="2"/>')
    L.append('<text x="716" y="142" fill="#F59E0B" font-family="DejaVu Sans" font-size="16" font-weight="bold">REAR SELV PLANE: 240 × 192 mm PCB (46,080 mm² EXACT)</text>')
    L.append('<text x="716" y="164" fill="#94A3B8" font-family="DejaVu Sans" font-size="12.5">Mounted behind 2 mm UL94 V-0 barrier + 14 mm standoff gap (isolation target; untested)</text>')

    # PCB Board Graphic (scale 2.35x -> 564 x 451)
    bx, by, bw, bh = 738, 196, 564, 451
    L.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="#064E3B" stroke="#10B981" stroke-width="3"/>')
    # Mounting holes
    for hx in [bx+18, bx+bw/2, bx+bw-18]:
        for hy in [by+18, by+bh-18]:
            L.append(f'<circle cx="{hx}" cy="{hy}" r="7" fill="#0F172A" stroke="#FBBF24" stroke-width="2"/>')

    # PCB Subsystems
    L.append(f'<rect x="{bx+42}" y="{by+48}" width="210" height="120" rx="6" fill="#0F172A" stroke="#38BDF8" stroke-width="2"/>')
    L.append(f'<text x="{bx+147}" y="{by+92}" text-anchor="middle" fill="#38BDF8" font-family="DejaVu Sans" font-size="15" font-weight="bold">12-CH 24-BIT AFE</text>')
    L.append(f'<text x="{bx+147}" y="{by+116}" text-anchor="middle" fill="#CBD5E1" font-family="DejaVu Sans" font-size="12">Simultaneous 8 kHz Sampling</text>')
    L.append(f'<text x="{bx+147}" y="{by+136}" text-anchor="middle" fill="#94A3B8" font-family="DejaVu Sans" font-size="11">Direct Header from 12-CT Bar</text>')

    L.append(f'<rect x="{bx+290}" y="{by+48}" width="232" height="120" rx="6" fill="#0F172A" stroke="#10B981" stroke-width="2"/>')
    L.append(f'<text x="{bx+406}" y="{by+92}" text-anchor="middle" fill="#10B981" font-family="DejaVu Sans" font-size="15" font-weight="bold">EDGE DSP CORE</text>')
    L.append(f'<text x="{bx+406}" y="{by+116}" text-anchor="middle" fill="#CBD5E1" font-family="DejaVu Sans" font-size="12">ARM Cortex-M7 + FPU</text>')
    L.append(f'<text x="{bx+406}" y="{by+136}" text-anchor="middle" fill="#94A3B8" font-family="DejaVu Sans" font-size="11">Arc-Fault FFT + NILM Edge</text>')

    L.append(f'<rect x="{bx+42}" y="{by+206}" width="480" height="106" rx="6" fill="#0F172A" stroke="#F59E0B" stroke-width="2"/>')
    L.append(f'<text x="{bx+282}" y="{by+248}" text-anchor="middle" fill="#F59E0B" font-family="DejaVu Sans" font-size="15" font-weight="bold">12 × BISTABLE H-BRIDGE RELAY DRIVERS</text>')
    L.append(f'<text x="{bx+282}" y="{by+272}" text-anchor="middle" fill="#CBD5E1" font-family="DejaVu Sans" font-size="12">Capacitor-buffered 12V 5 ms Pulse Drive | Zero Continuous Coil Current</text>')
    L.append(f'<text x="{bx+282}" y="{by+292}" text-anchor="middle" fill="#94A3B8" font-family="DejaVu Sans" font-size="11">Relay State Optical Readback + Manual Override Sense</text>')

    L.append(f'<rect x="{bx+42}" y="{by+338}" width="230" height="82" rx="6" fill="#0F172A" stroke="#A78BFA" stroke-width="2"/>')
    L.append(f'<text x="{bx+157}" y="{by+374}" text-anchor="middle" fill="#A78BFA" font-family="DejaVu Sans" font-size="13.5" font-weight="bold">4 kVrms OPTO-ISOLATED</text>')
    L.append(f'<text x="{bx+157}" y="{by+396}" text-anchor="middle" fill="#CBD5E1" font-family="DejaVu Sans" font-size="12">RS-485 Daisy-Chain Bus</text>')

    L.append(f'<rect x="{bx+292}" y="{by+338}" width="230" height="82" rx="6" fill="#0F172A" stroke="#F43F5E" stroke-width="2"/>')
    L.append(f'<text x="{bx+407}" y="{by+374}" text-anchor="middle" fill="#F43F5E" font-family="DejaVu Sans" font-size="13.5" font-weight="bold">NTC THERMAL + VOLTAGE</text>')
    L.append(f'<text x="{bx+407}" y="{by+396}" text-anchor="middle" fill="#CBD5E1" font-family="DejaVu Sans" font-size="12">Phase V-Sense Divider (IEC)</text>')

    # Exact Dimension Callouts below/beside PCB
    L.append(f'<text x="{bx+bw/2}" y="{by+bh+30}" text-anchor="middle" fill="#38BDF8" font-family="DejaVu Sans Mono" font-size="15" font-weight="bold">WIDTH = 240.0 mm × HEIGHT = 192.0 mm = 46,080.0 sq. mm</text>')
    L.append(f'<text x="{bx+bw/2}" y="{by+bh+56}" text-anchor="middle" fill="#94A3B8" font-family="DejaVu Sans" font-size="13">Exact 1:1 Module Pitch Match (216 mm 12-way DIN width + 12 mm L/R mounting margins)</text>')
    L.append('</svg>')

    svg_s = "\n".join(L)
    cairosvg.svg2png(bytestring=svg_s.encode(), write_to=os.path.join(OUT, "monoblock_pcb_exploded.png"), output_width=1800, output_height=1105)


def make_arc_waveform_diagram():
    # 1400 x 620 crisp technical chart of Series Arc Detection & <12ms Isolation
    L = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="620" viewBox="0 0 1400 620">',
        '<rect width="1400" height="620" rx="14" fill="#0B1220" stroke="#1E293B" stroke-width="2"/>',
        '<text x="40" y="48" fill="#10B981" font-family="DejaVu Sans" font-size="21" font-weight="bold">OHM OS EDGE INTELLIGENCE: SCRIPTED ARC SCENARIO &amp; VIRTUAL RELAY LOCKOUT</text>',
        '<text x="40" y="74" fill="#94A3B8" font-family="DejaVu Sans" font-size="14">Illustrative sequence only. No sampled waveform, detector accuracy, fire prediction or relay timing was measured.</text>',
        '<rect x="44" y="100" width="1312" height="340" rx="8" fill="#070C14" stroke="#334155" stroke-width="1.5"/>',
    ]
    # Axis & zones
    L.append('<rect x="46" y="102" width="380" height="336" fill="rgba(16,185,129,0.06)"/>')
    L.append('<rect x="426" y="102" width="440" height="336" fill="rgba(245,158,11,0.09)"/>')
    L.append('<rect x="866" y="102" width="488" height="336" fill="rgba(56,189,248,0.06)"/>')
    L.append('<line x1="46" y1="270" x2="1354" y2="270" stroke="#1E293B" stroke-width="1.5"/>')
    L.append('<line x1="426" y1="102" x2="426" y2="438" stroke="#F59E0B" stroke-width="2" stroke-dasharray="6,4"/>')
    L.append('<line x1="866" y1="102" x2="866" y2="438" stroke="#10B981" stroke-width="2.5"/>')

    # Waveform polyline
    pts = []
    for px in range(50, 1350, 2):
        t = (px - 50) / 1300.0
        omega = t * 14 * math.pi
        if px < 426:
            y_val = math.sin(omega) * 95
        elif px < 866:
            # Series arc flat-shoulder + 8kHz high freq hash
            s = math.sin(omega)
            shoulder = 0 if abs(s) < 0.25 else s
            hf = math.sin(omega * 19) * 28 if abs(s) >= 0.25 else 0
            y_val = shoulder * 92 + hf
        else:
            # Isolated! Flat zero current within 11.4 ms!
            decay = max(0.0, 1.0 - (px - 866) / 36.0)
            y_val = math.sin(omega) * 85 * decay
        pts.append(f"{px},{270 - y_val:.1f}")
    L.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#38BDF8" stroke-width="2.8"/>')

    L.append('<text x="235" y="136" text-anchor="middle" fill="#10B981" font-family="DejaVu Sans" font-size="14" font-weight="bold">1. HEALTHY 50 Hz SINE (Y04)</text>')
    L.append('<text x="646" y="136" text-anchor="middle" fill="#F59E0B" font-family="DejaVu Sans" font-size="14" font-weight="bold">2. INJECTED ARC-LIKE FIXTURE</text>')
    L.append('<text x="1110" y="136" text-anchor="middle" fill="#38BDF8" font-family="DejaVu Sans" font-size="14" font-weight="bold">3. VIRTUAL RELAY LATCHED OPEN</text>')

    # 4 Step boxes at bottom
    steps = [
        ("01 · SENSING CONCEPT", "Proposed 8 kS/s input needs filtering; Nyquist limit is below 4 kHz.", "#38BDF8"),
        ("02 · UNDERSTAND", "No trained classifier or validated detection threshold is supplied in this demo.", "#F59E0B"),
        ("03 · VIRTUAL LOCKOUT", "Scenario logic latches Y04 open until an explicit demo reset.", "#10B981"),
        ("04 · EXPLAIN &amp; LOG", "Local explanatory event log with a downloadable JSON snapshot.", "#A78BFA"),
    ]
    for i, (t1, t2, col) in enumerate(steps):
        bx = 44 + i * 332
        L.append(f'<rect x="{bx}" y="462" width="316" height="128" rx="8" fill="#0F172A" stroke="{col}" stroke-width="1.8"/>')
        L.append(f'<text x="{bx+18}" y="494" fill="{col}" font-family="DejaVu Sans" font-size="15" font-weight="bold">{t1}</text>')
        # wrap roughly 2 lines
        words = t2.split()
        mid = len(words) // 2 + 1
        L.append(f'<text x="{bx+18}" y="526" fill="#E2E8F0" font-family="DejaVu Sans" font-size="12.5">{" ".join(words[:mid])}</text>')
        L.append(f'<text x="{bx+18}" y="548" fill="#E2E8F0" font-family="DejaVu Sans" font-size="12.5">{" ".join(words[mid:])}</text>')

    L.append('</svg>')
    svg_s = "\n".join(L)
    cairosvg.svg2png(bytestring=svg_s.encode(), write_to=os.path.join(OUT, "ohm_os_arc_waveform.png"), output_width=1800, output_height=797)


if __name__ == "__main__":
    make_monoblock_diagram()
    make_arc_waveform_diagram()
    print("Deck diagrams generated cleanly.")
