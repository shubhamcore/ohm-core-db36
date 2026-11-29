# Fabrication notes

Units: millimetres. Use these files for a non-energized exhibition model. They are not certified electrical enclosures, insulation barriers, functioning CTs or production latches.

| File | Corrected geometry | Quantity |
| --- | --- | ---: |
| `12ch_ct_monoblock_housing.stl` | Body 224 × 26 × 24; overall width with tabs **236**; twelve 9 mm through-bores at 18 mm pitch; two 3.2 mm mounting bores | 3 |
| `pcb_46080mm2_carrier_tray.stl` | 240 × 192 × 18 support; six 3.6 mm through-bores | 3 |
| `flush_bezel_latch_handle.stl` | 90 × 32 × 14 visual handle, one closed solid | 1 |
| `laser_cut_plywood_chassis_1to1.svg` | 480 × 860 proposed backplate outline; rail guides | 1 |
| `laser_cut_acrylic_deadfront_1to1.svg` | 472 × 850 proposed inner cover; provisional device apertures | 1 |

STL is unitless; import as mm. The revised mesh report is in `mesh_verification.json`. It verifies topology, not material performance, slicer success or fitted dimensions. Print one CT interface, one mounting post and a latch sample before full parts. Select printer-specific clearances and wall/perimeter settings from those samples. Printed dimensions depend on machine, orientation, shrinkage and material.

The SVGs use mm units with matching viewBoxes. Red paths indicate cuts; blue paths/text are guides or engraving. **Measure the 100 mm reference** before cutting. Confirm that the machine does not treat blue guide paths as cuts. Kerf compensation belongs to the actual process.

The dead-front and DIN drill positions are provisional. Fit the actual selected devices first: their rail clip position does not determine the toggle/window position on its own. The backplate uses nominal 236 mm hole spacing, suited to approximately 260 mm rails with adequate edge margins; do not use the previous 160 mm Zone 0 rail recommendation with these drill points.

The 480 × 860 × 145 envelope is proposed outside size, not a complete plywood cut list. Choose wall joint construction, stock thickness and inner/outer dimensions before making side panels. Do not add 12 mm walls around a 480 mm backplate and claim the outside width remains 480 mm.

Sheet 03 now puts output terminals beside the phase rows. Fit the terminal carrier, ducts, wires and tool clearance there. These STLs do not include that carrier, real relay housings, CT cores, magnetic latch hardware or a production-rated hinge assembly.
