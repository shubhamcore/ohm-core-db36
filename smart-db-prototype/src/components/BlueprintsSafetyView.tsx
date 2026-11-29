import React, { useState } from 'react';
import { PhysicalVerificationPanel } from './PhysicalVerificationPanel';
import { BOM_ITEMS } from '../data/dbSpec';
import { Download, FileCheck2, ShieldCheck, ThermometerSun, ZoomIn } from 'lucide-react';

const SHEETS = [
  {
    id: '01',
    title: 'Sheet 01 — Industrial Design, Room Proportions & 110° Door Swing',
    png: './assets/cad_sheets/Sheet_01_Industrial_Design_Room_Integration.png',
    svg: './assets/cad_sheets/Sheet_01_Industrial_Design_Room_Integration.svg',
  },
  {
    id: '02',
    title: 'Sheet 02 — Vertical Inverter & Battery Integration (Stepped Spine)',
    png: './assets/cad_sheets/Sheet_02_Vertical_Inverter_Battery_Stack.png',
    svg: './assets/cad_sheets/Sheet_02_Vertical_Inverter_Battery_Stack.svg',
  },
  {
    id: '03',
    title: 'Sheet 03 — Internal Component Layout (36 Ch, 41 CTs, 3×46,080 mm² PCBs)',
    png: './assets/cad_sheets/Sheet_03_Internal_Layout_BOM_36Ch.png',
    svg: './assets/cad_sheets/Sheet_03_Internal_Layout_BOM_36Ch.svg',
  },
  {
    id: '04',
    title: 'Sheet 04 — Electrical Safety, Clearances, IP Rating & Verification Plan',
    png: './assets/cad_sheets/Sheet_04_Safety_Compliance_Clearances.png',
    svg: './assets/cad_sheets/Sheet_04_Safety_Compliance_Clearances.svg',
  },
  {
    id: '05',
    title: 'Sheet 05 — 2D Isometric CAD Views: Standalone DB, Stack & Exploded Layers',
    png: './assets/cad_sheets/Sheet_05_Isometric_CAD_and_Maintenance_Access.png',
    svg: './assets/cad_sheets/Sheet_05_Isometric_CAD_and_Maintenance_Access.svg',
  },
];

