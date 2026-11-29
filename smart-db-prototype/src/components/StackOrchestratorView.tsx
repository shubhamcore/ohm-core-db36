import React, { useState } from 'react';
import { backupEstimate, formatHours, totalLoad } from '../data/simulation';
import { INITIAL_CHANNELS, CircuitChannel, ScenarioId } from '../data/dbSpec';
import { Battery, Sun, Zap, ArrowDownUp, Layers, CheckCircle2 } from 'lucide-react';

interface Props {
  channels: CircuitChannel[];
  scenario: ScenarioId;
  islanded: boolean;
  totalWatts: number;
  batterySoc: number;
  solarWatts: number;
  onSetSolarWatts: (v: number) => void;
  onSetBatterySoc: (v: number) => void;
  onApplyScenario: (s: ScenarioId) => void;
}

export const StackOrchestratorView: React.FC<Props> = ({
  channels,
  scenario,
  islanded,
  totalWatts,
  batterySoc,
  solarWatts,
  onSetSolarWatts,
  onSetBatterySoc,
  onApplyScenario,
}) => {


  const isOutage = islanded;
  const backup = backupEstimate(totalWatts, batterySoc, solarWatts);
  const usableKwh = backup.usableWh / 1000;
  const criticalWatts = channels
    .filter((c) => c.priority === 'CRITICAL' && c.mcbOn && c.relayState === 'CLOSED')
    .reduce((a, c) => a + c.baseWatts, 0);
  const essentialWatts = channels
    .filter((c) => c.priority === 'ESSENTIAL' && c.mcbOn && c.relayState === 'CLOSED')
    .reduce((a, c) => a + c.baseWatts, 0);
  const sheddableWatts = channels
    .filter((c) => c.priority === 'SHEDDABLE' && c.mcbOn && c.relayState === 'CLOSED')
    .reduce((a, c) => a + c.baseWatts, 0);

  const baseline = backupEstimate(totalLoad(INITIAL_CHANNELS), batterySoc, solarWatts);

  return (
    <div className="space-y-4">
      {/* Top 3-Module Stack Interactive Orchestrator */}
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        {/* Left: Vertical Wall Stack Architectural Diagram */}
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5 lg:col-span-5">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-sm font-bold text-white">Unified 480 mm Vertical Monolith Stack</h2>
            <span className="font-mono text-xs text-cyan-300">2,020 mm Top AFF</span>
          </div>

          <div className="flex flex-col items-center space-y-2 rounded-xl border border-slate-800 bg-slate-950/90 p-4">
            {/* Module 1: Smart DB */}
            <div className="relative w-64 rounded-lg border-2 border-emerald-500/60 bg-[#E7E2D8] p-3 text-slate-900 shadow-lg">
              <div className="flex items-center justify-between">
                <span className="text-xs font-extrabold tracking-tight">1. OHM·CORE DB-36</span>
                <span className="rounded bg-slate-900 px-1.5 py-0.5 font-mono text-[10px] text-emerald-400">
                  145 mm D
                </span>
              </div>
              <div className="mt-1 text-[11px] font-medium text-slate-700">
                480 × 860 × 145 mm · 1,160–2,020 mm AFF
              </div>
              <div className="mt-2 flex items-center justify-between text-[11px] font-mono font-bold">
                <span>Load: {(totalWatts / 1000).toFixed(2)} kW</span>
                <span className="text-emerald-700">36 Relays</span>
              </div>
            </div>

            <div className="flex items-center gap-2 text-[10px] font-mono text-cyan-400">
              <ArrowDownUp className="h-3.5 w-3.5" /> 20 mm Shadow Gap · Harting AC + RS485 Spine
            </div>

            {/* Module 2: Hybrid Inverter */}
            <div className="relative w-64 rounded-lg border-2 border-amber-500/60 bg-[#DFDAD0] p-3 text-slate-900 shadow-lg">
              <div className="flex items-center justify-between">
                <span className="text-xs font-extrabold tracking-tight">2. HYBRID SOLAR INVERTER</span>
                <span className="rounded bg-slate-900 px-1.5 py-0.5 font-mono text-[10px] text-amber-400">
                  175 mm D
                </span>
              </div>
              <div className="mt-1 text-[11px] font-medium text-slate-700">
                480 × 440 × 175 mm · 700–1,140 mm AFF
              </div>
              <div className="mt-2 flex items-center justify-between text-[11px] font-mono font-bold">
                <span>PV In: {(solarWatts / 1000).toFixed(1)} kW</span>
                <span className={isOutage ? 'text-cyan-700' : 'text-amber-700'}>
                  {isOutage ? 'ISLAND UPS' : 'GRID SYNC'}
                </span>
              </div>
            </div>

            <div className="flex items-center gap-2 text-[10px] font-mono text-cyan-400">
              <ArrowDownUp className="h-3.5 w-3.5" /> 20 mm Shadow Gap · Blind-Mate 51.2V DC + CAN
            </div>

            {/* Module 3: LiFePO4 Battery */}
            <div className="relative w-64 rounded-lg border-2 border-blue-500/60 bg-[#D8D3C8] p-3 text-slate-900 shadow-lg">
              <div className="flex items-center justify-between">
                <span className="text-xs font-extrabold tracking-tight">3. LiFePO4 BATTERY PACK</span>
                <span className="rounded bg-slate-900 px-1.5 py-0.5 font-mono text-[10px] text-blue-400">
                  190 mm D
                </span>
              </div>
              <div className="mt-1 text-[11px] font-medium text-slate-700">
                480 × 500 × 190 mm · 180–680 mm AFF
              </div>
              <div className="mt-2 flex items-center justify-between text-[11px] font-mono font-bold">
                <span>SOC: {batterySoc}% · {usableKwh.toFixed(1)} kWh usable</span>
                <span className="text-blue-800">51.2V 200Ah</span>
              </div>
            </div>

            <div className="w-64 border-t-2 border-dashed border-slate-700 pt-1.5 text-center font-mono text-[10px] text-slate-400">
              180 mm Floor Flood & Mop Clearance (FFL ±0.00)
            </div>
          </div>
        </div>

        {/* Right: Real-Time Backup Triage & Spine Cross-Section */}
        <div className="space-y-4 lg:col-span-7">
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Battery className="h-4 w-4 text-emerald-400" /> Autonomous Outage Backup Orchestration Simulator
              </h3>
              <button
                onClick={() => onApplyScenario(isOutage ? 'nominal' : 'grid_outage')}
                className={`rounded-lg px-3 py-1.5 text-xs font-bold transition ${
                  isOutage
                    ? 'bg-emerald-500 text-slate-950 hover:bg-emerald-400'
                    : 'bg-cyan-600 text-white hover:bg-cyan-500'
                }`}
              >
                {isOutage ? 'Reset Demo & Restore Grid' : 'Simulate Grid Outage Now'}
              </button>
            </div>

            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
              <div className="space-y-3 rounded-lg bg-slate-950/80 p-3.5 border border-slate-800">
                <div>
                  <div className="mb-1 flex justify-between text-xs">
                    <span className="flex items-center gap-1 text-slate-300">
                      <Battery className="h-3.5 w-3.5 text-blue-400" /> Battery State of Charge
                    </span>
                    <span className="font-mono font-bold text-blue-300">{batterySoc}% ({usableKwh.toFixed(2)} kWh usable)</span>
                  </div>
                  <input
                    type="range"
                    aria-label="Battery state of charge"
                    min={15}
                    max={100}
                    value={batterySoc}
                    onChange={(e) => onSetBatterySoc(Number(e.target.value))}
                    className="w-full accent-blue-400"
                  />
                </div>
                <div>
                  <div className="mb-1 flex justify-between text-xs">
                    <span className="flex items-center gap-1 text-slate-300">
                      <Sun className="h-3.5 w-3.5 text-amber-400" /> Solar PV Generation
                    </span>
                    <span className="font-mono font-bold text-amber-300">{(solarWatts / 1000).toFixed(1)} kW</span>
                  </div>
                  <input
                    type="range"
                    aria-label="Constant solar DC input"
                    min={0}
                    max={8000}
                    step={200}
                    value={solarWatts}
                    onChange={(e) => onSetSolarWatts(Number(e.target.value))}
                    className="w-full accent-amber-400"
                  />
                </div>
              </div>

              <div className="flex flex-col justify-between rounded-lg bg-slate-950/80 p-3.5 border border-slate-800">
                <div>
                  <div className="text-[11px] uppercase tracking-wider text-slate-400">Calculated autonomy · constant PV assumption</div>
                  <div className="mt-1 flex items-baseline gap-2">
                    <span className="font-mono text-3xl font-extrabold text-emerald-400">
                      {formatHours(backup.hours, backup.overload)}
                    </span>
                    <span className="text-xs text-slate-400">
                      vs {formatHours(baseline.hours, baseline.overload)} initial load
                    </span>
                  </div>
                </div>
                <div className="mt-2 grid grid-cols-3 gap-1.5 text-center font-mono text-[10px]">
                  <div className="rounded bg-emerald-500/10 p-1.5 border border-emerald-500/30">
                    <div className="text-emerald-300">CRITICAL</div>
                    <div className="font-bold text-white">{criticalWatts} W</div>
                  </div>
                  <div className="rounded bg-cyan-500/10 p-1.5 border border-cyan-500/30">
                    <div className="text-cyan-300">ESSENTIAL</div>
                    <div className="font-bold text-white">{essentialWatts} W</div>
                  </div>
                  <div className="rounded bg-amber-500/10 p-1.5 border border-amber-500/30">
                    <div className="text-amber-300">SHEDDABLE</div>
                    <div className="font-bold text-white">{sheddableWatts} W</div>
                  </div>
                </div>
              </div>
            </div>
            <p className="mt-3 text-xs text-slate-400">Model: 10.24 kWh nominal, 15% SOC reserve, 92% inverter efficiency and 35 W idle draw. PV is a constant DC input. {backup.batteryDrawW.toFixed(0)} W battery draw; no weather, ageing or measured transfer-time claim.</p>
          </div>

          {/* Stepped Depth & Cable Management Engineering Card */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
            <h3 className="mb-3 text-sm font-bold text-white flex items-center gap-2">
              <Layers className="h-4 w-4 text-cyan-400" /> Depth Transitions, Seams & Rear Raceway Management
            </h3>
            <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
              <div className="rounded-lg border border-rose-500/30 bg-rose-950/20 p-3">
                <div className="font-mono text-xs font-bold text-rose-300">SPINE CH 1 · DC BUS</div>
                <p className="mt-1 text-xs text-slate-300">
                  Battery and PV require separate rated ducts, protection and connectors. Cable sizes depend on selected inverter current and installation; the earlier 16 mm² proposal is withdrawn.
                </p>
              </div>
              <div className="rounded-lg border border-amber-500/30 bg-amber-950/20 p-3">
                <div className="font-mono text-xs font-bold text-amber-300">SPINE CH 2 · AC POWER</div>
                <p className="mt-1 text-xs text-slate-300">
                  AC grid and backup paths require selected interlocks, terminals and a coordinated protection scheme.
                </p>
              </div>
              <div className="rounded-lg border border-emerald-500/30 bg-emerald-950/20 p-3">
                <div className="font-mono text-xs font-bold text-emerald-300">SPINE CH 3 · SELV BUS</div>
                <p className="mt-1 text-xs text-slate-300">
                  Shielded CAN-Bus (BMS) + RS-485 (Inverter) feeding Ohm Edge Gateway with zero EM coupling.
                </p>
              </div>
            </div>
            <div className="mt-3 flex flex-wrap gap-3 text-xs text-slate-300">
              <span className="flex items-center gap-1"><CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" /> Identical 480 mm datum</span>
              <span className="flex items-center gap-1"><CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" /> Stepped 45° anodized side flanges (190→175→145 mm)</span>
              <span className="flex items-center gap-1"><CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" /> Continuous RAL 9002 + Graphite finishes</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
