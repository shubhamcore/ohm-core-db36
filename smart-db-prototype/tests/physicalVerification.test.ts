import test from 'node:test';
import assert from 'node:assert/strict';
import { assessBuild, BUILD_CHECKS, depthBudget, emptyMeasurements, planCutList } from '../src/data/physicalVerification';

const completeChecks = Object.fromEntries(BUILD_CHECKS.map(([key]) => [key, true]));
// Synthetic test values only; these are not measurements of the team's prototype.
const example = () => ({ width: '480', height: '860', depth: '145', doorInside: '121', highestProjection: '110.1', doorUncertainty: '1', projectionUncertainty: '1', swing: '110' });

test('cut list closes the 145 mm envelope and fits top/bottom between sides', () => {
  for (const t of [11.5, 12, 13, 15]) {
    const plan = planCutList(t);
    assert.equal(plan.wallDepth + 2*t + 2.5 + 1, 145);
    assert.equal(plan.innerWidth + 2*t, 480);
    assert.equal(plan.innerHeight + 2*t, 860);
  }
});
test('invalid or impossible construction inputs are rejected', () => {
  for (const t of [0, -1, NaN, Infinity, 100]) assert.throws(() => planCutList(t));
  assert.throws(() => planCutList(12, -2));
});
test('flat-card fit is a planning example; populated-board sensitivity exposes a clash', () => {
  assert.ok(Math.abs(depthBudget().nominalGap - 10.9) < 1e-8);
  assert.ok(Math.abs(depthBudget(14).nominalGap + 3.1) < 1e-8);
  assert.ok(Math.abs(depthBudget(0, 13).nominalGap - 8.9) < 1e-8);
});
test('an empty record cannot pass even if every checkbox is ticked', () => {
  const a = assessBuild(emptyMeasurements(), completeChecks);
  assert.equal(a.status, 'incomplete'); assert.equal(a.fit, false);
});
test('measured fit subtracts both uncertainties and waits for inspections', () => {
  const a = assessBuild(example(), {});
  assert.ok(Math.abs(a.lowerGap! - 8.9) < 1e-8);
  assert.equal(a.status, 'checks_pending');
  assert.equal(assessBuild(example(), completeChecks).status, 'ready_for_team_review');
});
test('nominal clearance cannot hide uncertainty crossing the 2 mm project threshold', () => {
  assert.equal(assessBuild({ ...example(), highestProjection: '118' }, completeChecks).status, 'rework');
});
test('impossible door datum and zero/negative uncertainty never pass', () => {
  for (const values of [{ doorInside: '200' }, { doorUncertainty: '0' }, { projectionUncertainty: '-1' }, { width: 'Infinity' }])
    assert.notEqual(assessBuild({ ...example(), ...values }, completeChecks).status, 'ready_for_team_review');
});
test('outside dimensions and swing remain physical review gates', () => {
  for (const values of [{ width: '483' }, { depth: '148' }, { swing: '100' }, { swing: '180' }])
    assert.equal(assessBuild({ ...example(), ...values }, completeChecks).status, 'rework');
});
