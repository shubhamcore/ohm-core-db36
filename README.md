# OHM·CORE DB-36

[![Verification](https://github.com/shubhamcore/ohm-core-db36/actions/workflows/verify.yml/badge.svg)](https://github.com/shubhamcore/ohm-core-db36/actions/workflows/verify.yml)

**Team start:** [Handoff](docs/TEAM_HANDOFF.md) · [Exact physical completion steps](docs/PHYSICAL_FINISH_PLAN.md) · [Printable guide](deliverables/physical_kit/PHYSICAL_BUILD_AND_VERIFICATION.pdf) · [Cut list and card templates](deliverables/physical_kit/)

A three-phase residential distribution-board concept with a 36-circuit software demonstrator and a physical-model fabrication kit. Prepared for the SustLabs Smart DB Design Challenge, Techfest IIT Bombay 2026–27.

![Closed enclosure concept](deliverables/renders/01_room_closed_foyer.png)

The proposal combines a 480 × 860 × 145 mm enclosure, three 12-channel phase banks, 41 CT positions and three 240 × 192 mm PCB footprints. A coordinated inverter and battery stack explores installation in a residential foyer.

**Status: design and software prototype.** Readings and fault scenarios are synthetic. No real CT acquisition, trained classifier, hardware switching, certification, measured trip time or measured savings is supplied. The competition requires a physical DB model; the digital package alone does not satisfy that requirement.

## Run locally

Use Node.js 22+ and npm. No account, API key or cloud service is required.

```sh
cd smart-db-prototype
npm ci
npm run dev
```

Open http://127.0.0.1:5173. For a built preview, run `npm run build` followed by `npm run preview`. Serve `dist/` over HTTP. Relative asset paths support hosting under a repository subdirectory.

## Submission and review

| Area | Evidence |
| --- | --- |
| Presentation | [17-slide PowerPoint](deliverables/SustLabs_SmartDB_Techfest_2026_Deck.pptx) |
| Technical drawings | [Five SVG/PNG sheets](deliverables/cad_sheets/) |
| Physical model | [Build playbook](deliverables/PHYSICAL_PROTOTYPE_PLAYBOOK.md), [fabrication files](deliverables/fabrication_kit/) |
| Engineering assumptions and open decisions | [Engineering review](docs/ENGINEERING_REVIEW.md) |
| Rating and route toward 95+ | [Scored review](docs/JURY_REVIEW.md) |
| Jury rehearsal | [Demo guide](docs/DEMO_GUIDE.md) |
| Brief coverage | [Requirements traceability](docs/REQUIREMENTS.md) |
| Targeted repairs | [Change log](CHANGELOG.md) |

The original form, visual direction, five application views and 17-slide structure are preserved. Concept renders communicate appearance; fitted measurements must establish physical compatibility.

The existing CAD tab now includes a physical-model cut-list calculator, a depth-sensitivity check and an actual-measurement worksheet. Planning values do not count as observed physical results. A separate Python verifier checks the completed record and required evidence-file presence for human team review. [Protection and failure boundaries](docs/PROTECTION_AND_FAILURE_REVIEW.md) are documented explicitly.

## Demonstration behavior

- Inspect the digital model using camera, door-swing and exploded-layer controls.
- Inject an arc fixture on Y04. The virtual relay remains latched open until **Reset Demo**.
- Inject a mains residual event. All virtual relays latch open because one CBCT cannot locate the faulty outgoing circuit.
- Simulate an outage. Only currently closed discretionary circuits open; existing manual OFF states and fault latches remain.
- Vary SOC and constant PV input. The header and stack share one explicit energy model.
- Export circuit states, event history and assumptions as JSON, explicitly labelled synthetic.

The initial fixture is **12.126 kW**, above the proposed **10 kW** inverter limit. Outage triage opens **12** initially closed sheddable circuits, retaining **2.046 kW** across **21** closed circuits. With 10.24 kWh nominal capacity, 92% SOC, 15% reserve, 92% efficiency, 35 W idle draw and no PV, calculated autonomy is **3.49 hours**. This is not a battery discharge test.

## Verification

```sh
cd smart-db-prototype
npm test
npm run build
npm run test:e2e
npm audit
```

Browser tests use installed Microsoft Edge locally; CI installs Playwright Chromium. If Edge is unavailable, install Chromium with `npx playwright install chromium` and set `CI=1` for the test command. From the repository root, `python scripts/verify_bundle.py` checks STL topology, open bores, slide count and asset copies using Python's standard library. The physical-evidence verifier requires Python 3.11+.

The plywood, acrylic and printed carriers represent a **non-energized exhibition model**. Print one interface and measure the 100 mm scale bars before fabricating full parts. Fit rails and dead-front to the actual selected MCBs. No completed physical-model photograph or door-closure measurement is supplied.

The brief asks for 36 channels and says “12 on each phase,” while its MCB table lists quantity 12. This proposal uses 36 MCBs; organizer clarification remains open. A different protection topology needs a new engineering review.

## Source and artifact maintenance

`deliverables/` is authoritative; `smart-db-prototype/public/assets/` mirrors downloadable content. Keep them synchronized. `scripts/repair_fabrication.py` repairs the existing prototype solids. Optional geometry tools are listed in `scripts/requirements-review.txt`.

The legacy deck generator writes an unreviewed draft in `review_artifacts/`. The final deck is corrected in place by `scripts/apply_review_corrections.py` and requires visual QA after edits. Mesh validation establishes geometry, not material safety or physical fit.

Original visuals were supplied in the source bundle. Authorship and third-party permissions were not independently established. No open-source license is asserted on the team's behalf.
