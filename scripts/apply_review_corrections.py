"""Apply factual corrections to the existing drawings and slide package in place.

Preserves slide objects, layout, order, notes and styles. The original source
archive is never modified. This is a targeted XML/media patch, not a deck rebuild.
"""
from pathlib import Path
import hashlib
import html
import importlib.util
import shutil
import zipfile
import xml.etree.ElementTree as ET
import cairosvg

ROOT = Path(__file__).resolve().parents[1]

REPLACEMENTS = {
    'HORIZONTAL SECTION A-A: DEPTH STACKUP & CREEPAGE / CLEARANCE ZONES (145 mm TOTAL)': 'CONCEPT SECTION A-A: NOMINAL ZONES; COMPLETE DEPTH STACK-UP REQUIRED',
    '145 mm TOTAL ENCLOSURE DEPTH': '145 mm PROPOSED OUTSIDE DEPTH',
    'Rev: 3.0 Prod': 'Rev: 3.1 Concept review',
    '4 kVrms Opto-Isolated RS485 Bus': 'Isolated RS485 target; untested',
    '8 kHz ARC DSP': 'Proposed DSP',
    '595 mm SWING': '625 mm SWING',
    '11 mm GAP': '11 mm NOM.',
    'EPDM Compression Gasket (IP42 / Opt. IP54)': 'EPDM Gasket (IP targets; untested)',
    '11 mm Toggle Air Margin + IP2XC Shroud': '11 mm Nominal Gap; IP2XC Target',
    'Continuous perimeter dust & splash barrier': 'Proposed perimeter seal; ingress tests required',
    '51.2V Battery + PV (16 mm²)': 'Separate battery / PV ducts; size TBD',
    '3P 415V Grid + Backup (10 mm²)': 'Grid / backup interlock; size TBD',
    'Concealed neoprene pass-through boots maintain IP42 ingress integrity across all transitions.': 'Proposed sealed pass-throughs; ingress performance requires testing of the complete assembly.',
    'Blind-mate Anderson DC + Harting AC + M12 RS485 umbilical links allow <15 min inverter swap.': 'Connectors and service sequence remain to be selected; isolate all energy sources before service.',
    'Inverter lateral aluminum louvers expel heat away from Smart DB underside via 20 mm convective gap.': '20 mm visual gap is provisional; thermal spacing must follow the selected inverter and battery.',
    'AUTONOMOUS BACKUP ORCHESTRATION (OUTAGE RUNTIME EXTENSION)': 'ILLUSTRATIVE ENERGY MODEL (92% SOC, 15% RESERVE, 92% EFF., 35W IDLE)',
    'Conventional All-or-Nothing DB': 'Illustrative heavy load (not fixture)',
    'Ohm·Core Smart DB (Auto-Shed Tier 1)': 'Demo fixture after shedding (2.046 kW)',
    'Ohm·Core Smart DB (Night Essential)': 'Illustrative low load (not fixture)',
    '2.4 hrs': '1.71 hrs',
    '7.8 hrs': '3.49 hrs',
    '14.8 hrs': '10.19 hrs',
    '4.2 kW avg load — Battery depleted in 2.4 hrs': '4.2 kW AC load; no solar; calculated only',
    'Sheds EV + Geysers + HVAC via latching relays → 1.3 kW': '12 initially closed sheddable circuits open; no solar',
    'Preserves Fridge, Wi-Fi, Lighting, Medical → 0.68 kW (6.1× Runtime!)': '0.68 kW hypothetical load; not a measured runtime',
    'EXACT HARDWARE COMPLIANCE MATRIX': 'COMPONENT ACCOUNTING (CONCEPT)',
    '1. 12-Way TPN Terminology:': '1. Brief Quantity Conflict:',
    "PS '12 on each phase' = 36 SP MCBs (12-way TPN standard). Chassis also fits 4 MCBs/ph (3:1 relay fan-out).": '36 channels imply 36 MCBs; table says 12. Organizer clarification remains open; no alternate topology assumed.',
    '4. Door Closure Verified:': '4. Nominal Door Closure:',
    'MCB toggle tip max protrusion = 12 mm; clear door inner cavity = 23 mm → 11 mm safety air margin.': '12 mm assumed toggle projection within 23 mm cavity; confirm 11 mm gap on a tolerance-aware physical build.',
    '2-piece quarter-turn IP2XC shroud exposes toggles; phase DIN trays hinge forward 35° for blind-mate PCB servicing.': 'Proposed removable shroud and hinged DIN trays; service only after isolation and proving dead.',
    'Bistable latching relays consume 0 W steady-state (5 ms coil pulse). Total standby electronics loss < 4.8 W.': 'Bistable coils need no hold power; contact, driver, MCB and busbar losses still require measurement.',
    'IEC 61439-3 / IS 8623 | IEC 60664-1 Insulation Coordination | IP42 Closed / IP2XC Dead-Front | 4 kVrms Isolation': 'IEC 61439-3 / IEC 60664-1 review targets | IP42 / IP2XC proposed | No certification claimed',
    'ELECTRICAL SAFETY, GALVANIC SEPARATION, CLEARANCES & IP COMPLIANCE': 'ELECTRICAL SAFETY, SEPARATION, CLEARANCES & IP TARGETS',
    '4 kVrms galvanic separation (IEC 60664-1)': 'Isolation target; full path assessment required',
    'IP2XC Finger-Safe Polycarbonate Dead-Front': 'Proposed IP2XC Polycarbonate Dead-Front',
    'Tool-less quarter-turn captive nylon latches': 'Captive fixings; verify access protection',
    'EPDM Seal: IP42 Indoor / Opt. IP54 Balcony': 'EPDM Seal: Indoor IP Targets, Untested',
    'ELECTRICAL SAFETY, IP RATING & STANDARD COMPLIANCE MATRIX': 'ELECTRICAL SAFETY & STANDARDS VERIFICATION MATRIX',
    'IEC 61439-3 / IS 8623-3': 'IEC 61439-1 / IEC 61439-3',
    'IP42 Closed Door (drip + 1mm); IP2XC Dead-Front; IK08; Opt. IP54': 'IP42 / IP2XC / IK08 proposed; physical tests required; no outdoor rating claimed',
    'Air ≥ 6.0 mm (design 10 mm); Creepage ≥ 8.0 mm; Hi-Pot 2.5 / 4.0 kV': 'Proposed 10 mm air / 8 mm creepage; verify insulation conditions and test voltages',
    'IEC 62020 / UL 1699': 'IEC 62020-1 / IEC 62606',
    'Leakage & Arc Pre-Fire': 'Residual Monitor / Arc Concept',
    '1× CBCT (15–300 mA) + 8 kHz Arc-Fault DSP → <12 ms Latching Trip': 'CBCT monitoring cannot locate a channel; independent RCD/RCBO protection required',
    'Assumes indoor conditioned residential foyer/corridor (IEC 60529 IP42 closed / IP2XC internal). Utility/balcony deployment upgrades perimeter EPDM gasket compression + breather membrane to IP54.': 'Indoor residential concept. IP42 / IP2XC are targets only; seals, probes and ingress tests remain open. Outdoor use needs a new assessment.',
    '36 channels @ 16–32A max each with 0.45 residential diversity factor (100A/phase cap). Bistable relays = 0 W coil hold. Total internal dissipation = 24.4 W → Verified ΔT = 24.6 K (< 35 K IEC 61439 limit).': 'Thermal result withdrawn: contact / MCB / busbar / PSU losses and diversity need validation. No universal 35 K limit or measured temperature rise is claimed.',
    '(1) 2.5 kV / 4.0 kV Dielectric Hi-Pot test; (2) 8-hr full-load thermal imaging at 45°C ambient; (3) 10 kA Icn prospective short-circuit test; (4) CT saturation calibration (0.5A–100A); (5) UL1699 arc trip latency.': 'Competent lab to select dielectric, impulse, thermal, IP, fault coordination and sensor tests. All remain planned, not completed.',
    'Designed for 36 SP MCBs (12 per phase per standard TPN DB nomenclature) with full mechanical compatibility for 12-submain MCB mode on the exact same 35 mm DIN rails.': '36 MCBs follow the 36-channel objective and 12-per-phase remark. Table Qty 12 is unresolved. Alternate protection arrangements require redesign.',
    'Tool-less Quarter-Turn IP2XC Shroud → 23 mm Cavity → 110° Concealed-Hinge Outer Door.': 'Proposed shroud; 23 mm nominal cavity; 110° door swing requires physical fit verification.',
    'CTI ≥ 600V': 'CTI ≥ 600 (target)',
}

