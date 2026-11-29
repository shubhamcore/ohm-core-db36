# Team handoff

The repository is public at https://github.com/shubhamcore/ohm-core-db36. Anyone with the link can view and clone it. Public visibility does not grant direct push permission; teammates can contribute through a fork/pull request or access granted by the owner. No invitation or message was sent to anyone.

## Get and run the current project

```sh
git clone https://github.com/shubhamcore/ohm-core-db36.git
cd ohm-core-db36/smart-db-prototype
npm ci
npm run dev
```

Use Node.js 22+ and Python 3.11+ for the optional physical-evidence verifier. Open http://127.0.0.1:5173. Under **CAD Blueprints, BOM & Safety**, expand **Physical prototype: cut list, depth check and verification worksheet**. No rebuild or new cloud account is required. The web app still uses synthetic data; GitHub hosts the source, not a deployed live demo.

## Start physical work here

1. Read `docs/PHYSICAL_FINISH_PLAN.md` or print `deliverables/physical_kit/PHYSICAL_BUILD_AND_VERIFICATION.pdf`.
2. Give `carpenter_cutlist_12mm.csv` to a carpenter and measure actual stock first. The physical-kit README explains the overlay-cover joint so the outside depth is not accidentally enlarged.
3. Divide work into carpentry/support, card components/labels, inspection/evidence and software/pitch. A smaller team can combine roles.
4. Use the 1:1 placement coordinates and card nets. Keep the model unpowered; keep the inverter/battery digital.
5. Fill actual measurements only after the build exists. Download the JSON worksheet and collect the specified eight images and video. A second team member should inspect the actual model and compare the record to it.
6. Run the evidence verifier and the software checks. Review all rework items; a generated “ready for team review” status is not a jury score or a certification.

Keep local evidence out of Git until reviewed for relevance and file size. If sharing build evidence with the team, commit only the chosen approved images/record, or share the local evidence package separately. No sample fixture or screenshot of a concept render should be presented as a photograph of a completed model.

## Final handoff contents

Keep the current deck, physical guide, five CAD sheets, verified worksheet/photo/video package, app source/dependencies and an exported synthetic demo snapshot on the presentation laptop. Run the demo without internet before travelling. The physical model itself must be brought to the in-person presentation.

The latest reviewer rating and remaining evidence gates are in `docs/JURY_REVIEW.md`. Personal/team placeholders are excluded from the rating.
