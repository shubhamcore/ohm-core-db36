import React, { useEffect, useRef, useState } from 'react';
import {
  AuditEvent,
  CircuitChannel,
  PhaseId,
  SCENARIO_META,
  ScenarioId,
} from '../data/dbSpec';
import { phaseMetrics, neutralCurrent } from '../data/simulation';
import {
  Activity,
  AlertTriangle,
  BatteryCharging,
  CheckCircle2,
  Flame,
  Power,
  ShieldAlert,
  Thermometer,
  Zap,
} from 'lucide-react';

interface Props {
  channels: CircuitChannel[];
  scenario: ScenarioId;
  islanded: boolean;
  events: AuditEvent[];
  onApplyScenario: (s: ScenarioId) => void;
  onToggleRelay: (id: string) => void;
  onToggleMcb: (id: string) => void;
}

export const LiveOhmOSLab: React.FC<Props> = ({
  channels,
  scenario,
  islanded,
  events,
  onApplyScenario,
  onToggleRelay,
  onToggleMcb,
}) => {
  const scopeRef = useRef<HTMLCanvasElement | null>(null);
  const [selectedPhaseFilter, setSelectedPhaseFilter] = useState<'ALL' | PhaseId>('ALL');

  const mR = phaseMetrics(channels, 'R', scenario === 'surge_imbalance' ? 268 : 230);
  const mY = phaseMetrics(channels, 'Y');
  const mB = phaseMetrics(channels, 'B');
  const neutralAmps = neutralCurrent(channels, [mR.vNominal, 230, 230]);
  // Conservative scalar fixture sum, not a phasor residual measurement.
  const totalLeakageMa = channels.reduce((n, c) => n + (c.mcbOn && c.relayState === 'CLOSED' ? c.leakageMa : 0), 0);

  // 60fps Oscilloscope Waveform Renderer
  useEffect(() => {
    const canvas = scopeRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d')!;
    let t = 0;
    let raf = 0;

    const draw = () => {
      raf = requestAnimationFrame(draw);
      const w = canvas.width;
      const h = canvas.height;
      ctx.fillStyle = '#070C14';
      ctx.fillRect(0, 0, w, h);

      // Grid lines
      ctx.strokeStyle = '#152033';
      ctx.lineWidth = 1;
      for (let gx = 0; gx < w; gx += 40) {
        ctx.beginPath();
        ctx.moveTo(gx, 0);
        ctx.lineTo(gx, h);
        ctx.stroke();
      }
      for (let gy = 0; gy < h; gy += 32) {
        ctx.beginPath();
        ctx.moveTo(0, gy);
        ctx.lineTo(w, gy);
        ctx.stroke();
      }
      ctx.strokeStyle = '#24344D';
      ctx.beginPath();
      ctx.moveTo(0, h / 2);
      ctx.lineTo(w, h / 2);
      ctx.stroke();

      const drawWave = (phaseShift: number, ampScale: number, color: string, injectArc: boolean, surge: boolean) => {
        ctx.strokeStyle = color;
        ctx.lineWidth = 2;
        ctx.beginPath();
        for (let x = 0; x < w; x++) {
          const theta = (x / w) * Math.PI * 4 + t + phaseShift;
          let yVal = Math.sin(theta) * ampScale;
          if (surge) yVal *= 1.24;
          if (injectArc && Math.abs(Math.sin(theta)) > 0.35) {
            // 8 kHz high-frequency arc noise burst at current zero-crossing shoulders
            yVal += (Math.sin(theta * 27 + t * 9) * 0.18 + (Math.random() - 0.5) * 0.22) * ampScale;
          }
          const py = h / 2 - yVal * (h * 0.36);
          if (x === 0) ctx.moveTo(x, py);
          else ctx.lineTo(x, py);
        }
        ctx.stroke();
      };

      const isOutage = islanded;
      drawWave(0, isOutage ? 0.55 : 0.85, '#EF4444', false, scenario === 'surge_imbalance');
      drawWave((2 * Math.PI) / 3, isOutage ? 0.55 : 0.82, '#F59E0B', scenario === 'arc_fault', false);
      drawWave((4 * Math.PI) / 3, isOutage ? 0.55 : 0.84, '#3B82F6', false, false);

      // Replay of the injected fault fixture, not post-isolation telemetry
      if (scenario === 'earth_leakage') {
        ctx.strokeStyle = '#10B981';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        for (let x = 0; x < w; x++) {
          const theta = (x / w) * Math.PI * 4 + t;
          const py = h / 2 - Math.sin(theta) * 0.42 * (h * 0.36);
          if (x === 0) ctx.moveTo(x, py);
          else ctx.lineTo(x, py);
        }
        ctx.stroke();
      }

      t += 0.055;
    };
    draw();
    return () => cancelAnimationFrame(raf);
  }, [scenario]);

  const meta = SCENARIO_META[scenario];
  const visibleChannels = selectedPhaseFilter === 'ALL' ? channels : channels.filter((c) => c.phase === selectedPhaseFilter);

  return (
    <div className="space-y-4">
      {/* Fault & Scenario Injection Deck */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-bold text-white flex items-center gap-2">
              <Zap className="h-4 w-4 text-emerald-400" /> Ohm OS Scenario Demonstration
            </h2>
            <p className="text-xs text-slate-400">
              Inject synthetic scenarios to inspect circuit states and explanatory events. No real electrical anomalies or hardware trip times are measured.
            </p>
          </div>
          <span
            className={`rounded-full px-3 py-1 text-xs font-bold ${
              scenario === 'nominal'
                ? 'bg-emerald-500/15 text-emerald-300 border border-emerald-500/40'
                : islanded
                ? 'bg-cyan-500/15 text-cyan-300 border border-cyan-500/40'
                : 'bg-amber-500/15 text-amber-300 border border-amber-500/40'
            }`}
          >
            {meta.badge}
          </span>
        </div>

        <div className="grid grid-cols-2 gap-2 md:grid-cols-5">
          {(
            [
              ['nominal', 'Reset Demo', CheckCircle2],
              ['arc_fault', 'Arc Fixture (Y04)', Flame],
              ['earth_leakage', '38mA Leakage (B05)', ShieldAlert],
              ['grid_outage', 'Grid Outage Triage', BatteryCharging],
              ['surge_imbalance', '268V Surge + Shift', AlertTriangle],
            ] as [ScenarioId, string, React.ElementType][]
          ).map(([id, lbl, Icon]) => (
            <button
              key={id}
              onClick={() => onApplyScenario(id)}
              className={`flex items-center justify-center gap-2 rounded-lg border px-3 py-2 text-xs font-semibold transition ${
                scenario === id
                  ? 'border-emerald-400 bg-emerald-500/15 text-emerald-200 shadow-lg shadow-emerald-500/10'
                  : 'border-slate-700/80 bg-slate-950/70 text-slate-300 hover:border-slate-500'
              }`}
            >
              <Icon className="h-3.5 w-3.5" />
              {lbl}
            </button>
          ))}
        </div>

        <div className="mt-3 rounded-lg border border-slate-800 bg-slate-950/80 px-3.5 py-2.5 text-xs text-slate-300">
          <span className="font-bold text-emerald-400">OHM OS EXPLANATION: </span>
          {meta.summary}
        </div>
      </div>

      {/* Top Row: Live Oscilloscope + Mains 5-CT Telemetry + Audit Log */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 lg:col-span-5">
          <div className="mb-2 flex items-center justify-between">
            <span className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-cyan-300">
              <Activity className="h-3.5 w-3.5" /> Illustrative waveform · no sampled input
            </span>
            <span className="font-mono text-[11px] text-slate-400">R / Y / B + CBCT</span>
          </div>
          <canvas ref={scopeRef} width={540} height={195} className="w-full rounded-lg border border-slate-800" />
          <div className="mt-2.5 grid grid-cols-5 gap-1.5 text-center font-mono text-[11px]">
            <div className="rounded bg-slate-950 p-1.5 border border-rose-500/30">
              <div className="text-[10px] text-rose-400">CT-37 (R)</div>
              <div className="font-bold text-white">{mR.amps.toFixed(1)} A</div>
            </div>
            <div className="rounded bg-slate-950 p-1.5 border border-amber-500/30">
              <div className="text-[10px] text-amber-400">CT-38 (Y)</div>
              <div className="font-bold text-white">{mY.amps.toFixed(1)} A</div>
            </div>
            <div className="rounded bg-slate-950 p-1.5 border border-blue-500/30">
              <div className="text-[10px] text-blue-400">CT-39 (B)</div>
              <div className="font-bold text-white">{mB.amps.toFixed(1)} A</div>
            </div>
            <div className="rounded bg-slate-950 p-1.5 border border-slate-600">
              <div className="text-[10px] text-slate-400" title="Fundamental phasor estimate; excludes harmonics">CT-40 (N est.)</div>
              <div className="font-bold text-white">{neutralAmps.toFixed(1)} A</div>
            </div>
            <div className={`rounded bg-slate-950 p-1.5 border ${totalLeakageMa > 25 ? 'border-rose-500 bg-rose-950/30' : 'border-emerald-500/40'}`}>
              <div className="text-[10px] text-emerald-400">Residual model</div>
              <div className={`font-bold ${totalLeakageMa > 25 ? 'text-rose-300' : 'text-emerald-300'}`}>
                {totalLeakageMa.toFixed(1)} mA
              </div>
            </div>
          </div>
        </div>

        {/* Explainable AI Audit Timeline */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4 lg:col-span-7">
          <div className="mb-2 flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-emerald-400">
              Ohm OS Explainable Safety & Actuation Ledger (User-Governed)
            </span>
            <span className="font-mono text-[11px] text-slate-400">Synthetic events · no hardware connection</span>
          </div>
          <div className="max-h-[245px] space-y-2 overflow-y-auto pr-1">
            {events.map((ev) => (
              <div
                key={ev.id}
                className={`flex items-start justify-between gap-3 rounded-lg border px-3 py-2 text-xs ${
                  ev.severity === 'CRITICAL'
                    ? 'border-rose-500/40 bg-rose-950/25'
                    : ev.severity === 'WARN'
                    ? 'border-amber-500/40 bg-amber-950/25'
                    : ev.severity === 'ACTION'
                    ? 'border-cyan-500/40 bg-cyan-950/25'
                    : 'border-slate-800 bg-slate-950/70'
                }`}
              >
                <div>
                  <div className="font-bold text-white">{ev.title}</div>
                  <div className="text-slate-300">{ev.detail}</div>
                </div>
                <span className="shrink-0 font-mono text-[10px] text-slate-400">{ev.time}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Interactive 36-Channel Physical Matrix */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-sm font-bold text-white">
              Interactive 36-Channel Switchgear Matrix (3 Phases × 12 MCB + 12 Latching Relay + 12-CT Monoblock)
            </h3>
            <p className="text-xs text-slate-400">
              Toggle virtual relays or simulate manual MCB operation. Fault latches and outage shedding block relay reclosure until Reset Demo. Current estimates include fixture power factors; harmonics are not modeled.
            </p>
          </div>
          <div className="flex gap-1.5">
            {(['ALL', 'R', 'Y', 'B'] as const).map((ph) => (
              <button
                key={ph}
                onClick={() => setSelectedPhaseFilter(ph)}
                className={`rounded-lg px-3 py-1 text-xs font-bold transition ${
                  selectedPhaseFilter === ph
                    ? 'bg-emerald-500 text-slate-950'
                    : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                }`}
              >
                {ph === 'ALL' ? 'All 36 Ch' : `Phase ${ph} (12)`}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-6">
          {visibleChannels.map((ch) => {
            const isPowered = ch.mcbOn && ch.relayState === 'CLOSED';
            const phaseAccent =
              ch.phase === 'R'
                ? 'border-t-rose-500'
                : ch.phase === 'Y'
                ? 'border-t-amber-400'
                : 'border-t-blue-500';
            const statusPill = !ch.mcbOn
              ? 'bg-rose-500/20 text-rose-300'
              : ch.relayState === 'FAULT_ISOLATED'
              ? 'bg-rose-500/20 text-rose-300'
              : ch.relayState === 'SHED'
              ? 'bg-amber-500/20 text-amber-300'
              : ch.relayState === 'OPEN'
              ? 'bg-slate-800 text-slate-400'
              : 'bg-emerald-500/20 text-emerald-300';

            return (
              <div
                key={ch.id}
                className={`rounded-lg border border-slate-800 border-t-2 ${phaseAccent} bg-slate-950/90 p-2.5 transition hover:border-slate-600`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs font-bold text-white">
                    {ch.id} <span className="text-[10px] font-normal text-slate-500">· {ch.ctId}</span>
                  </span>
                  <span className={`rounded px-1.5 py-0.5 font-mono text-[9px] font-bold ${statusPill}`}>
                    {!ch.mcbOn ? 'MCB TRIP' : ch.relayState}
                  </span>
                </div>

                <div className="mt-1 truncate text-xs font-semibold text-slate-200" title={ch.name}>
                  {ch.name}
                </div>
                <div className="truncate text-[10px] text-slate-400">{ch.appliance}</div>

                <div className="mt-2 flex items-center justify-between text-[11px] font-mono">
                  <span className={isPowered ? 'text-emerald-300 font-bold' : 'text-slate-500'}>
                    {isPowered ? `${ch.baseWatts} W` : '0 W'}
                  </span>
                  <span className="flex items-center gap-0.5 text-slate-400">
                    <Thermometer className="h-3 w-3 text-slate-500" />
                    {ch.tempC.toFixed(0)}°C
                  </span>
                  <span className="text-slate-500">{ch.mcbRatingA}A</span>
                </div>

                <div className="mt-2 grid grid-cols-2 gap-1.5">
                  <button
                    aria-label={`Toggle relay ${ch.id}`}
                    disabled={ch.relayState === 'FAULT_ISOLATED' || (ch.relayState !== 'CLOSED' && (!ch.mcbOn || (islanded && ch.priority === 'SHEDDABLE')))}
                    title={ch.relayState === 'FAULT_ISOLATED' ? 'Fault latched; use Reset Demo' : 'Virtual relay command'}
                    onClick={() => onToggleRelay(ch.id)}
                    className={`flex items-center justify-center gap-1 rounded px-2 py-1 text-[10px] font-bold transition ${
                      ch.relayState === 'CLOSED'
                        ? 'bg-emerald-600/80 text-white hover:bg-emerald-500'
                        : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                    }`}
                  >
                    <Power className="h-3 w-3" /> Relay
                  </button>
                  <button
                    aria-label={`Toggle MCB ${ch.id}`}
                    onClick={() => onToggleMcb(ch.id)}
                    className={`rounded px-2 py-1 text-[10px] font-bold transition ${
                      ch.mcbOn
                        ? 'border border-slate-700 bg-slate-900 text-slate-300 hover:border-rose-500/60'
                        : 'bg-rose-600 text-white hover:bg-rose-500'
                    }`}
                  >
                    {ch.mcbOn ? 'MCB ON' : 'RESET'}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
