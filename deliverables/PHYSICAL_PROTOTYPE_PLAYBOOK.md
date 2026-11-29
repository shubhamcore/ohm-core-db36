# Physical prototype playbook

**Current exact completion route:** use `docs/PHYSICAL_FINISH_PLAN.md` and `deliverables/physical_kit/PHYSICAL_BUILD_AND_VERIFICATION.pdf`. They provide the 12 mm-stock joint/cut schedule, cardboard alternative, placement coordinates, measurement procedure and evidence verifier. The general steps below remain useful; the new physical kit supplies the construction detail. No 3D printer or laser cutter is needed.

Build a **non-energized full-size form model** of the proposed OHM·CORE board. The supplied brief permits wood, cardboard, foam and printed parts and requires an actual physical DB model at the final. The inverter/battery may remain digital. No completed physical build is represented by this package.

## Prepare before full fabrication

1. Read `fabrication_kit/README.md`. Measure the SVG 100 mm references and test-print one interface.
2. Obtain or measure the actual reference MCBs, relay representations, DIN rail and terminal strips. The intended counts are 1 three-pole incomer, 36 outgoing MCBs, 36 relays, 3 PCB mockups and 41 CT representations. Ask the organizers to resolve the MCB quantity-table conflict.
3. Make a paper/cardboard fit layout first. Use 240 × 192 mm PCB mockups; corrected CT housings are 236 mm overall with tabs, rather than 224 mm overall.
4. Record wall-stock thickness and joint construction. The proposed **480 × 860 × 145 mm outside** size is not a complete side-panel cut list. A full-width backplate plus walls attached outside would enlarge the box.

## Assemble and verify

1. Build the backplate and perimeter to the chosen outside dimensions. Use approximately 260 mm nominal DIN rails where the template's 236 mm hole spacing is used; check actual slot positions and mounting margins. The former 160 mm Zone 0 rail recommendation did not match the template.
2. Mount three PCB support models and the visual separation barrier. These parts demonstrate arrangement, not a measured 4 kV insulation rating. Do not energize mock PCB/printed assemblies.
3. Fit the incomer and mains sensor representations in Zone 0. Install three phase banks. Sheet 03 reserves nominal 85 mm MCB height, 78 mm relay height and 26 mm CT body height. Put output terminal strips in the side service zone; validate access and routing before fixing them.
4. Route dummy R/Y/B/N/PE wiring through the channels. Demonstrate the 36 outgoing CT positions and the four mains CT positions. Represent the CBCT around R+Y+B+N, with PE outside it. Use color labels; never connect this exhibition model to mains.
5. Transfer the actual toggle and relay-indicator positions onto a paper dead-front template, then revise apertures before cutting the final sheet. The shipped SVG is provisional; device mounting geometry is not standardized by its overall dimensions alone.
6. Fit the door, display mockup and bonding representation. Show 0–110° swing. Check all intermediate positions, full swept footprint, cable strain, tool access and display-pocket interference. The 11 mm gap is a nominal design assumption until measured.
7. Apply the retained alabaster/graphite visual finish. Use the browser on a separate laptop or supported screen to explain synthetic behavior. No hardware link or synchronized physical switching is implemented.

## Evidence to collect

| Check | Record |
| --- | --- |
| Outside dimensions | Width, height, depth, stock and joint method |
| Internal fit | Front and oblique photos with component labels and a ruler |
| Door closure | Minimum gap at maximum toggle/display projection; measurement uncertainty |
| Wiring and service | Duct fill observations, bends, access and removable parts |
| Door sweep | Maximum projection and retained site passage |
| Fabrication interfaces | Test-print fit, fastener sizes and any adjusted clearances |
| Final representation | Closed/open photographs and a short rehearsal video |

Record actual results, including failed fits and changes. A screenshot of a render is not a photograph of the physical model. Read `docs/DEMO_GUIDE.md` for the pitch and `docs/ENGINEERING_REVIEW.md` for outstanding production engineering.
