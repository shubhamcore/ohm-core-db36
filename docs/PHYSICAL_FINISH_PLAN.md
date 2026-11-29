# Exact steps to finish and verify the physical model

Baseline: no parts or fabrication equipment have been obtained. Keep the existing 480 × 860 × 145 mm design. Build an unpowered exhibition model; demonstrate the inverter and battery digitally. Ordinary carpentry, cardboard and manual marking can complete the model. No 3D printing or laser cutting is required.

## 1. Get the minimum materials

Take `deliverables/physical_kit/carpenter_cutlist_12mm.csv` to a carpenter. Ask them to measure actual sheet thickness, cut the parts, provide a hinge/latch suitable for the model door, remove sharp edges and provide a stable exhibition support. Obtain card/foam for six component row models and three PCB cards; use short dummy wires or coloured cord, labels, glue/tape, removable cover fixings and an optional transparent cover. A laptop supplies the software demonstration separately.

Borrow or use organizer-provided MCBs and DIN rails when available. The supplied brief says those are provided but does not establish access before the final or resolve the MCB quantity conflict. Do not buy 36 real devices simply to make the form model look complete. Represent and label every position first, then replace representations with actual parts when feasible. The model must be presented honestly as a physical design representation.

Tools for checking: ruler/tape, square, protractor or angle gauge, straightedge, caliper if available, small spacer/feeler strips and a phone camera. Have the carpenter handle cutting and the actual stand/hinge construction.

## 2. Use this joint construction and cut list

All dimensions are mm. This particular plan uses a full rear panel; full-height side walls mounted **in front of the rear**; top/bottom pieces fitted **between** the sides; a 2.5 mm overlay cover in front of the frame; a nominal 1 mm cover-to-door gap; and a 12 mm overlay door. Hardware and finish thickness must be measured separately.

| Part | Qty | Cut face | Thickness |
| --- | ---: | --- | ---: |
| Rear panel | 1 | 480 × 860 | 12 |
| Overlay door | 1 | 480 × 860 | 12 |
| Full-height side walls | 2 | 860 × 117.5 | 12 |
| Top/bottom, between sides | 2 | 456 × 117.5 | 12 |
| Removable dead-front representation | 1 | 472 × 850 | 2.5 |
| Cover-support cleats, from offcuts | 6 | 20 × 20 | 12 |

Nominal depth: `12 rear + 117.5 walls + 2.5 cover + 1 gap + 12 door = 145`. Frame inside width is 456 and inside height 836. The cover overlays the front rim; do not try to force a 472 mm cover inside a 456 mm clear opening. Put support cleats under its actual fixing locations. The original cover hole locations can be used only after checking those supports and the door.

For stock thickness `t`, with the door and rear both made from that stock, use `side depth = 145 − 2t − 2.5 − 1` and `top/bottom width = 480 − 2t`. The app calculator recalculates those values. If the cover, door, joint method or hinge geometry changes, recalculate and record the as-built outside dimensions. These dimensions are a model construction plan, not a production electrical enclosure specification.

## 3. Dry-fit the frame before glue or finish

Place the rear flat. Dry-fit the side walls along its outside left/right edges; fit top/bottom between them. Check square by comparing the diagonals and measure width, height and depth. Mark an outside top-left origin `(0,0)` on the rear. Confirm the door/cover arrangement with the carpenter before fixing it. Do not commit final toggle apertures yet.

The exhibition target is outside W/H/D within ±2 mm of 480/860/145; this is a project criterion, not an electrical-code tolerance. A mismatch is a rework/documentation item, never a reason to conceal the actual dimensions.

## 4. Make the component representations

Make three MCB row envelopes, each 216 wide × 85 high × 73 deep, and three relay row envelopes, 216 × 78 × 62. Use the open-back card nets or mark the dimensions directly with a ruler. Divide each face into twelve 18 mm positions. Label phase rows R, Y, B and circuits R01–R12, Y01–Y12, B01–B12. Label the matching relay positions.

Cut three PCB cards **240 × 192**. Measure their thickness. Use the existing printed carriers if obtained; otherwise use measured model supports and enter the actual stack in the fit check. These cards represent blank boards. They do not prove space for populated electronics.

