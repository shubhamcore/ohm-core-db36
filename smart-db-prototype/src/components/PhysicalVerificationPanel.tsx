import { useState } from 'react';
import { assessBuild, BUILD_CHECKS, depthBudget, emptyMeasurements, planCutList, type BuildCheckId, type BuildMeasurements } from '../data/physicalVerification';

export function PhysicalVerificationPanel() {
  const [thickness, setThickness] = useState(12);
  const [componentHeight, setComponentHeight] = useState(0);
  const [measurements, setMeasurements] = useState<BuildMeasurements>(emptyMeasurements);
  const [checks, setChecks] = useState<Partial<Record<BuildCheckId, boolean>>>({});
  const result = assessBuild(measurements, checks);
  const plan = Number.isFinite(thickness) && thickness > 0 && thickness < 60 ? planCutList(thickness) : null;
  const budget = depthBudget(Number.isFinite(componentHeight) && componentHeight >= 0 ? componentHeight : 0, plan ? thickness : 12);
  const labels: [keyof BuildMeasurements, string][] = [
    ['width', 'Measured outside width (mm)'], ['height', 'Measured outside height (mm)'], ['depth', 'Measured outside depth (mm)'],
    ['doorInside', 'Rear inner face to nearest closed-door internal feature (mm)'], ['highestProjection', 'Rear inner face to highest fixed internal projection (mm)'],
    ['doorUncertainty', 'Door-plane measurement uncertainty (±mm)'], ['projectionUncertainty', 'Projection measurement uncertainty (±mm)'], ['swing', 'Measured opening angle (degrees)'],
  ];
  const download = () => {
    const data = { schemaVersion: 1, recordType: 'team-reported physical form-model worksheet', createdAt: new Date().toISOString(), measurements, checks, assessment: result, electricalCertification: false };
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
    const link = document.createElement('a'); link.href = url; link.download = 'physical-model-worksheet.json'; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  return <details className="rounded-xl border border-cyan-800 bg-slate-900/70 p-4">
    <summary className="cursor-pointer text-sm font-bold text-cyan-300">Physical prototype: cut list, depth check and verification worksheet</summary>
    <div className="mt-4 space-y-5 text-sm text-slate-300">
      <p>Build a non-energized form model. Planning values below are assumptions; enter actual measurements separately. This worksheet stays in this tab until downloaded and resets when the page reloads.</p>
      <div className="flex flex-wrap gap-3 text-xs">
        <a className="rounded border border-cyan-700 px-3 py-2 text-cyan-300" href="./assets/physical_kit/PHYSICAL_BUILD_AND_VERIFICATION.pdf" download>Printable build and verification guide</a>
        <a className="rounded border border-slate-600 px-3 py-2" href="./assets/physical_kit/README.md" download>Physical kit instructions</a>
        <a className="rounded border border-slate-600 px-3 py-2" href="./assets/physical_kit/physical_layout_1to1.svg" download>1:1 model placement sheet</a>
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <section className="rounded-lg border border-slate-700 p-4">
          <h3 className="font-semibold text-white">Carpenter cut list · 480 × 860 × 145 mm target</h3>
          <label className="mt-3 block text-xs">Actual plywood thickness (mm)
            <input aria-label="Planning plywood thickness" type="number" min="1" max="59" step="0.1" value={thickness} onChange={e => setThickness(Number(e.target.value))} className="ml-3 w-20 rounded bg-slate-950 p-2" />
          </label>
          {plan ? <div className="mt-3 overflow-x-auto"><table className="w-full text-left text-xs"><thead><tr><th>Part</th><th>Qty</th><th>Cut face (mm)</th></tr></thead><tbody>{plan.parts.map(p => <tr key={p.part} className="border-t border-slate-700"><td className="py-2">{p.part}</td><td>{p.quantity}</td><td>{p.a} × {Number(p.b.toFixed(2))}</td></tr>)}</tbody></table><p className="mt-2 text-xs text-slate-400">All parts use the entered stock. Assumes a 2.5 mm overlay cover and 1 mm cover-to-door gap. Wall depth {plan.wallDepth.toFixed(1)} mm. Hardware projections and kerf must be measured.</p></div> : <p className="mt-3 text-amber-300">Enter a valid stock thickness.</p>}
        </section>
        <section className="rounded-lg border border-slate-700 p-4">
          <h3 className="font-semibold text-white">Depth sensitivity · planning example</h3>
          <label className="mt-3 block text-xs">Height of components above the PCB card (mm)
            <input aria-label="Planning PCB component height" type="number" min="0" step="0.1" value={componentHeight} onChange={e => setComponentHeight(Number(e.target.value))} className="ml-3 w-20 rounded bg-slate-950 p-2" />
          </label>
          <p className="mt-3">Calculated nominal gap: <strong className={budget.nominalGap >= 2 ? 'text-emerald-300' : 'text-rose-300'}>{budget.nominalGap.toFixed(1)} mm</strong></p>
          <p className="mt-2 text-xs text-slate-400">{plan ? thickness : 12} mm rear + {plan ? thickness : 12} mm door; 18 mm support + 1.6 mm card + entered component height + 3 mm gap + 2 mm barrier + 5 mm spacer + 7.5 mm rail + 73 mm device projection. The 73 mm value is an assumption, not a selected-device guarantee. Populated PCBs may invalidate the 145 mm envelope.</p>
        </section>
      </div>
      <section>
        <h3 className="font-semibold text-white">Actual model measurements · leave blank until built</h3>
        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">{labels.map(([key, label]) => <label key={key} className="text-xs">{label}<input type="number" step="0.1" value={measurements[key]} onChange={e => setMeasurements(prev => ({ ...prev, [key]: e.target.value }))} className="mt-1 block w-full rounded border border-slate-700 bg-slate-950 p-2" /></label>)}</div>
        <p className="mt-3 text-xs">Conservative gap = measured door plane − highest projection − both uncertainties. Model target: ≥2 mm, outside dimensions within ±2 mm, swing 105–115°. These are exhibition acceptance criteria chosen for this plan, not electrical standards.</p>
        <output aria-live="polite" className="mt-3 block rounded bg-slate-950 p-3 font-mono text-xs" data-testid="physical-result">{result.status.split('_').join(' ')} · conservative gap: {result.lowerGap === null ? 'not measured' : `${result.lowerGap.toFixed(1)} mm`} · {result.checked}/{result.total} checks</output>
      </section>
      <div className="grid gap-3 sm:grid-cols-2">{BUILD_CHECKS.map(([id, label]) => <label key={id} className="flex items-start gap-2 text-xs"><input type="checkbox" checked={!!checks[id]} onChange={e => setChecks(prev => ({ ...prev, [id]: e.target.checked }))} />{label}</label>)}</div>
      <div className="flex flex-wrap items-center gap-3"><button onClick={download} className="rounded bg-cyan-600 px-4 py-2 text-xs font-bold text-white">Download physical worksheet</button><p className="text-xs text-slate-400">Ready for team review means the entries are complete; it does not authenticate a build, confer certification or assign a jury score.</p></div>
    </div>
  </details>;
}
