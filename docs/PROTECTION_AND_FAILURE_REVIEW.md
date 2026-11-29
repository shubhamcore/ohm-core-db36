# Protection concept and failure review

This is a functional architecture for review, not construction wiring or a selected/certified product. It strengthens the existing proposal without energizing the exhibition model. Earthing system, source ratings, neutral treatment, device models and settings remain open engineering decisions.

```mermaid
flowchart LR
  G[Grid: R/Y/B/N] --> GP[Grid-side isolation and protection: select]
  I[Inverter backup: reference envelope only] --> IP[Inverter output protection: select]
  GP --> T[Rated interlocked source transfer; neutral / earthing topology to engineer]
  IP --> T
  T --> M[Proposed 3P main MCB: exact device and coordination pending]
  M --> R[Independent certified residual-current protection arrangement]
  R --> O[36 protected outgoing channels]
  O --> L[Load-control relays; not short-circuit protective devices]
  L --> C[36 channel CT positions]
  C --> F[Field terminals and loads]
  M -. sensing only .-> S[4 mains CTs + mains CBCT + isolated voltage sensing]
  S -. isolated interface to verify .-> E[Proposed controller / telemetry]
  E -. supervised control proposal .-> L
```

The residual-protection block represents a qualified engineer's selected whole-board/group/outgoing arrangement, not an assertion that one unspecified RCD protects every use case. A mains CBCT routes R/Y/B/N through the sensing aperture; PE stays outside. Neutral CT current is not a neutral-voltage sensor. Surge protection requires its own coordinated design. Physical PE/bonding is outside this simplified power-path diagram and must not be omitted from a real assembly.

| Trigger / failure | Current software demonstration | Production design question and evidence |
| --- | --- | --- |
| Arc-like fixture | Y04 virtual lockout | Actual sensing bandwidth, algorithm/dataset, nuisance response and applicable protective-device validation |
| Mains residual event | Entire virtual bank locks out | Independent certified residual-current protection; no channel localization from one CBCT |
| Sustained overvoltage | Scripted bank lockout | Isolated voltage inputs and appropriate independent protection; relay is not surge suppression |
| Short circuit | Not physically simulated | MCB/relay coordination and complete-assembly prospective-fault rating |
| Relay welded closed | Not detected by this app | Contact-state/current feedback, failed-actuator detection and independent clearing path |
| Controller loses power | Browser cannot prove hardware state | Bistable contacts may retain state; independent protective functions must remain effective |
| Telemetry/communications lost | App has no real telemetry link | Stale-data detection, conservative control policy, local control and event integrity |
| CT open/disconnected/saturated | Not modeled as a real sensor | Burden/secondary protection, plausible-signal checks and calibration for selected sensor type |
| Grid/inverter transfer failure | Outage is a logical source state | Rated break-before-make/interlocking, no unintended backfeed, neutral/earthing arrangement |
| Low SOC or inverter overload | Runtime reserve/overload indication | Actual BMS/inverter behavior, load inrush, source protection and shedding response |
| Door/service work | Physical form model remains unpowered | All energy sources isolated and proved dead by a competent person for real equipment |

## Component decision sheet

Before claiming a production design, fill one row per selected reference part: manufacturer/model, datasheet link/date, dimensions including terminals/toggle, mounting geometry, current/voltage rating, load category, fault coordination reference, losses, temperature/environment, connection type and status. The current generic 18 × 85 × 73 mm MCB and 18 × 78 × 62 mm relay envelopes are assumptions. No substitution is approved by matching dimensions alone.

For the digital stack, the declared mock envelopes remain DB 480 × 860 × 145, inverter 480 × 440 × 175 and battery 480 × 500 × 190, with two 20 mm visual gaps. Stack height is 1,840 mm; top 2,020 mm AFF above 180 mm floor clearance. They demonstrate integration proportions. They do not establish that a particular 10 kW inverter or 10.24 kWh battery fits or that a wall supports its mass. Keep actual heavy equipment out of the physical form-model build.

Primary scope sources: [IEC 61439-3](https://webstore.iec.ch/en/publication/68496), [IEC 62020-1](https://webstore.iec.ch/en/publication/34061), [IEC 62606](https://webstore.iec.ch/en/publication/7248). No electrical test is marked complete by this review.