Make three CT strip representations with twelve visible rings each. A strip body is 224 × 26 and may sit on a 24 mm-deep support; tabs make its overall width 236. Label outgoing positions CT01–CT36. Add four separate mains sensor representations, CT37 R, CT38 Y, CT39 B, CT40 N, and one CBCT41. Add one 54 × 85 × 73 incomer representation. Gateway, PSU, N and PE bars can be clearly labelled models. Do not call cardboard rings working CTs.

## 5. Place and check the layout

Use `physical_layout_1to1.svg`, or transfer this table with a ruler. Coordinates are left/top positions from the **outside rear-panel top-left**, looking at the front. PCB outlines are behind the front devices. Check thickness/fasteners and clearance before permanent fixing.

| Item | X | Y values | Width × height |
| --- | ---: | --- | --- |
| 3P incomer | 24 | 44 | 54 × 85 |
| MCB rows R/Y/B | 132 | 181, 396, 611 | 216 × 85 |
| Relay rows R/Y/B | 132 | 270, 485, 700 | 216 × 78 |
| CT strip bodies | 128 | 351, 566, 781 | 224 × 26 |
| Rear PCB cards | 120 | 176, 391, 606 | 240 × 192 |
| Terminal model strips | 372 | 195, 410, 625 | 42 × 74.4; twelve 6.2 mm positions |
| Left/right dummy ducts | 16 / 419 | 165 | 45 × 645 |

MCB and relay rows have nominal 4 mm body-to-body gaps; relay-to-CT gaps are 3 mm. These are tight representation gaps, not proof of compliant wiring or tool access. If real devices, clips or terminals need more space, document the interference and adjust supports/placement within the existing concept after review; do not compress device dimensions to make the drawing pass.

Mount the PCB cards so they can be shown and removed. Fit a removable visual barrier in front of them. Put output terminal models beside the rows, not underneath the CT strips. The existing 145 mm concept must still pass the actual depth check below.

## 6. Dress the dummy wiring and count it

Represent each channel path from MCB to relay to its CT position to the side terminal. Use labelled short cord/dummy leads; add N and PE bar representations. Identify separate grid/backup AC, battery/PV and communication paths in the digital stack. The CBCT representation encloses R/Y/B/N; PE is outside it.

Count independently with another team member: **1 incomer, 36 outgoing MCB positions, 36 relays, 3 PCB cards, 36 outgoing CT positions + 4 mains + 1 CBCT = 41**. Mark any item as a representation, real unpowered component or digital-only component. Do not claim the 12-versus-36 organizer ambiguity has been resolved unless an organizer response exists.

## 7. Measure depth before cutting the final cover

Use the rear **inner face** as the common datum. Measure `A`, the distance to the nearest internal door feature in the closed position, including any inward display or latch projection. Measure `B`, the distance to the highest fixed internal part, including maximum toggle position, screw heads and wires. Measure several locations and both switch positions. Use the smallest A and largest B as a conservative global check. Set measurement uncertainties `uA` and `uB` from instrument resolution and repeatability; record positive values.

```
Nominal gap = A − B
Conservative gap = A − B − uA − uB
```

The exhibition acceptance target is conservative gap **at least 2 mm**, with no rubbing or trapped wires. The original nominal 11 mm is a design aim, not an observed result. If A = 121, B = 110.1 and both uncertainties are 1 mm, the conservative gap is 8.9 mm. This is a worked example, not your build's measurement.

Planning sensitivity: an 18 mm support + 1.6 mm flat PCB + 3 mm gap + 2 mm barrier + 5 mm rail spacer + 7.5 mm rail + assumed 73 mm device projection totals 110.1 mm. With the 12 mm rear/door construction, A is nominally 121: gap 10.9. Adding 14 mm of populated-board height changes the gap to **−3.1 mm**, a clash. Actual device depth may already include part of its mounting envelope; measure the complete assembled projection rather than double-counting a catalogue dimension.

If the result fails, stop before the final cover/finish. Recheck the datum, eliminate unnecessary mock-support thickness, move inward door-display features away from tall parts or revise the model mounting arrangement. Do not shave real switchgear or suppress wiring clearance. Populated electronics or a different production construction need a new full stack assessment.

