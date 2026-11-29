export type PhaseId = 'R' | 'Y' | 'B';
export type PriorityTier = 'CRITICAL' | 'ESSENTIAL' | 'SHEDDABLE';
export type RelayState = 'CLOSED' | 'OPEN' | 'FAULT_ISOLATED' | 'SHED';
export type ScenarioId = 'nominal' | 'arc_fault' | 'earth_leakage' | 'grid_outage' | 'surge_imbalance';

export interface CircuitChannel {
  id: string;        // e.g. R01 .. B12
  index: number;     // 1 .. 36
  phase: PhaseId;
  slotInPhase: number; // 1 .. 12
  name: string;
  appliance: string;
  mcbRatingA: number;
  baseWatts: number;
  pf: number;
  priority: PriorityTier;
  relayState: RelayState;
  mcbOn: boolean;
  tempC: number;
  leakageMa: number;
  arcScore: number;  // 0..100
  ctId: string;      // CT-01 .. CT-36
}

export interface AuditEvent {
  id: string;
  time: string;
  severity: 'INFO' | 'WARN' | 'CRITICAL' | 'ACTION';
  title: string;
  detail: string;
  channelId?: string;
}

export const INITIAL_CHANNELS: CircuitChannel[] = [
  // PHASE R (L1) - CH 01..12
  { id: 'R01', index: 1, phase: 'R', slotInPhase: 1, name: 'Foyer & Corridor LEDs', appliance: 'Lighting Array (Smart LED)', mcbRatingA: 6, baseWatts: 110, pf: 0.96, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 31.2, leakageMa: 0.4, arcScore: 2, ctId: 'CT-01' },
  { id: 'R02', index: 2, phase: 'R', slotInPhase: 2, name: 'Fiber Router & NAS Rack', appliance: 'Network & Home Server', mcbRatingA: 6, baseWatts: 85, pf: 0.98, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.8, leakageMa: 0.5, arcScore: 1, ctId: 'CT-02' },
  { id: 'R03', index: 3, phase: 'R', slotInPhase: 3, name: 'Living Room Split AC 1.5T', appliance: 'Inverter HVAC Compressor', mcbRatingA: 20, baseWatts: 1380, pf: 0.94, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 36.5, leakageMa: 1.8, arcScore: 6, ctId: 'CT-03' },
  { id: 'R04', index: 4, phase: 'R', slotInPhase: 4, name: 'Living Sockets & TV Wall', appliance: 'OLED TV + Soundbar', mcbRatingA: 16, baseWatts: 240, pf: 0.93, priority: 'ESSENTIAL', relayState: 'CLOSED', mcbOn: true, tempC: 32.1, leakageMa: 0.9, arcScore: 3, ctId: 'CT-04' },
  { id: 'R05', index: 5, phase: 'R', slotInPhase: 5, name: 'Kitchen Double-Door Fridge', appliance: 'Inverter Refrigerator', mcbRatingA: 16, baseWatts: 165, pf: 0.91, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 32.4, leakageMa: 1.1, arcScore: 4, ctId: 'CT-05' },
  { id: 'R06', index: 6, phase: 'R', slotInPhase: 6, name: 'Induction Hob Zone A', appliance: '2.2 kW Induction Cooktop', mcbRatingA: 20, baseWatts: 1120, pf: 0.97, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 37.8, leakageMa: 1.4, arcScore: 5, ctId: 'CT-06' },
  { id: 'R07', index: 7, phase: 'R', slotInPhase: 7, name: 'Kitchen Chimney & Purifier', appliance: 'RO + BLDC Exhaust Hood', mcbRatingA: 10, baseWatts: 95, pf: 0.95, priority: 'ESSENTIAL', relayState: 'CLOSED', mcbOn: true, tempC: 31.0, leakageMa: 0.6, arcScore: 2, ctId: 'CT-07' },
  { id: 'R08', index: 8, phase: 'R', slotInPhase: 8, name: 'Home Office Dual Monitors', appliance: 'Workstation Dock + UPS', mcbRatingA: 16, baseWatts: 290, pf: 0.97, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 32.8, leakageMa: 1.0, arcScore: 3, ctId: 'CT-08' },
  { id: 'R09', index: 9, phase: 'R', slotInPhase: 9, name: 'Balcony Decorative Lights', appliance: 'Exterior Accent Strip', mcbRatingA: 6, baseWatts: 45, pf: 0.92, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 29.8, leakageMa: 0.3, arcScore: 2, ctId: 'CT-09' },
  { id: 'R10', index: 10, phase: 'R', slotInPhase: 10, name: 'Dining Ceiling Fans (×2)', appliance: 'BLDC Ceiling Fans', mcbRatingA: 10, baseWatts: 68, pf: 0.95, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.2, leakageMa: 0.4, arcScore: 1, ctId: 'CT-10' },
  { id: 'R11', index: 11, phase: 'R', slotInPhase: 11, name: 'Microwave & Convection Oven', appliance: 'Kitchen Heating Load', mcbRatingA: 16, baseWatts: 420, pf: 0.98, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 34.0, leakageMa: 1.2, arcScore: 5, ctId: 'CT-11' },
  { id: 'R12', index: 12, phase: 'R', slotInPhase: 12, name: 'CCTV Security & Door Lock', appliance: 'PoE NVR + Smart Latch', mcbRatingA: 6, baseWatts: 55, pf: 0.98, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.4, leakageMa: 0.3, arcScore: 1, ctId: 'CT-12' },

  // PHASE Y (L2) - CH 13..24
  { id: 'Y01', index: 13, phase: 'Y', slotInPhase: 1, name: 'Master Bedroom Lighting', appliance: 'Tunable LED Coves', mcbRatingA: 6, baseWatts: 75, pf: 0.96, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.9, leakageMa: 0.3, arcScore: 2, ctId: 'CT-13' },
  { id: 'Y02', index: 14, phase: 'Y', slotInPhase: 2, name: 'Master Bedroom Split AC', appliance: '1.5T Inverter Split AC', mcbRatingA: 20, baseWatts: 1240, pf: 0.94, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 36.1, leakageMa: 1.7, arcScore: 5, ctId: 'CT-14' },
  { id: 'Y03', index: 15, phase: 'Y', slotInPhase: 3, name: 'Master Bedside & Medical', appliance: 'Chargers + CPAP Backup', mcbRatingA: 10, baseWatts: 62, pf: 0.95, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.6, leakageMa: 0.5, arcScore: 2, ctId: 'CT-15' },
  { id: 'Y04', index: 16, phase: 'Y', slotInPhase: 4, name: 'Master Bath Storage Geyser', appliance: '2.0 kW Immersion Heater', mcbRatingA: 16, baseWatts: 1850, pf: 1.00, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 41.2, leakageMa: 2.1, arcScore: 8, ctId: 'CT-16' },
  { id: 'Y05', index: 17, phase: 'Y', slotInPhase: 5, name: 'Guest Bedroom AC 1.0T', appliance: 'Inverter Split AC', mcbRatingA: 16, baseWatts: 0, pf: 0.95, priority: 'SHEDDABLE', relayState: 'OPEN', mcbOn: true, tempC: 28.4, leakageMa: 0.0, arcScore: 0, ctId: 'CT-17' },
  { id: 'Y06', index: 18, phase: 'Y', slotInPhase: 6, name: 'Guest Room Lights & Fan', appliance: 'LED + BLDC Fan', mcbRatingA: 10, baseWatts: 48, pf: 0.95, priority: 'ESSENTIAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.1, leakageMa: 0.3, arcScore: 1, ctId: 'CT-18' },
  { id: 'Y07', index: 19, phase: 'Y', slotInPhase: 7, name: 'Dishwasher Heater Cycle', appliance: 'Kitchen Dishwasher', mcbRatingA: 16, baseWatts: 340, pf: 0.97, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 33.4, leakageMa: 1.3, arcScore: 4, ctId: 'CT-19' },
  { id: 'Y08', index: 20, phase: 'Y', slotInPhase: 8, name: 'Study / Kids Room Sockets', appliance: 'Desk Lamp + Laptop', mcbRatingA: 16, baseWatts: 135, pf: 0.96, priority: 'ESSENTIAL', relayState: 'CLOSED', mcbOn: true, tempC: 31.3, leakageMa: 0.6, arcScore: 2, ctId: 'CT-20' },
  { id: 'Y09', index: 21, phase: 'Y', slotInPhase: 9, name: 'Exhaust Fans (Baths 1 & 2)', appliance: 'Ventilation Blowers', mcbRatingA: 6, baseWatts: 42, pf: 0.90, priority: 'ESSENTIAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.2, leakageMa: 0.4, arcScore: 2, ctId: 'CT-21' },
  { id: 'Y10', index: 22, phase: 'Y', slotInPhase: 10, name: 'Smart Home Hub & Zigbee', appliance: 'Automation Bridge', mcbRatingA: 6, baseWatts: 22, pf: 0.98, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 29.9, leakageMa: 0.2, arcScore: 1, ctId: 'CT-22' },
  { id: 'Y11', index: 23, phase: 'Y', slotInPhase: 11, name: 'Master Wardrobe Dehumidifier', appliance: 'Peltier / Compressor Dryer', mcbRatingA: 10, baseWatts: 115, pf: 0.92, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 31.8, leakageMa: 0.7, arcScore: 3, ctId: 'CT-23' },
  { id: 'Y12', index: 24, phase: 'Y', slotInPhase: 12, name: 'Corridor Smoke & Gas Sensors', appliance: 'Life-Safety Alarm Loop', mcbRatingA: 6, baseWatts: 18, pf: 0.99, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 29.7, leakageMa: 0.2, arcScore: 0, ctId: 'CT-24' },

  // PHASE B (L3) - CH 25..36
  { id: 'B01', index: 25, phase: 'B', slotInPhase: 1, name: 'Kids Bedroom Split AC', appliance: '1.2T Inverter Split AC', mcbRatingA: 20, baseWatts: 960, pf: 0.94, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 35.4, leakageMa: 1.5, arcScore: 4, ctId: 'CT-25' },
  { id: 'B02', index: 26, phase: 'B', slotInPhase: 2, name: 'Kids Room Lights & Fan', appliance: 'LED + BLDC Fan', mcbRatingA: 10, baseWatts: 64, pf: 0.95, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.5, leakageMa: 0.4, arcScore: 1, ctId: 'CT-26' },
  { id: 'B03', index: 27, phase: 'B', slotInPhase: 3, name: 'EV Wallbox Charger (L3)', appliance: '3.3 kW EVSE Slow/Med', mcbRatingA: 32, baseWatts: 1620, pf: 0.99, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 39.6, leakageMa: 2.3, arcScore: 3, ctId: 'CT-27' },
  { id: 'B04', index: 28, phase: 'B', slotInPhase: 4, name: 'Guest Bath Geyser 15L', appliance: '1.5 kW Storage Heater', mcbRatingA: 16, baseWatts: 0, pf: 1.00, priority: 'SHEDDABLE', relayState: 'OPEN', mcbOn: true, tempC: 28.9, leakageMa: 0.0, arcScore: 0, ctId: 'CT-28' },
  { id: 'B05', index: 29, phase: 'B', slotInPhase: 5, name: 'Utility Front-Load Washer', appliance: 'Washer Drum Heater + Motor', mcbRatingA: 16, baseWatts: 780, pf: 0.91, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 35.0, leakageMa: 2.4, arcScore: 6, ctId: 'CT-29' },
  { id: 'B06', index: 30, phase: 'B', slotInPhase: 6, name: 'Utility Heat-Pump Dryer', appliance: '700W Condenser Dryer', mcbRatingA: 16, baseWatts: 210, pf: 0.93, priority: 'SHEDDABLE', relayState: 'CLOSED', mcbOn: true, tempC: 32.0, leakageMa: 1.1, arcScore: 3, ctId: 'CT-30' },
  { id: 'B07', index: 31, phase: 'B', slotInPhase: 7, name: 'Domestic Water Booster Pump', appliance: '0.5 HP Hydro-Pneumatic', mcbRatingA: 16, baseWatts: 190, pf: 0.87, priority: 'ESSENTIAL', relayState: 'CLOSED', mcbOn: true, tempC: 32.5, leakageMa: 1.4, arcScore: 5, ctId: 'CT-31' },
  { id: 'B08', index: 32, phase: 'B', slotInPhase: 8, name: 'Lift Lobby / Intercom Feed', appliance: 'Video Door Phone + Bell', mcbRatingA: 6, baseWatts: 24, pf: 0.98, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 29.8, leakageMa: 0.2, arcScore: 1, ctId: 'CT-32' },
  { id: 'B09', index: 33, phase: 'B', slotInPhase: 9, name: 'Terrace / Staircase Emergency', appliance: 'Egress Lighting', mcbRatingA: 6, baseWatts: 36, pf: 0.96, priority: 'CRITICAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.1, leakageMa: 0.3, arcScore: 1, ctId: 'CT-33' },
  { id: 'B10', index: 34, phase: 'B', slotInPhase: 10, name: 'Kitchen Exhaust & Coffee Dock', appliance: 'Espresso / Kettle Spur', mcbRatingA: 16, baseWatts: 140, pf: 0.99, priority: 'ESSENTIAL', relayState: 'CLOSED', mcbOn: true, tempC: 31.6, leakageMa: 0.6, arcScore: 2, ctId: 'CT-34' },
  { id: 'B11', index: 35, phase: 'B', slotInPhase: 11, name: 'Servant / Utility Room Bay', appliance: 'Light + Fan + Socket', mcbRatingA: 10, baseWatts: 82, pf: 0.95, priority: 'ESSENTIAL', relayState: 'CLOSED', mcbOn: true, tempC: 30.7, leakageMa: 0.5, arcScore: 2, ctId: 'CT-35' },
  { id: 'B12', index: 36, phase: 'B', slotInPhase: 12, name: 'Auxiliary HVAC / Future Spare', appliance: 'Reserved 20A Channel', mcbRatingA: 20, baseWatts: 0, pf: 1.00, priority: 'SHEDDABLE', relayState: 'OPEN', mcbOn: true, tempC: 28.5, leakageMa: 0.0, arcScore: 0, ctId: 'CT-36' },
];

export const BOM_ITEMS = [
  { name: 'Three-Pole Main Incomer MCB (100A, 10kA)', psReq: '1', designQty: '1', dims: '54 × 85 × 73 mm', std: 'IS/IEC 60898-1', placement: 'Zone 0 Top-Left Header + 18mm Neutral Link' },
  { name: 'Single-Pole Outgoing MCBs (6A–32A, 10kA)', psReq: '12 listed; 12/phase remark', designQty: '36 (12×3)*', dims: '18 × 85 × 73 mm ea', std: 'IS/IEC 60898-1', placement: '3 Phase Tiers × 12-way 35mm DIN rail (216mm wide)' },
  { name: 'Single-Pole Bistable Latching Relays (20/32A)', psReq: '36', designQty: '36', dims: '18 × 78 × 62 mm ea', std: 'IEC 61810-1', placement: '1:1 directly below each MCB (0W steady hold power)' },
  { name: 'Phase Intelligence & Telemetry PCBs', psReq: '3 (~46,080 mm²)', designQty: '3', dims: '240 × 192 mm (46,080 mm²)', std: 'IEC 60664-1 / UL94 V-0', placement: 'Rear SELV plane behind 2mm dielectric shield' },
  { name: 'Channel CTs (3 × 12-CT Monoblock Arrays)', psReq: '36 (1/ch)', designQty: '36 (3 Bars)', dims: '224 × 26 × 24 mm/bar', std: 'Class 0.5 target; untested', placement: 'Custom 12-core molded bar aligned @ 18mm pitch' },
  { name: 'Mains Current Transformers (R, Y, B, N)', psReq: '4', designQty: '4', dims: '22 × 28 × 28 mm ea', std: 'Class 0.5 target; untested', placement: 'Zone 0 main incomer conductors downstream of 3P MCB' },
  { name: 'Core Balance Current Transformer (CBCT)', psReq: '1', designQty: '1', dims: '48 mm OD × 22 mm ID', std: 'IEC 62020-1 monitoring target', placement: 'Zone 0 encompassing R+Y+B+N prior to busbar split' },
];

export const SCENARIO_META: Record<ScenarioId, { label: string; badge: string; summary: string; color: string }> = {
  nominal: { label: 'Initial virtual grid', badge: 'DEMO RESET', color: 'emerald',
    summary: 'Synthetic 36-channel fixture. No real CT acquisition, calibration, NILM classifier or hardware protection has been demonstrated.' },
  arc_fault: { label: 'Injected arc-like condition (Y04)', badge: 'VIRTUAL FAULT LATCH', color: 'amber',
    summary: 'A scripted fixture latches Y04 open. The waveform is illustrative. No arc detection accuracy, fire lead time or relay trip latency is measured.' },
  earth_leakage: { label: 'Injected mains residual', badge: 'BANK LOCKOUT · DEMO', color: 'rose',
    summary: 'A 38.4 mA injected mains CBCT event commands all virtual relays open. One CBCT cannot identify B05: that origin is known only to the fixture. Independent certified residual-current protection is required in a production design.' },
  grid_outage: { label: 'Grid outage and load shedding', badge: 'OUTAGE · MODEL', color: 'cyan',
    summary: 'Currently closed SHEDDABLE circuits open; manual and fault states persist. The header and stack use the same battery model. Solar and SOC can be varied in the stack tab.' },
  surge_imbalance: { label: 'Injected 268 V overvoltage', badge: 'BANK LOCKOUT · DEMO', color: 'orange',
    summary: 'Voltage sensing, rather than the neutral-current CT, would detect L-N overvoltage. All virtual relays latch open. A slow relay cannot substitute for a coordinated surge protective device.' },
};
