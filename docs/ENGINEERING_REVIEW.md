# Engineering review

Reviewed 29 November 2026 against the supplied bundle and Techfest problem statement. This is a design review, not a conformity assessment or permission to energize a prototype.

## Evidence status

| Claim | Evidence and status |
| --- | --- |
| 36 circuits, 41 CT positions, three PCB footprints | Accounted for conceptually in data and drawings |
| 480 × 860 × 145 mm enclosure | Proposed; no fitted physical measurement |
| 11 mm door gap | Nominal assumption; no tolerance-aware closure proof |
| Three closed, consistently oriented STL solids | Verified on reopened files; not a fit or material certification |
| CT and PCB mounting through-bores | Geometry checked after repair; test-print fit pending |
| Arc/NILM detection and fire prediction | No real sensing pipeline, trained classifier or dataset supplied |
| 11.4/14 ms actuation, 17.5% savings, 2.2-year payback | No supporting measurements; withdrawn |
| 24.4 W losses / 24.6 K temperature rise | No contact-loss budget or thermal model; withdrawn |
| IP42, IP2XC, IK08, dielectric withstand | Targets, not measured passes |
| 3.49-hour backup | Explicit energy calculation, not a discharge test |
| Physical DB prototype | No completed-build evidence supplied; required before the final |

## Protection and sensing corrections

A mains CBCT measures combined residual current. It cannot identify B05 from ordinary outgoing current measurements alone. The demo now locks out the complete virtual bank; B05 is known only to the injection fixture. A production design needs independent certified residual-current protection selected for its installation and inverter. Software and latching relays do not establish shock protection.

An MCB's 10 kA breaking-capacity marking is not the rating of a latching relay or the full assembly. Select exact devices, load categories, inrush capability, fault-current coordination and assembly rating. A relay command does not prove contact opening; welded-contact detection and actuator-failure response remain open.

CT-N measures current, not L-N voltage or neutral displacement. Properly isolated voltage sensing is required for voltage monitoring. A relay is not a replacement for coordinated surge protection. The demonstration uses an injected 268 V condition and bank-wide virtual lockout.

8 kS/s is a proposed sampling rate, not 8 kHz signal bandwidth. Nyquist frequency is 4 kHz, with a lower usable passband after anti-alias filtering. No arc/NILM confusion matrix, nuisance-trip dataset or real waveform acquisition is supplied. The animated canvas is illustrative.

Phase current estimates now include fixture power factor. Neutral current uses a fundamental phasor approximation with lagging PF; harmonics are excluded. The residual display is a conservative scalar fixture sum, not measured differential current.

## Thermal, insulation and power integration

Bistable coils require no steady holding power, but relay contacts, MCBs, busbars, conductors, drivers, PSU and electronics still dissipate heat. Applicable temperature-rise limits depend on the part and standard. The unsupported universal 35 K limit and claimed thermal pass are removed.

A 2 mm plastic sheet and 14 mm standoffs do not prove galvanic isolation. Assess working and impulse voltage, pollution degree, material group, altitude, all PCB paths, barrier penetrations and construction. Verify seals, openings and access with applicable tests. A gasket and breather alone do not establish IP54; no outdoor suitability is claimed.

The proposed 10 kW / 51.2 V stack needs about 212 A battery current at 92% efficiency before other losses. The earlier 16 mm² cable proposal is withdrawn. Size conductors using minimum battery voltage, installation ampacity, voltage drop, protection and terminal ratings. Separate PV and battery circuits. Anti-islanding, grid/backup interlocking and neutral/earthing arrangements require a selected topology. No transfer-time measurement is supplied.

## Geometry and layout corrections

- CT body: 224 mm wide; **236 × 26 × 24 mm overall including tabs**. Repaired continuous 9 mm bores and 3.2 mm tab mounting holes. These are visual housings, not functioning CT cores or validated DIN clips.
- PCB carrier: **240 × 192 × 18 mm**, with six 3.6 mm through-bores. Select the actual PCB mounting pattern before fabrication.
- Latch: **90 × 32 × 14 mm**. Shared internal faces removed; magnetic and retention hardware remain conceptual.
- Sheet 03 previously shrank 85/78 mm MCB/relay bodies to 68/64 mm in the illustration. It now reserves **85 mm MCBs, 78 mm relays and 26 mm CT bodies** in each nominal 215 mm tier. Output terminal strips move to the side. Cable bends, fingers/tools and tolerances still need a fitted build.
- **145 mm is the proposed outside depth.** The previous depth arithmetic omitted or reused construction thicknesses and is withdrawn. Measure chassis, standoffs, PCB/components, barrier/fixings, rail, maximum device/toggle envelope, door/display and tolerances. Do not infer closure from a nominal sketch.
- A 480 mm-wide door can project up to **625 mm from the wall** during its sweep with a 145 mm cabinet. The final 110° position is not the maximum swept projection. Check the entire site footprint and clear passage.
- Two 45 × 45 mm ducts have **2,025 mm² gross area each**, 4,050 mm² combined. Fill needs cable outer diameters and conductor count, not just copper area.
- The stack is **1,840 mm high**, including two 20 mm visual gaps; top is 2,020 mm AFF above 180 mm floor clearance. The old 1,880 mm spine label was inconsistent. Actual devices determine mass, brackets, thermal and service spacing.

## Shared backup calculation

```
Nominal energy = 10,240 Wh
Available energy = 10,240 × (92 − 15) / 100 = 7,884.8 Wh
After-shedding AC load = 2,046 W
Battery draw = 2,046 / 0.92 + 35 = 2,258.913 W
Calculated autonomy without PV = 7,884.8 / 2,258.913 = 3.4905 h
```

The 12,126 W initial fixture exceeds the proposed 10 kW inverter rating; the UI indicates overload instead of claiming an initial-load backup runtime. Outage triage opens 12 initially closed sheddable circuits, leaving 21 closed circuits and three initially open. Solar is constant DC input; no weather, ageing, temperature or battery-discharge dynamics are modeled. “PV covers load” is conditional instantaneous coverage, not guaranteed indefinite autonomy. At the 15% reserve the energy model reports zero discharge autonomy.

## Physical evidence and verification gates

Use the permitted non-energized model to show form, all represented devices, PCB carriers, wiring, maintenance and door closure. Print one interface first. Measure the 100 mm SVG scale bars. Fit rail centerlines and dead-front apertures to selected MCBs; rail centers alone do not determine toggle locations. Record part identifiers, dimensions, dated photos and observations.

Before making production protection/compliance claims, obtain a selected-parts protection schedule, full insulation/tolerance drawings, load/thermal budget and applicable assembly verification. A competent lab selects the required dielectric, impulse, thermal, IP, sensor and fault tests. Planned tests must remain labelled planned.

## Primary standards sources

Public summaries establish scope, not detailed numerical acceptance criteria. Use the applicable full standards and competent review for a product.

- [IEC 61439-3:2024, distribution boards operated by ordinary persons](https://webstore.iec.ch/en/publication/68496), with applicable IEC 61439-1 requirements.
- [IEC 62020-1:2020, residual-current monitors](https://webstore.iec.ch/en/publication/34061); monitoring is distinct from protective switching.
- [IEC 62606, arc-fault detection devices](https://webstore.iec.ch/en/publication/7248).
