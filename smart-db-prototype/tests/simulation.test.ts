import test from 'node:test';
import assert from 'node:assert/strict';
import { INITIAL_CHANNELS } from '../src/data/dbSpec';
import { applyScenario, backupEstimate, freshChannels, neutralCurrent, phaseMetrics, toggleRelay, totalLoad } from '../src/data/simulation';

test('fixture has 36 unique circuits and 12 per phase', () => {
  assert.equal(new Set(INITIAL_CHANNELS.map(c => c.id)).size, 36);
  for (const p of ['R', 'Y', 'B']) assert.equal(INITIAL_CHANNELS.filter(c => c.phase === p).length, 12);
  assert.ok(INITIAL_CHANNELS.every(c => c.pf > 0 && c.pf <= 1));
});
test('reset creates independent mutable copies', () => {
  const a = freshChannels(); a[0].mcbOn = false;
  assert.equal(freshChannels()[0].mcbOn, true);
});
test('fixture total is 12,126 W; critical and essential retain 2,046 W after triage', () => {
  assert.equal(totalLoad(INITIAL_CHANNELS), 12126);
  assert.equal(totalLoad(applyScenario(freshChannels(), 'grid_outage')), 2046);
});
test('Y04 fault cannot be reclosed by relay command', () => {
  const fault = applyScenario(freshChannels(), 'arc_fault');
  assert.equal(totalLoad(fault), 10276);
  assert.equal(toggleRelay(fault, 'Y04', 'arc_fault').find(c => c.id === 'Y04')?.relayState, 'FAULT_ISOLATED');
});
test('outage and scenario changes retain existing fault latches and manual OFF states', () => {
  const manual = toggleRelay(freshChannels(), 'R01', 'nominal');
  const fault = applyScenario(manual, 'arc_fault');
  const outage = applyScenario(fault, 'grid_outage');
  assert.equal(outage.find(c => c.id === 'Y04')?.relayState, 'FAULT_ISOLATED');
  assert.equal(outage.find(c => c.id === 'R01')?.relayState, 'OPEN');
});
test('outage blocks sheddable reclosure but allows healthy essential control', () => {
  const outage = applyScenario(freshChannels(), 'grid_outage');
  assert.equal(toggleRelay(outage, 'R03', 'grid_outage').find(c => c.id === 'R03')?.relayState, 'SHED');
  assert.equal(toggleRelay(outage, 'R04', 'grid_outage').find(c => c.id === 'R04')?.relayState, 'OPEN');
});
test('an open MCB prevents relay reclosure', () => {
  const channels = freshChannels(); channels[0].mcbOn = false; channels[0].relayState = 'OPEN';
  assert.equal(toggleRelay(channels, 'R01', 'nominal')[0].relayState, 'OPEN');
});
test('mains residual event locks entire bank; outgoing fault origin is not inferred', () => {
  const channels = applyScenario(freshChannels(), 'earth_leakage');
  assert.ok(channels.every(c => c.relayState === 'FAULT_ISOLATED'));
  assert.equal(totalLoad(channels), 0);
});
test('overvoltage bank lockout survives further arc injection', () => {
  const channels = applyScenario(applyScenario(freshChannels(), 'surge_imbalance'), 'arc_fault');
  assert.ok(channels.every(c => c.relayState === 'FAULT_ISOLATED'));
});
test('only explicit demo reset clears latches and restores fixture', () => {
  assert.deepEqual(applyScenario(applyScenario(freshChannels(), 'earth_leakage'), 'nominal'), INITIAL_CHANNELS);
});
test('battery estimate includes 15% reserve, conversion loss and 35 W idle', () => {
  const e = backupEstimate(2046, 92);
  assert.ok(Math.abs(e.usableWh - 7884.8) < 1e-6);
  assert.ok(Math.abs(e.hours! - 3.4905) < 0.001);
});
test('SOC at or below reserve provides zero autonomy even with abundant PV', () => {
  assert.equal(backupEstimate(1000, 15).hours, 0);
  assert.equal(backupEstimate(1000, 0, 8000).hours, 0);
});
test('PV affects battery draw; coverage is labelled without an invented finite cap', () => {
  assert.ok(backupEstimate(2046, 92, 500).hours! > backupEstimate(2046, 92).hours!);
  assert.equal(backupEstimate(2046, 92, 3800).hours, null);
});
test('no-load estimate includes idle draw; SOC is clamped', () => {
  assert.ok(Number.isFinite(backupEstimate(0, 92).hours));
  assert.equal(backupEstimate(1000, 110).usableWh, backupEstimate(1000, 100).usableWh);
});
test('phase current uses PF and neutral uses current phasors', () => {
  const fixture = freshChannels().slice(0, 1).map(c => ({ ...c, baseWatts: 1840, pf: 0.8 }));
  assert.ok(Math.abs(phaseMetrics(fixture, 'R').amps - 10) < 1e-9);
  assert.ok(Math.abs(neutralCurrent(fixture) - 10) < 1e-9);
});
test('balanced identical three-phase loads cancel fundamental neutral current', () => {
  const fixture = (['R', 'Y', 'B'] as const).map((phase, i) => ({ ...freshChannels()[i], phase, baseWatts: 1840, pf: 0.8 }));
  assert.ok(neutralCurrent(fixture) < 1e-9);
});

test('initial grid load exceeds the modeled inverter rating; no fictitious backup runtime', () => {
  const e = backupEstimate(12126, 92); assert.equal(e.overload, true); assert.equal(e.hours, 0);
});

test('island source remains authoritative after a later fault fixture', () => {
  let channels = applyScenario(freshChannels(), 'grid_outage');
  channels = applyScenario(channels, 'arc_fault');
  // An already manually open discretionary circuit must not reclose on backup.
  channels = channels.map(c => c.id === 'R03' ? { ...c, relayState: 'OPEN' } : c);
  assert.equal(toggleRelay(channels, 'R03', 'arc_fault', true).find(c => c.id === 'R03')?.relayState, 'OPEN');
});
