# Jury demonstration and questions

Rehearse on the presentation laptop with dependencies installed. Start `npm run dev`; keep the reviewed PowerPoint and drawings available locally. The model requires a physical DB representation; the web app supplements it.

## Suggested 8-minute flow

| Time | Demonstration | Defensible statement |
| --- | --- | --- |
| 0:00–1:00 | Closed model and foyer render | “A visible residential board with circuit information and a consistent material palette.” |
| 1:00–2:00 | Door sweep and enclosure detail | State proposed dimensions; show actual fitted clearance only if measured. |
| 2:00–3:00 | Internal arrangement and Sheet 03 | Count 36 MCBs, 36 relays, three PCB footprints and 41 sensor positions. Explain the side termination strips. |
| 3:00–4:00 | Exploded twin and service access | Explain separation and the proposed maintenance sequence after all sources are isolated. |
| 4:00–5:00 | Inverter/battery stack | Explain the 1,840 mm stack, module gaps and separate cable paths; identify device-selection assumptions. |
| 5:00–6:00 | Fault lab: arc fixture, MCB reset, relay lockout | “This is synthetic scenario logic, not measured detection or switching performance.” |
| 6:00–7:00 | Reset; outage; SOC/PV sliders | “12 initially closed discretionary circuits open; 2.046 kW remains. At these inputs, estimated autonomy is 3.49 h.” |
| 7:00–8:00 | Export event JSON; verification plan | Distinguish completed software/geometry checks from required electrical tests and physical fit work. |

## Questions to prepare for

**How do you know the leakage came from B05?** We do not infer that from the mains CBCT. B05 is known to the injection fixture. The demo locks out the bank; a production design needs independent residual-current protection and additional diagnosis if selective localization is claimed.

**Does it really detect fire 15 minutes early?** No such measurement or trained model is supplied. The earlier claim was removed. The demonstrator explains proposed behavior.

**Why are there 36 MCBs when the table says 12?** The objective specifies 36 outgoing channels and the remark says 12 per phase. We follow that interpretation and list the table conflict as unresolved.

**Are these parts certified or ready for mains?** The printed and plywood parts are a non-energized form model. Production material, protection and assembly verification remain open.

**Why does the full load exceed the inverter?** The initial grid fixture is 12.126 kW, above the assumed 10 kW backup limit. The UI shows this; shedding reduces demand to 2.046 kW. No fictitious full-load backup runtime is claimed.

**Are the renders proof of exact fit?** No. Sheet 03 uses the proposed component envelopes; physical fitting and tolerance measurements must establish compatibility.

**What happens if a relay welds or the controller loses power?** The current software has no physical contact feedback or safety controller. Production design must address those failures independently of the browser. Do not claim the UI proves hardware fail-safe behavior.

**What remains before 95+ readiness?** Physical fit/door evidence, selected reference components, mounting/thermal/cable design, independent protection and a rehearsed jury defense. Names and placeholder edits do not affect this technical assessment.