export const BlueprintsSafetyView: React.FC = () => {
  const [activeIdx, setActiveIdx] = useState(2); // Default to Sheet 03 internal layout
  const [zoomed, setZoomed] = useState(false);

  const activeSheet = SHEETS[activeIdx];

  return (
    <div className="space-y-5">
      <PhysicalVerificationPanel />
      {/* CAD Sheet Selector & High-Res Viewer */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap gap-2">
            {SHEETS.map((s, idx) => (
              <button
                key={s.id}
                onClick={() => setActiveIdx(idx)}
                className={`rounded-lg border px-3 py-1.5 text-xs font-bold transition ${
                  activeIdx === idx
                    ? 'border-cyan-400 bg-cyan-500/15 text-cyan-200'
                    : 'border-slate-700 bg-slate-950 text-slate-400 hover:text-white'
                }`}
              >
                Sheet {s.id}
              </button>
            ))}
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setZoomed(!zoomed)}
              className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:border-cyan-400"
            >
              <ZoomIn className="h-3.5 w-3.5 text-cyan-400" /> {zoomed ? 'Fit View' : 'Inspect 100%'}
            </button>
            <a
              href={activeSheet.svg}
              download
              className="flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-500"
            >
              <Download className="h-3.5 w-3.5" /> Vector SVG
            </a>
            <a
              href={activeSheet.png}
              download
              className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-semibold text-slate-200 hover:bg-slate-700"
            >
              <Download className="h-3.5 w-3.5" /> 300 DPI PNG
            </a>
          </div>
        </div>

        <div className="mb-2 text-xs font-bold text-slate-300">{activeSheet.title}</div>
        <div className={`overflow-auto rounded-lg border border-slate-800 bg-[#080E17] ${zoomed ? 'max-h-[760px]' : ''}`}>
          <img
            src={activeSheet.png}
            alt={activeSheet.title}
            className={zoomed ? 'min-w-[1500px] w-full h-auto' : 'w-full h-auto'}
          />
        </div>
      </div>

      {/* Component BOM Compliance Table */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <h3 className="mb-3 flex items-center gap-2 text-sm font-bold text-white">
          <FileCheck2 className="h-4 w-4 text-emerald-400" /> Component Accounting · 36-channel interpretation
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 bg-slate-950/70 text-[11px] uppercase tracking-wider text-cyan-300">
              <tr>
                <th className="px-3 py-2.5">Component / Assembly</th>
                <th className="px-3 py-2.5">PS Spec</th>
                <th className="px-3 py-2.5">Design Qty</th>
                <th className="px-3 py-2.5">Dimensions</th>
                <th className="px-3 py-2.5">Standard</th>
                <th className="px-3 py-2.5">Enclosure Placement</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {BOM_ITEMS.map((item) => (
                <tr key={item.name} className="hover:bg-slate-800/40">
                  <td className="px-3 py-2.5 font-semibold text-white">{item.name}</td>
                  <td className="px-3 py-2.5 font-mono text-slate-400">{item.psReq}</td>
                  <td className="px-3 py-2.5 font-mono font-bold text-emerald-400">{item.designQty}</td>
                  <td className="px-3 py-2.5 font-mono text-cyan-300">{item.dims}</td>
                  <td className="px-3 py-2.5 font-mono text-amber-300">{item.std}</td>
                  <td className="px-3 py-2.5 text-slate-300">{item.placement}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="mt-3 rounded-lg border border-amber-500/30 bg-amber-950/20 p-3 text-xs text-amber-200">
          <strong>* Engineering Note on SP MCB Count:</strong> PS Table lists Qty 12 with Remark <em>"12 on each phase"</em> (standard Indian 12-Way TPN DB terminology = 36 outgoing 1P MCBs total, 1:1 with the 36 latching relays &amp; 36 channel CTs). We use 36 outgoing MCBs to follow the 36-channel objective. The quantity conflict remains an organizer clarification; a 12-MCB alternative requires a new protection and wiring review.
        </div>
      </div>

      <a href="./assets/ENGINEERING_REVIEW.md" download className="inline-flex rounded-lg border border-cyan-700 px-4 py-2 text-xs text-cyan-300">Download engineering review and verification gates</a>
      {/* Safety, Clearances & Thermal Budget Cards */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
          <h3 className="mb-3 flex items-center gap-2 text-sm font-bold text-white">
            <ShieldCheck className="h-4 w-4 text-emerald-400" /> Proposed Safety Targets · Not Certified
          </h3>
          <ul className="space-y-2 text-xs text-slate-300">
            <li><strong className="text-cyan-300">Indoor design targets:</strong> IP42 closed and IP2XC internal are proposed targets. Seals, openings and accessible parts need probe and ingress tests. This plywood/acrylic demonstrator has no IP rating.</li>
            <li><strong className="text-cyan-300">Protection architecture:</strong> Retain independent MCB and certified RCD/RCBO protection. CBCT monitoring and software relays do not establish shock protection or short-circuit interruption capability.</li>
            <li><strong className="text-cyan-300">Insulation coordination:</strong> 14 mm nominal standoff, 2 mm proposed barrier and 8 mm proposed creepage require complete drawings, material data and the applicable IEC 60664-1 assessment. Thickness alone does not prove galvanic isolation.</li>
            <li><strong className="text-cyan-300">Bonding and transfer:</strong> Production metalwork needs verified protective bonding. Inverter anti-islanding, neutral switching and grid/backup interlocking require a selected topology and rated devices. The digital stack is conceptual.</li>
          </ul>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
          <h3 className="mb-3 flex items-center gap-2 text-sm font-bold text-white">
            <ThermometerSun className="h-4 w-4 text-amber-400" /> Thermal Dissipation & Verification Plan
          </h3>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div className="rounded-lg bg-slate-950 p-2.5 border border-slate-800">
              <div className="text-slate-400">36× Bistable Relay Coils</div>
              <div className="font-mono text-base font-bold text-emerald-400">0.0 W Steady</div>
              <div className="text-[10px] text-slate-500">Coil hold only; contacts and drivers dissipate heat</div>
            </div>
            <div className="rounded-lg bg-slate-950 p-2.5 border border-slate-800">
              <div className="text-slate-400">Loaded panel losses</div>
              <div className="font-mono text-base font-bold text-amber-300">Not validated</div>
              <div className="text-[10px] text-slate-500">Relay contacts, MCBs, busbars and PSU included</div>
            </div>
          </div>
          <ul className="mt-3 space-y-1.5 text-xs text-slate-300">
            <li><strong>Assembly:</strong> IEC 61439-1 / IEC 61439-3 design and routine verification; temperature limits depend on the component and accessible surface.</li>
            <li><strong>Protection:</strong> Coordinate MCB, relay/contact ratings, prospective fault current and independent residual-current protection. IEC 62020-1 covers monitoring.</li>
            <li><strong>Test plan:</strong> A competent lab selects dielectric, impulse, thermal, IP and fault tests. Proposed numerical targets are not measured passes.</li>
                    </ul>
        </div>
      </div>
    </div>
  );
};