SLIDE_REPLACEMENTS = {
    'Dimensioned Clearances, Thermal Rise Budget & Mandatory Lab Validation Plan': 'Safety Targets, Assumptions & Verification Plan',
    'Engineering Drawing Sheet 05: 30° Isometric Views, Overall Dimensions & Service Layers': 'Isometric CAD: Enclosure, Stack & Service Layers',
    '12-CT Monoblock Array & Exact 240×192 mm (46,080 mm²) Isolated Phase PCB': '12-CT Carrier & 240×192 mm Phase PCB',
    'Measure losses and hotspots at declared loads and ambient; compare with applicable component limits.': 'Measure loaded losses and hotspots; compare with applicable component temperature limits.',
    '<12 ms': 'Simulated', 'Pre-Fire Arc Isolation': 'Fault-Latch Demonstration',
    'IP42/2XC': 'IP targets', '4 kVrms SELV Isolation': 'Verification pending',
    'Autonomous Three-Phase Smart Distribution Board & Integrated Energy Monolith': 'Three-Phase Smart Distribution Board & Integrated Energy Concept',
    '36 Individual Latching Channels · 41 Precision CTs · 3×46,080 mm² Isolated PCBs · Integrated Hybrid Inverter & LiFePO4 Stack': '36 Proposed Channels · 41 CT Positions · 3×46,080 mm² PCB Footprints · Inverter & Battery Concept',
    'Conventional MCBs only trip AFTER sustained overload or dead short-circuit. Series arc faults (<16A) ignite fires inside walls without ever tripping a standard breaker.': 'Overcurrent protection may not detect every series arc. Arc detection needs a validated sensing and protective-device design.',
    'Traditional DBs split power clumsily or drain inverter batteries in <2.5 hrs on heavy loads instead of dynamically prioritizing life-critical circuits.': 'Fixed backup groups can include discretionary loads. Priority shedding can preserve essential circuits within the inverter rating.',
    'Industrial grey sheet-metal boxes force placement inside dark cupboards—eliminating glanceable status feedback and discouraging preventive interaction.': 'A visible status display can improve access to circuit information in a residential foyer.',
    '15+ detections: 8 kHz Series Arc, 15mA CBCT Leakage, Surge, Neutral Shift': 'Proposed sensing: current, residual current and isolated voltage inputs',
    'Dynamic 3-Tier Triage (Critical / Essential / Sheddable) → 6.1× Runtime': '3 priority tiers; calculated runtime with explicit reserve and loss assumptions',
    '110° concealed left-pivot swing sweeps 480 mm radius (595 mm total depth from wall) — clears standard ≥750 mm corridors.': '480 mm radius door sweep: allow up to 625 mm from wall. Verify clear passage and the full swept area at the chosen site.',
    'golden-adjacent': 'portrait',
    'CTI ≥ 600V tracking resistance between LV AC & SELV plane': 'CTI ≥ 600 target; verify material group and complete insulation paths',
    'Smart DB (860 H), 10 kW 3-Phase Hybrid Inverter (440 H), and 10.24 kWh LiFePO4 Battery (500 H) lock to one vertical plumb line (total height 2,020 mm AFF with 180 mm floor mop clearance).': 'Smart DB (860 H), proposed inverter (440 H) and battery (500 H) share a 480 mm width. Total stack height is 1,840 mm; top is 2,020 mm AFF.',
    '51.2V Battery & PV MPPT (16 mm²).': 'Separate battery / PV ducts; select conductors after inverter sizing.',
    'Concealed weather-tight seals at spine entry points maintain IP42 integrity.': 'Sealed spine entries are proposed; complete-assembly ingress tests remain open.',
    'Inverter lateral aluminum cooling fins exhaust sideways, preventing heat soak into Smart DB.': 'Visual 20 mm module gaps are provisional; use manufacturer thermal and service clearances.',
    'Engineering Drawing Sheet 02: Stepped Side Profile & 6.1× Outage Runtime Extension': 'Engineering Drawing Sheet 02: Stepped Profile & Calculated Backup Model',
    'Engineering Drawing Sheet 03: Complete CAD Layout & 100% PS Component Compliance': 'Engineering Drawing Sheet 03: Layout & Component Accounting',
    'Zero-Spaghetti Cabling, Front-Only Maintenance & Verified Mechanical Clearances': 'Cable Routing, Isolated Service Access & Nominal Clearances',
    'Eliminates 36 daisy-chained input jumper loops per phase.': 'One comb feeds each 12-channel phase row; validate its rating and terminals.',
    'Ample 4,050 mm² cross-section per side handles 36× 2.5/4/6 mm² outgoing circuits at <45% fill factor (IEC 61439 bend radius preserved).': 'Each duct has 2,025 mm² gross area; combined area 4,050 mm². Fill requires cable outer diameters, conductor count and bend-radius checks.',
    'Tool-less IP2XC smoked polycarbonate cover removes in 10 seconds to access terminations.': 'Proposed removable shroud. Isolate all energy sources and prove dead before accessing terminations.',
    'Loosening 2 captive screws tilts any phase DIN bank forward 35° to swap its 240×192 mm PCB via blind-mate ribbon connectors without removing mains.': 'Proposed 35° hinged trays permit front access after isolation. Validate conductor flex, tool access and connector retention.',
    'Concealed SUS-304 hinges detach cleanly in cramped foyers after unclipping the 6 mm² PE earth quick-disconnect.': 'Lift-off hinges and a proposed bonding strap need retention and continuity checks. Disconnect only after isolation.',
    '145 mm total depth = 14 mm PCB standoff + 2 mm dielectric barrier + 90 mm DIN/MCB stack + 23 mm front door clearance + 16 mm folded door.': '145 mm is the proposed outer envelope. A complete stack-up including chassis, PCB, standoff, shield, rails, tolerances and door remains required.',
    'Max ON/OFF MCB toggle projection past dead-front = 12.0 mm → leaves 11.0 mm guaranteed air gap to inner door face.': 'Assumed 12 mm toggle projection within a 23 mm cavity gives 11 mm nominal clearance. Confirm on selected devices and the physical build.',
    '≥ 5.5 mm (IEC 60664-1 Cat III)': 'Assess Uimp, pollution, altitude',
    '10.0 mm Air Gap': '10 mm proposed air gap',
    '+82% margin · Impulse withstand 6 kV tested': 'Impulse level and test method to be selected',
    '≥ 8.0 mm creepage / 3.0 kVrms': 'Assess material group and paths',
    '14 mm Air + 2 mm PC-FR (4.0 kV)': '14 mm standoff + 2 mm barrier target',
    '4 kVrms Dielectric Hi-Pot for 60 s (no breakdown)': 'No dielectric pass claimed; lab verification pending',
    'Upgrades to IP54 via EPDM compression + breather': 'No IP rating proven; enclosure tests pending',
    '≤ 35 K above 40°C ambient': 'Component-specific limits apply',
    '24.4 W Total Loss → ΔT = 24.6 K': 'Loaded loss and temperature rise unverified',
    '0 W relay hold + 8-hr full-load IR thermal soak': 'Include contacts, MCBs, busbars, PSU and electronics',
    'Type-test coordination + <14 ms CBCT relay isolate': 'Independent residual-current protection required',
    'IEC 61439-3 / IEC 62020': 'IEC 61439-3 / IEC 62020-1',
    'Primary target is indoor residential foyer/corridor (5°C–45°C, <85% RH, Pollution Degree 2); optional IP54 kit handles balcony/utility moisture.': 'Indoor residential foyer concept. Environmental assumptions and IP42 / IP2XC targets require verification. Outdoor suitability is unproven.',
    '36 SP MCBs (12/phase per standard 12-way TPN DB) match 36 relays 1:1; DIN rails also accept 12-submain MCB mode natively.': '36 MCBs follow the channel objective and 12-per-phase remark. Table Qty 12 remains an organizer clarification; no alternate protection topology assumed.',
    'NABL-certified 2.5 kV/4.0 kV Hi-Pot & 6 kV impulse test across 2 mm barrier.': 'Qualified lab to select dielectric and impulse tests for complete insulation paths.',
    'Carbonized cable & loose-lug arc generator validating <15 ms relay trip.': 'Evaluate a protection design against applicable IEC 62606 requirements; no trip-time result claimed.',
    'UL1699 Arc-Fault Rig:': 'Arc Protection Verification:',
    '8-hour 80%-load continuous soak confirming ≤ 69.6°C hotspot at 45°C ambient.': 'Measure losses and hotspots at declared loads and ambient; compare with applicable component limits.',
    'Catching Electrical Fires 15 Minutes Early & User-Sovereign Control': 'Explainable Fault Scenarios & Local Software Demonstration',
    '15 min': 'Scenario', 'Pre-Fire Early Warning Lead Time': 'Synthetic Arc Fixture; No Prediction Claim',
    '17.5%+': 'Unproven', 'Verified Electricity Bill Savings': 'Savings Require a Measured Baseline',
    '100%': 'Local demo', 'Local Edge Autonomy (Offline Safe)': 'Browser Logic; Hardware Safety Unverified',
    'Ohm Native Ledger · Zero 3P Control': 'In-memory Event Log · JSON Export',
    '05 · PHYSICAL PROTOTYPE PLAN — IIT BOMBAY FINALS READY': '05 · PHYSICAL PROTOTYPE PLAN — BUILD & FIT VERIFICATION',
    'Alongside the physical 1:1 prototype on SustLabs plywood & DIN rails, judges can toggle channels, inject a simulated Y04 Series Arc Fault or Grid Outage in our live Three.js Digital Twin & watch real-time 8 kHz oscilloscope trips and 3D exploded CAD layers.': 'Build the physical enclosure and demonstrate fit, access and door closure. Use the browser for clearly labelled synthetic scenarios; no hardware sensing or synchronized physical actuation is implemented.',
    'Built for Scale: High-Volume DFM Economics & SustLabs Ecosystem Fit': 'Production Concept: Indicative Costs & Verification Gates',
    '₹ 21,230 (excl. std MCBs)': '₹ 21,230 concept subtotal',
    'Pays back in <2.2 yrs via 17.5% savings + fire safety': 'Unquoted estimate; excludes MCBs, ESS, testing, installation and margin',
    '100% PS Component Compliance Verified': 'Component Positions Accounted; Fit Unverified',
    'Local demo PS Component Compliance Verified': 'Component Positions Accounted; Fit Unverified',
    '6.1× Runtime': '3.49 h model', 'Autonomous Latching Backup Orchestration': '2.046 kW / 92% SOC / No PV; Calculated',
    'Top 1%': 'Build + Test',
    'Each tier centers a 216 mm wide (12 × 18 mm pitch) column containing 12× 1P MCBs on upper DIN rail, direct 15 mm vertical copper drops, 12× 1P Bistable Latching Relays on lower DIN rail, and 1× 12-CT Monoblock sensor bar feeding push-in field terminals.': 'Each 215 mm tier reserves 85 mm MCBs, 78 mm relays and a 26 mm CT body with small nominal gaps. Output terminals move to a lateral service strip; fitted wiring and tolerances need validation.',
}

