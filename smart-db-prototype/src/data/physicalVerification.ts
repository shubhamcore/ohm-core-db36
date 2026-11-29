// Exhibition-model criteria chosen by this team, not electrical-code limits.
export const BUILD_TARGET = { width: 480, height: 860, depth: 145, tolerance: 2, minimumGap: 2 } as const;
export const BUILD_CHECKS = [
  ['unpowered', 'Model has no mains, inverter, PV or battery power connection'],
  ['inventory', '1 incomer, 36 MCB positions, 36 relay positions, 3 PCB cards and 41 CT positions counted'],
  ['pcb', 'All three PCB cards measured 240 × 192 mm and can be removed'],
  ['routing', 'Dummy wiring is labelled, retained and clear of hinges, latch and sharp edges'],
  ['cycles', 'Door completed 20 open/close cycles without rubbing, pinch or loose fittings'],
  ['access', 'One phase and its PCB can be accessed with the model unpowered'],
  ['stability', 'Adult/carpenter checked the exhibition stand or fixing for the actual empty-model load'],
  ['display', 'Status labels are readable from 1 m and the controls remain accessible'],
  ['stack', 'Digital inverter/battery stack, module spacing assumptions and cable paths reviewed'],
  ['photos', 'Dated photographs and an uncut door/service demonstration video saved'],
] as const;

export type BuildCheckId = typeof BUILD_CHECKS[number][0];
export interface BuildMeasurements {
  width: string; height: string; depth: string;
  doorInside: string; highestProjection: string;
  doorUncertainty: string; projectionUncertainty: string;
  swing: string;
}
export const emptyMeasurements = (): BuildMeasurements => ({ width: '', height: '', depth: '', doorInside: '', highestProjection: '', doorUncertainty: '', projectionUncertainty: '', swing: '' });

export function planCutList(thickness = 12, cover = 2.5, doorGap = 1) {
  if (![thickness, cover, doorGap].every(Number.isFinite) || thickness <= 0 || cover < 0 || doorGap < 0)
    throw new Error('Use finite positive stock thickness and nonnegative cover/gap.');
  const wallDepth = 145 - 2 * thickness - cover - doorGap;
  const crossWidth = 480 - 2 * thickness;
  if (wallDepth <= 0 || crossWidth <= 0 || 860 - 2 * thickness <= 0) throw new Error('Stock does not fit the proposed envelope.');
  return { wallDepth, innerWidth: crossWidth, innerHeight: 860 - 2 * thickness,
    parts: [
      { part: 'Rear panel', quantity: 1, a: 480, b: 860, thickness },
      { part: 'Overlay door', quantity: 1, a: 480, b: 860, thickness },
      { part: 'Side walls', quantity: 2, a: 860, b: wallDepth, thickness },
      { part: 'Top / bottom between side walls', quantity: 2, a: crossWidth, b: wallDepth, thickness },
    ] };
}

export function depthBudget(componentHeight = 0, stockThickness = 12) {
  // Example: printed support 18 + card 1.6 + component height + 3 gap + 2 shield
  // + 5 rail spacer + 7.5 rail + 73 device, all measured from rear inner face.
  if (!Number.isFinite(componentHeight) || componentHeight < 0) throw new Error('Component height must be nonnegative.');
  const projection = 18 + 1.6 + componentHeight + 3 + 2 + 5 + 7.5 + 73;
  if (!Number.isFinite(stockThickness) || stockThickness <= 0) throw new Error('Stock thickness must be positive.');
  const doorInside = 145 - 2 * stockThickness;
  return { projection, doorInside, nominalGap: doorInside - projection };
}

function measured(value: string) {
  if (!value.trim()) return null;
  const n = Number(value);
  return Number.isFinite(n) ? n : null;
}

export function assessBuild(values: BuildMeasurements, checks: Partial<Record<BuildCheckId, boolean>>) {
  const parsed = Object.fromEntries(Object.entries(values).map(([key, value]) => [key, measured(value)])) as Record<keyof BuildMeasurements, number | null>;
  const complete = Object.values(parsed).every(n => n !== null);
  const dimensions = (['width', 'height', 'depth'] as const).every(key => parsed[key] !== null && Math.abs(parsed[key]! - BUILD_TARGET[key]) <= BUILD_TARGET.tolerance);
  const valid = complete && parsed.width! > 0 && parsed.height! > 0 && parsed.depth! > 0 && parsed.doorInside! > 0 && parsed.doorInside! < parsed.depth! && parsed.highestProjection! > 0 && parsed.doorUncertainty! > 0 && parsed.projectionUncertainty! > 0 && parsed.swing! > 0 && parsed.swing! <= 180;
  const gap = valid ? parsed.doorInside! - parsed.highestProjection! : null;
  const lowerGap = gap === null ? null : gap - parsed.doorUncertainty! - parsed.projectionUncertainty!;
  const fit = valid && dimensions && lowerGap! >= BUILD_TARGET.minimumGap && parsed.swing! >= 105 && parsed.swing! <= 115;
  const checked = BUILD_CHECKS.filter(([id]) => checks[id] === true).length;
  const status = !complete ? 'incomplete' : !fit ? 'rework' : checked === BUILD_CHECKS.length ? 'ready_for_team_review' : 'checks_pending';
  return { status, complete, valid, dimensions, gap, lowerGap, fit, checked, total: BUILD_CHECKS.length,
    scope: 'Team-reported non-energized form-model checks; not independent physical verification or electrical certification.' };
}
