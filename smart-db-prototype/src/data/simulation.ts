import { INITIAL_CHANNELS, type CircuitChannel, type PhaseId, type ScenarioId } from './dbSpec';

// Illustrative engineering model, not sampled hardware or a protective device.
export const BATTERY = { nominalWh: 10240, reserveSoc: 15, efficiency: 0.92, inverterIdleW: 35, inverterLimitW: 10000 } as const;
export const isPowered = (c: CircuitChannel) => c.mcbOn && c.relayState === 'CLOSED';
export const totalLoad = (channels: CircuitChannel[]) => channels.reduce((n, c) => n + (isPowered(c) ? c.baseWatts : 0), 0);
export const freshChannels = () => INITIAL_CHANNELS.map(c => ({ ...c }));

export function backupEstimate(loadW: number, soc: number, solarW = 0) {
  const usableWh = BATTERY.nominalWh * Math.max(0, Math.min(100, soc) - BATTERY.reserveSoc) / 100;
  const batteryDrawW = Math.max(0, loadW / BATTERY.efficiency + BATTERY.inverterIdleW - Math.max(0, solarW));
  const overload = loadW > BATTERY.inverterLimitW;
  const hours = overload ? 0 : usableWh === 0 ? 0 : batteryDrawW === 0 ? null : usableWh / batteryDrawW;
  return { usableWh, batteryDrawW, hours, overload };
}

export function formatHours(hours: number | null, overload = false) {
  if (overload) return 'Over 10 kW limit';
  return hours === null ? 'PV covers load' : `${hours.toFixed(1)} h`;
}

export function phaseMetrics(channels: CircuitChannel[], phase: PhaseId, voltage = 230) {
  // Fundamental-frequency approximation; PF is treated as lagging cos(phi).
  const active = channels.filter(c => c.phase === phase && isPowered(c));
  const watts = active.reduce((n, c) => n + c.baseWatts, 0);
  const vars = active.reduce((n, c) => n + c.baseWatts * Math.tan(Math.acos(c.pf)), 0);
  return { watts, vars, amps: Math.hypot(watts, vars) / voltage, vNominal: voltage, activeCount: active.length };
}

export function neutralCurrent(channels: CircuitChannel[], voltages: number[] = [230, 230, 230]) {
  let real = 0, imag = 0;
  (['R', 'Y', 'B'] as PhaseId[]).forEach((phase, i) => {
    const m = phaseMetrics(channels, phase, voltages[i]);
    const angle = -i * 2 * Math.PI / 3 - Math.atan2(m.vars, m.watts);
    real += m.amps * Math.cos(angle);
    imag += m.amps * Math.sin(angle);
  });
  return Math.hypot(real, imag);
}

export function applyScenario(channels: CircuitChannel[], scenario: ScenarioId): CircuitChannel[] {
  if (scenario === 'nominal') return freshChannels(); // Explicit Reset Demo only.
  return channels.map(c => {
    if (scenario === 'arc_fault' && c.id === 'Y04')
      return { ...c, relayState: 'FAULT_ISOLATED', tempC: 54.8, arcScore: 94 };
    // A single mains CBCT cannot locate B05. Model a bank-wide command;
    // certified residual-current protection remains a separate design requirement.
    if (scenario === 'earth_leakage' || scenario === 'surge_imbalance')
      return { ...c, relayState: 'FAULT_ISOLATED', leakageMa: scenario === 'earth_leakage' && c.id === 'B05' ? 38.4 : c.leakageMa };
    if (scenario === 'grid_outage' && c.priority === 'SHEDDABLE' && c.relayState === 'CLOSED')
      return { ...c, relayState: 'SHED' };
    return { ...c };
  });
}

export function toggleRelay(channels: CircuitChannel[], id: string, scenario: ScenarioId, islanded = scenario === 'grid_outage') {
  return channels.map(c => {
    if (c.id !== id || (c.relayState === 'FAULT_ISOLATED' || c.relayState === 'SHED')) return c;
    if (c.relayState !== 'CLOSED' && (!c.mcbOn || (islanded && c.priority === 'SHEDDABLE'))) return c;
    return { ...c, relayState: c.relayState === 'CLOSED' ? 'OPEN' : 'CLOSED' } as CircuitChannel;
  });
}