## 8. Fit cover, door, finish and stand

Transfer the actual model/MCB toggle positions to a paper cover template, then cut apertures and fit the removable cover. Attach the door using the carpenter's hinge/latch solution. Aim for 110° opening; the inspection band is 105–115°. Measure the whole swept footprint: a 480 mm door with 145 mm cabinet depth can project up to about 625 mm from the wall. Record actual retained passage; do not assert a site clearance without measuring it.

Complete **20** gentle opening/closing cycles. Fail the check if it rubs, traps wires, loosens, needs force or shifts on its stand. Recheck the minimum gap and alignment after cycling. Have the carpenter/adult inspect the stand or fixing for the model's actual weighed load. The battery/inverter remain digital; this model support is not a battery wall-mount design.

Apply the existing alabaster/graphite finish only after fit passes. Keep screw/cover access usable. Show the status label from 1 m. A separate laptop is sufficient for the demo; no door-mounted powered display is required.

## 9. Capture evidence and fill the worksheet

Create a local `physical-evidence/` folder. Use the app's physical-verification panel under the CAD tab, enter **actual** measurements and check only observed items. Download `physical-model-worksheet.json`. Its ready status is a completeness check for human review, not independent verification.

Save eight dated images with a ruler/label visible where appropriate; use exactly one `.jpg`, `.jpeg` or `.png` for each name:

| File stem | Required view |
| --- | --- |
| P01_closed | Entire closed model; ruler establishes scale |
| P02_open_inventory | Open front; phase/circuit/CT labels and all represented components visible |
| P03_depth | Datum, outside depth and highest fixed projection measurement |
| P04_gap | Door/inside feature measurement and minimum gap method/result |
| P05_routing | Ducts, N/PE labels, dummy wire retention and hinge/latch clearances |
| P06_service | One phase/PCB accessed with the model unpowered |
| P07_swing | Measured angle, entire door sweep and exhibition support |
| P08_stack | Digital inverter/battery stack and dimensional assumptions |

Record `V01_door_service.mp4`: one continuous clip identifying the model, opening/closing it, showing clearance, removing the cover/accessing one PCB and restoring it. The script verifies the container/file presence only; a team member must watch and inspect it. Add a brief note recording 20 completed cycles, actual measured values, the date and any failures/rework.

```sh
python scripts/verify_physical_record.py physical-evidence/physical-model-worksheet.json --evidence-dir physical-evidence --output physical-evidence/verification-report.json
```

An empty record fails deliberately. Fix incomplete/rework items; do not edit the report to say pass. Have a second team member compare the record, actual model, photographs and full video and record their review. No original user names/team IDs are prerequisites for the score.

## 10. Finish the submission and rehearse

Run `npm ci`, `npm test`, `npm run build` and `npm run test:e2e` inside `smart-db-prototype`; run `python scripts/verify_bundle.py` from the repo root. Open the existing deck, replace only the physical-plan wording with actual build evidence when available and preserve unverified electrical claims as targets. Rehearse the 8-minute guide in `docs/DEMO_GUIDE.md`; keep a local copy of the deck, PDFs and app dependencies on the final laptop.

Finish is reviewable when the form-model record, eight images, video, actual fit check and independent team inspection exist, and the software checks pass. A jury score or electrical certification is never generated by these tools.

## Team split and remaining specialist work

Use three build sessions: (1) stock measurement, dry layout and carpenter work; (2) card models, placement, wiring and depth check; (3) finish, cycles, evidence and rehearsal. These are planning sessions, not guaranteed build times. One person handles carpentry coordination; another components/labels; another inspection/evidence; another software/pitch. Smaller teams combine roles.

Do **not** perform mains fault injection, high-potential, surge, short-circuit, IP water or loaded-thermal tests on the wood/card model. Production-device selection, RCD/RCBO/MCB coordination, bonding, insulation, anti-islanding, neutral switching, thermal and wall-load engineering remain specialist work. The permitted form model can be completed without pretending those product tests have passed. [HSE guidance](https://www.hse.gov.uk/electricity/faq.htm) supports isolation and competent electrical work; [IEC 61439-3](https://webstore.iec.ch/en/publication/68496) addresses the actual electrical assembly scope.
