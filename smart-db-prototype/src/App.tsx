import React, { lazy, Suspense, useMemo, useState } from 'react';
import {
  AuditEvent,
  CircuitChannel,
  ScenarioId,
} from './data/dbSpec';
import { applyScenario, backupEstimate, formatHours, freshChannels, totalLoad, toggleRelay } from './data/simulation';
import { TwinErrorBoundary } from './components/TwinErrorBoundary';
const ThreeTwinCanvas = lazy(() => import('./components/ThreeTwinCanvas').then(m => ({ default: m.ThreeTwinCanvas })));
import { LiveOhmOSLab } from './components/LiveOhmOSLab';
import { StackOrchestratorView } from './components/StackOrchestratorView';
import { BlueprintsSafetyView } from './components/BlueprintsSafetyView';
import { RendersAndFabView } from './components/RendersAndFabView';
import {
  Activity,
  BatteryCharging,
  Box,
  Cpu,
  Download,
  FileText,
  Hammer,
  Layers,
  ShieldCheck,
  Zap,
} from 'lucide-react';

type TabId = 'twin' | 'ohmos' | 'stack' | 'cad' | 'renders';

export function App() {
  const [activeTab, setActiveTab] = useState<TabId>('twin');
  const [channels, setChannels] = useState<CircuitChannel[]>(freshChannels);
  const [scenario, setScenario] = useState<ScenarioId>('nominal');
  const [islanded, setIslanded] = useState(false);
  const [batterySoc, setBatterySoc] = useState<number>(92);
  const [solarWatts, setSolarWatts] = useState<number>(0);
  const [events, setEvents] = useState<AuditEvent[]>([{
    id: 'demo-init', time: 'DEMO', severity: 'INFO',
    title: 'Software demonstration loaded',
    detail: '36 virtual circuits. Readings, temperatures and fault scores are synthetic; no CT, relay or trained detector is connected.',
  }]);

  const pushEvent = (ev: Omit<AuditEvent, 'id' | 'time'>) => {
    const now = new Date();
    const ts = now.toTimeString().slice(0, 8);
    setEvents((prev) => [{ ...ev, id: `${Date.now()}-${Math.random()}`, time: ts }, ...prev.slice(0, 24)]);
  };

  const handleToggleRelay = (id: string) => {
    const current = channels.find(c => c.id === id);
    if (!current) return;
    const updated = toggleRelay(channels, id, scenario, islanded);
    const changed = updated.find(c => c.id === id)!;
    const blocked = changed.relayState === current.relayState;
    setChannels(updated);
    pushEvent({ severity: blocked ? 'WARN' : 'ACTION', channelId: id,
      title: `${id}: ${blocked ? 'relay command blocked' : changed.relayState}`,
      detail: blocked ? 'Fault latch, open MCB or outage shedding prevents reclosure. Reset Demo explicitly clears the demonstration.' : 'Virtual relay state changed. No physical switching command was sent.',
    });
  };

  const handleToggleMcb = (id: string) => {
    const c = channels.find(c => c.id === id);
    if (!c) return;
    setChannels(channels.map(ch => ch.id === id ? { ...ch, mcbOn: !ch.mcbOn } : ch));
    pushEvent({ severity: 'ACTION', channelId: id, title: `${id}: simulated MCB ${c.mcbOn ? 'OFF' : 'ON'}`,
      detail: 'Manual breaker operation represented in software. A fault latch remains active when the virtual MCB is reset.' });
  };

  const handleApplyScenario = (next: ScenarioId) => {
    const updated = applyScenario(channels, next);
    const shedCount = updated.filter((c, i) => c.relayState === 'SHED' && channels[i].relayState === 'CLOSED').length;
    if (next === 'nominal') setIslanded(false);
    if (next === 'grid_outage') setIslanded(true);
    setScenario(next);
    setChannels(updated);
    const explanations: Record<ScenarioId, string> = {
      nominal: 'Explicit demo reset restored the initial fixture and cleared fault latches. This is not automatic hardware reclosure.',
      arc_fault: 'Injected Y04 arc-like fixture; virtual relay latched open. No detector ran and no trip latency or fire prediction was measured.',
      earth_leakage: 'Injected 38.4 mA mains residual. All 36 virtual relays latched open because a mains CBCT cannot identify the outgoing circuit. B05 is known only to the injection fixture. Certified RCD/RCBO protection is a separate hardware requirement.',
      grid_outage: `Grid unavailable; ${shedCount} currently closed sheddable circuits opened. Other manual and fault states retained. Runtime is calculated from load, SOC, reserve and losses.`,
      surge_imbalance: 'Injected 268 V L-N condition requires voltage sensing. A neutral CT measures current, not voltage shift. Bank-wide virtual lockout retained pending explicit demo reset.',
    };
    pushEvent({ severity: next === 'nominal' ? 'INFO' : next === 'grid_outage' ? 'ACTION' : 'CRITICAL',
      title: next === 'nominal' ? 'Demo reset' : `Simulated scenario: ${next.split('_').join(' ')}`,
      detail: explanations[next] });
  };

  const totalWatts = useMemo(
    () =>
      channels.reduce(
        (sum, c) => (c.mcbOn && c.relayState === 'CLOSED' ? sum + c.baseWatts : sum),
        0
      ),
    [channels]
  );

  const activeChannelsCount = useMemo(
    () => channels.filter((c) => c.mcbOn && c.relayState === 'CLOSED').length,
    [channels]
  );

  const backup = backupEstimate(totalWatts, batterySoc, solarWatts);
  const faultCount = channels.filter(c => c.relayState === 'FAULT_ISOLATED').length;

  const exportEvidence = () => {
    const payload = { mode: 'software simulation; not hardware measurements', exportedAt: new Date().toISOString(),
      scenario, islanded, channels, events, totalWatts, batterySoc, solarWatts, backup,
      assumptions: { batteryWh: 10240, reserveSoc: 15, inverterEfficiency: 0.92, inverterIdleW: 35, inverterLimitW: 10000, pv: 'constant DC-side input, no weather forecast' } };
    const url = URL.createObjectURL(new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' }));
    const a = document.createElement('a'); a.href = url; a.download = 'ohm-core-demo-evidence.json'; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  return (
    <div className="min-h-screen bg-[#070B12] text-slate-100">
      {/* Persistent Top Engineering Header */}
      <header className="sticky top-0 z-40 border-b border-slate-800/90 bg-[#070B12]/95 backdrop-blur-md">
        <div className="mx-auto flex max-w-[1600px] flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-emerald-500/40 bg-emerald-500/15 text-emerald-400">
              <Cpu className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-sm font-extrabold tracking-tight text-white">
                  OHM·CORE <span className="text-emerald-400">DB-36</span>
                </span>
                <span className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[10px] font-bold text-cyan-300">
                  SUSTLABS × TECHFEST IITB
                </span>
              </div>
              <div className="text-[11px] text-slate-400">
                480×860×145 mm · 3P 36-Ch Smart DB · 41 CTs · 3×46,080 mm² PCBs · Inverter &amp; ESS Stack
              </div>
            </div>
          </div>

          {/* Live System Telemetry Pills */}
          <div className="flex flex-wrap items-center gap-2 font-mono text-xs">
            <div className="flex items-center gap-1.5 rounded-lg border border-slate-800 bg-slate-900/90 px-2.5 py-1.5">
              <Zap className="h-3.5 w-3.5 text-emerald-400" />
              <span className="text-slate-400">LOAD:</span>
              <span className="font-bold text-white">{(totalWatts / 1000).toFixed(2)} kW</span>
              <span className="text-slate-500">({activeChannelsCount}/36)</span>
            </div>
            <div className="flex items-center gap-1.5 rounded-lg border border-slate-800 bg-slate-900/90 px-2.5 py-1.5">
              <BatteryCharging className="h-3.5 w-3.5 text-cyan-400" />
              <span className="text-slate-400">ESS:</span>
              <span className="font-bold text-cyan-300">{batterySoc}% · {formatHours(backup.hours, backup.overload)}</span>
            </div>
            <div
              className={`flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 font-bold ${
                scenario === 'nominal'
                  ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-300'
                  : islanded
                  ? 'border-cyan-500/40 bg-cyan-500/10 text-cyan-300'
                  : 'border-amber-500/50 bg-amber-500/15 text-amber-300'
              }`}
            >
              <ShieldCheck className="h-3.5 w-3.5" />
              {faultCount > 0 ? `${faultCount} FAULT LATCHED` : scenario === 'nominal'
                ? 'VIRTUAL GRID'
                : islanded
                ? 'BACKUP ISLAND'
                : 'FAULT ISOLATED'}
            </div>
            <a
              href="./assets/SustLabs_SmartDB_Techfest_2026_Deck.pptx"
              download
              className="flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-1.5 font-sans text-xs font-bold text-white shadow transition hover:bg-emerald-500"
            >
              <Download className="h-3.5 w-3.5" /> PPTX Deck
            </a>
          </div>
        </div>

        {/* Navigation Bar */}
        <div className="mx-auto flex max-w-[1600px] gap-1 overflow-x-auto px-4 pb-2">
          {(
            [
              ['twin', '3D Digital Twin & CAD', Box],
              ['ohmos', 'Live Ohm OS & 36-Ch Fault Lab', Activity],
              ['stack', 'Inverter & Battery Stack', Layers],
              ['cad', 'CAD Blueprints, BOM & Safety', FileText],
              ['renders', 'Studio Renders & Fab Kit (STL/SVG)', Hammer],
            ] as [TabId, string, React.ElementType][]
          ).map(([id, label, Icon]) => (
            <button
              key={id}
              onClick={() => setActiveTab(id)}
              className={`flex shrink-0 items-center gap-2 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
                activeTab === id
                  ? 'bg-emerald-500 text-slate-950 shadow-lg shadow-emerald-500/20'
                  : 'text-slate-300 hover:bg-slate-800/80 hover:text-white'
              }`}
            >
              <Icon className="h-3.5 w-3.5" />
              {label}
            </button>
          ))}
        </div>
      </header>

      <div className="mx-auto flex max-w-[1600px] flex-wrap items-center justify-between gap-2 border-b border-slate-800 px-4 py-2 text-xs text-slate-300">
        <p><strong className="text-amber-300">SIMULATION</strong> · Synthetic readings and illustrative CAD. Hardware, IP ratings and protection performance remain unverified.</p>
        <button onClick={exportEvidence} className="rounded border border-slate-600 px-3 py-1 hover:border-emerald-400">Export demo evidence</button>
      </div>
      {/* Main Content Workspace */}
      <main className="mx-auto max-w-[1600px] p-4">
        {activeTab === 'twin' && (
          <TwinErrorBoundary><Suspense fallback={<p className="p-8 text-slate-300">Loading 3D inspection…</p>}>
          <ThreeTwinCanvas
            channels={channels}
            scenario={scenario}
            islanded={islanded}
            totalWatts={totalWatts}
            batterySoc={batterySoc}
            onToggleRelay={handleToggleRelay}
            onToggleMcb={handleToggleMcb}
          />
          </Suspense></TwinErrorBoundary>
        )}

        {activeTab === 'ohmos' && (
          <LiveOhmOSLab
            channels={channels}
            scenario={scenario}
            islanded={islanded}
            events={events}
            onApplyScenario={handleApplyScenario}
            onToggleRelay={handleToggleRelay}
            onToggleMcb={handleToggleMcb}
          />
        )}

        {activeTab === 'stack' && (
          <StackOrchestratorView
            channels={channels}
            scenario={scenario}
            islanded={islanded}
            totalWatts={totalWatts}
            batterySoc={batterySoc}
            solarWatts={solarWatts}
            onSetSolarWatts={setSolarWatts}
            onSetBatterySoc={setBatterySoc}
            onApplyScenario={handleApplyScenario}
          />
        )}

        {activeTab === 'cad' && <BlueprintsSafetyView />}

        {activeTab === 'renders' && <RendersAndFabView />}
      </main>
    </div>
  );
}

export default App;
