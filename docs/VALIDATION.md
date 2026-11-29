# Validation record

Reviewed 29 November 2026. These results cover the digital package and geometry, not electrical safety certification or a physical prototype.

| Check | Result |
| --- | --- |
| TypeScript and Vite production build | Passed |
| Calculation/state tests | 18 passed |
| Desktop and mobile browser acceptance flows | 2 passed on Microsoft Edge |
| Final npm audit, including test dependencies | 0 reported vulnerabilities |
| STL topology and orientation | All 3 reopened files are connected closed solids with consistent winding |
| Through-bores | 14 CT/tab centers and 6 PCB mounting centers open |
| Dimensions and SVG scale references | Expected extents and mm viewBoxes passed |
| Deliverable/download copies | Byte-identical after synchronization |
| Presentation | 17 slides retained; all exported to PNG for review; title overflow corrected |
| Python helper syntax | Passed |
| Bounded common credential-pattern scan | No matches in shipped text sources; not a comprehensive security audit |

The desktop flow checks 3D loading, scenario injection, relay lockouts after MCB reset, outage shedding, global residual lockout, battery/PV results, all five sheet images, evidence export and download availability. The mobile flow checks page width, keyboard render preview and asset responses.

The large Three.js module remains a lazily loaded chunk and causes Vite's advisory chunk-size warning; this does not fail the build. No cloud backend, physical sensing/actuation, trained classifier or completed electrical test is implied.

## Screenshots from the built application

![Exploded digital twin](screenshots/desktop-twin.png)

![Fault scenario and lockout](screenshots/desktop-fault-lab.png)

![Battery model](screenshots/desktop-stack.png)

Source archive SHA-256: `c5582522e94e87243bbd59a4e3c6516b20e40f596370edd97949c51321df3ff8`. The original Downloads archive and problem PDF were left unchanged. They are not included in the Git repository.