def replace(text, mapping):
    for before, after in sorted(mapping.items(), key=lambda item: -len(item[0])):
        text = text.replace(before, after)
    while 'IEC 62020-1-1' in text: text = text.replace('IEC 62020-1-1', 'IEC 62020-1')
    text = text.replace('41 (Local demo)', '41 (count only)')
    return text

def main():
    old_images = {hashlib.sha256(p.read_bytes()).hexdigest(): p for folder in ['cad_sheets', 'deck_assets'] for p in (ROOT / 'deliverables' / folder).glob('*.png')}
    for p in (ROOT / 'deliverables/cad_sheets').glob('*.svg'):
        text = replace(p.read_text(encoding='utf-8'), {html.escape(k, quote=False): html.escape(v, quote=False) for k, v in REPLACEMENTS.items()})
        # XML content is escaped by the original generators; edit text nodes too.
        doc = ET.fromstring(text)
        for element in doc.iter():
            if element.text: element.text = replace(element.text, REPLACEMENTS)
        if p.name.startswith('Sheet_02'):
            ns = '{http://www.w3.org/2000/svg}'
            for element in doc.iter():
                if element.tag == ns + 'rect' and element.get('x') == '1054' and element.get('y') in ['610', '710', '810']:
                    hours = {'610': 1.71, '710': 3.49, '810': 10.19}[element.get('y')]
                    width = round(hours / 10.19 * 650, 2)
                    element.set('width', str(width))
                if element.tag == ns + 'text' and element.get('y') in ['629', '729', '829']:
                    hours = {'629': 1.71, '729': 3.49, '829': 10.19}[element.get('y')]
                    element.set('x', str(1064 + round(hours / 10.19 * 650, 2)))
        text = ET.tostring(doc, encoding='unicode')
        p.write_text(text, encoding='utf-8')
        cairosvg.svg2png(bytestring=text.encode(), write_to=str(p.with_suffix('.png')), output_width=2400, output_height=1350)

    # Correct the original diagram generator and redraw the same two diagrams.
    p = ROOT / 'scripts/generate_deck_diagrams.py'
    text = p.read_text(encoding='utf-8')
    diagram_fixes = {
      'PRE-FIRE ARC DETECTION &amp; &lt;12 ms RELAY ISOLATION': 'SCRIPTED ARC SCENARIO &amp; VIRTUAL RELAY LOCKOUT',
      'Conventional MCBs stay blind to 14A series arcs (below thermal trip curve). Ohm OS isolates the faulted channel before ignition.': 'Illustrative sequence only. No sampled waveform, detector accuracy, fire prediction or relay timing was measured.',
      '2. SERIES ARC INCEPTION (8 kHz HF + SHOULDER)': '2. INJECTED ARC-LIKE FIXTURE',
      '3. AUTONOMOUSLY ISOLATED (0 A · 11.4 ms)': '3. VIRTUAL RELAY LATCHED OPEN',
      '01 · SENSE (8 kHz)': '01 · SENSING CONCEPT',
      '12-CT Monoblock + 24-bit AFE samples full HF spectrum per channel.': 'Proposed 8 kS/s input needs filtering; Nyquist limit is below 4 kHz.',
      'Edge DSP detects arc shoulder distortion + spectral entropy &gt; 0.85.': 'No trained classifier or validated detection threshold is supplied in this demo.',
      '03 · ACT (&lt;12 ms)': '03 · VIRTUAL LOCKOUT',
      '5 ms pulse opens Y04 Latching Relay; MCBs stay untouched for rest of house.': 'Scenario logic latches Y04 open until an explicit demo reset.',
      'Plain-language push alert via Ohm Assistant + consent-led audit ledger.': 'Local explanatory event log with a downloadable JSON snapshot.',
      '• Cuts assembly time ~70% and guarantees Class 0.5 CT orientation &amp; phase polarity': '• Assembly-time benefit and CT accuracy require measurement; neither is guaranteed',
      '(4 kVrms isolation)': '(isolation target; untested)',
      '224 × 26 × 24 mm · 18 mm PITCH': '224 mm BODY / 236 mm WITH TABS · 18 mm PITCH',
    }
    text = replace(text, diagram_fixes)
    text = text.replace('OUT = "/home/user/deliverables/deck_assets"', 'from pathlib import Path\nOUT = str(Path(__file__).resolve().parents[1] / "deliverables/deck_assets")')
    p.write_text(text, encoding='utf-8')
    spec = importlib.util.spec_from_file_location('review_diagrams', p)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    module.make_monoblock_diagram(); module.make_arc_waveform_diagram()

    deck = ROOT / 'deliverables/SustLabs_SmartDB_Techfest_2026_Deck.pptx'
    with zipfile.ZipFile(deck) as z:
        entries = [(i, z.read(i.filename)) for i in z.infolist()]
    replacements = {**SLIDE_REPLACEMENTS}
    slide_count = 0
    with zipfile.ZipFile(deck, 'w', zipfile.ZIP_DEFLATED) as z:
        for info, data in entries:
            if info.filename.startswith('ppt/slides/slide') and info.filename.endswith('.xml'):
                doc = ET.fromstring(data)
                for element in doc.iter():
                    if element.tag.endswith('}t') and element.text:
                        element.text = replace(element.text, replacements)
                data = ET.tostring(doc, encoding='utf-8', xml_declaration=True)
                slide_count += 1
            elif info.filename.startswith('ppt/media/'):
                source = old_images.get(hashlib.sha256(data).hexdigest())
                if source: data = source.read_bytes()
            z.writestr(info, data)
    assert slide_count == 17, slide_count
    # Keep the shipped legacy generators portable and align their text.
    for p in [ROOT / 'scripts' / name for name in ['generate_cad_and_fab.py', 'generate_sheet05_and_stl_preview.py', 'build_presentation.py']]:
        if p.name in ['apply_review_corrections.py', 'repair_fabrication.py']: continue
        text = p.read_text(encoding='utf-8')
        text = replace(text, REPLACEMENTS)
        text = replace(text, SLIDE_REPLACEMENTS)
        text = text.replace('"/home/user/deliverables', 'str(__import__("pathlib").Path(__file__).resolve().parents[1] / "deliverables')
        # Fix the closing parenthesis for converted assignment lines.
        text = '\n'.join(line + ')' if '= str(__import__' in line and not line.rstrip().endswith(')') else line for line in text.splitlines()) + '\n'
        p.write_text(text, encoding='utf-8')
    public = ROOT / 'smart-db-prototype/public/assets'
    shutil.copytree(ROOT / 'deliverables', public, dirs_exist_ok=True)
    print('Patched 5 existing sheets, 2 diagrams and 17 slides; synchronized public assets.')

if __name__ == '__main__': main()
