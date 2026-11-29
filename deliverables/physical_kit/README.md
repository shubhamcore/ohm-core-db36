# Physical prototype kit: start here

This kit completes the existing design as a **non-energized form model**. You do not need a 3D printer, a laser cutter, a real inverter or a battery. Since no parts have been obtained yet, start with the carpenter cut list and cardboard component representations. Real MCBs/DIN rails may replace their representations when available; fit them before cutting final apertures.

Read [the exact build and verification steps](../../docs/PHYSICAL_FINISH_PLAN.md). The printable guide is `PHYSICAL_BUILD_AND_VERIFICATION.pdf`. The existing architectural CAD sheets and presentation remain the design reference; these files add shop and inspection detail.

| File | Use |
| --- | --- |
| `carpenter_cutlist_12mm.csv` | Explicit joint construction for nominal 12 mm stock; measure stock before cutting |
| `physical_layout_1to1.svg` | Placement coordinates, outside top-left origin, all dimensions in mm |
| `mcb_row_card_net.svg` | Make 3 open-backed 216 × 85 × 73 mm row envelopes; 12 labelled positions each |
| `relay_row_card_net.svg` | Make 3 open-backed 216 × 78 × 62 mm row envelopes |
| `pcb_card_240x192.svg` | Make 3 flat PCB representations; measure their actual thickness |
| `ct_strip_card_face.svg` | Make 3 visual 12-position CT strips, 224 mm body / 236 mm overall with tabs |
| `physical-model-worksheet.template.json` | Empty evidence record; deliberately fails verification until completed |

Print row nets on A3 landscape at **100% / actual size**, or draw the dimensions directly on card with a ruler. The placement sheet is larger than A3: use the coordinate table and ruler if no large-format printer is available. **Never shrink these templates to “fit page.”** Check every 100 mm scale line before cutting. Red lines are cut boundaries; blue lines are fold/engrave guides. Card nets are open-backed envelopes, not functional electrical devices.

The `CAD Blueprints, BOM & Safety` tab now has a physical-verification panel. Use its planning calculator first; leave actual measurements and checks empty until observed. Download the worksheet when finished; the browser does not upload or independently authenticate evidence.

Put the downloaded worksheet, 8 specified photographs and the video in a local `physical-evidence/` folder, then run:

```sh
python scripts/verify_physical_record.py physical-evidence/physical-model-worksheet.json --evidence-dir physical-evidence --output physical-evidence/verification-report.json
```

Success means the record and required files are complete for **human team review**. It does not prove the measurements, authenticate images, establish electrical safety or assign a jury score.
