import React, { useState } from 'react';
import { Box, Download, Hammer, Image as ImageIcon, Layers, Maximize2, X } from 'lucide-react';

const RENDERS = [
  {
    src: './assets/renders/01_room_closed_foyer.png',
    title: '01 · Closed Smart DB in Modern Foyer Room',
    caption: '480×860×145 mm flush-profile enclosure on limestone wall beside white oak slats. Circular smoked-glass Ora-Link dial at 1,580 mm AFF eye level + right ambient telemetry hairline.',
  },
  {
    src: './assets/renders/02_vertical_stack_inverter_battery.png',
    title: '02 · Vertical Wall-Mounted Inverter & Battery Stack',
    caption: 'Unified 480 mm datum monolith integrating Smart DB (145 mm) → Hybrid Solar Inverter (175 mm) → LiFePO4 Battery (190 mm) via a stepped dark-graphite rear raceway spine.',
  },
  {
    src: './assets/renders/03_open_internal_engineering.png',
    title: '03 · Open 110° Door & Internal 3-Phase Engineering Layout',
    caption: 'Concealed-hinge door with braided PE bonding strap, Zone 0 3P Incomer + 4 Mains CTs + CBCT, 3 stacked R/Y/B tiers, 12-CT Monoblock bars, and isolated rear PCB plane.',
  },
  {
    src: './assets/renders/04_door_edge_detail_macro.png',
    title: '04 · Macro Detail: Anodized Bezel, Hinge & Micro-LED Edge',
    caption: 'CNC-mitered 6063-T5 dark-graphite anodized trim meeting RAL 9002 powder-coated CRCA steel across a 1.5 mm shadow reveal, concealed SUS-304 pivot pin, and magnetic detent latch.',
  },
];

const FAB_FILES = [
  {
    file: './assets/fabrication_kit/12ch_ct_monoblock_housing.stl',
    name: '12ch_ct_monoblock_housing.stl',
    type: '3D Print (STL · 5,116 Tris)',
    desc: '12-channel precision toroidal CT carrier bar (224 mm body / 236 mm overall × 26 × 24 mm, 18 mm pitch) with mounting tabs. Print 3× for a non-energized model. No certified insulation or DIN retention is claimed.',
  },
  {
    file: './assets/fabrication_kit/pcb_46080mm2_carrier_tray.stl',
    name: 'pcb_46080mm2_carrier_tray.stl',
    type: '3D Print (STL · 2,436 Tris)',
    desc: 'Exact 240 × 192 mm (46,080 mm²) isolated PCB carrier tray with 14 mm standoffs. Print 3× for rear SELV plane.',
  },
  {
    file: './assets/fabrication_kit/flush_bezel_latch_handle.stl',
    name: 'flush_bezel_latch_handle.stl',
    type: '3D Print (STL · 60 Tris)',
    desc: 'Recessed magnetic push-latch handle detail (90 × 32 × 14 mm) for physical prototype front door.',
  },
  {
    file: './assets/fabrication_kit/laser_cut_acrylic_deadfront_1to1.svg',
    name: 'laser_cut_acrylic_deadfront_1to1.svg',
    type: 'Laser Cut (1:1 mm SVG)',
    desc: 'Full 1:1 472 × 850 mm smoked polycarbonate/acrylic dead-front escutcheon with all 36 MCB + 36 Relay + 3P MCB slots.',
  },
  {
    file: './assets/fabrication_kit/laser_cut_plywood_chassis_1to1.svg',
    name: 'laser_cut_plywood_chassis_1to1.svg',
    type: 'CNC / Laser (1:1 mm SVG)',
    desc: '1:1 480 × 860 mm backplate drill & DIN-rail alignment template designed directly for SustLabs-provided IITB plywood.',
  },
];

export const RendersAndFabView: React.FC = () => {
  const [lightbox, setLightbox] = useState<(typeof RENDERS)[0] | null>(null);

  return (
    <div className="space-y-5">
      {/* 4 Industrial Design Renders */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="flex items-center gap-2 text-sm font-bold text-white">
            <ImageIcon className="h-4 w-4 text-emerald-400" /> Architectural & Industrial Design Visualization Suite
          </h2>
          <span className="text-xs text-slate-400">Click any render to inspect full resolution</span>
        </div>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {RENDERS.map((r) => (
            <div
              key={r.src}
              role="button" tabIndex={0}
              onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setLightbox(r); } }}
              onClick={() => setLightbox(r)}
              className="group cursor-pointer overflow-hidden rounded-xl border border-slate-800 bg-slate-950 transition hover:border-emerald-400/60"
            >
              <div className="relative aspect-video overflow-hidden bg-slate-900">
                <img
                  src={r.src}
                  alt={r.title}
                  className="h-full w-full object-cover transition duration-300 group-hover:scale-[1.03]"
                />
                <div className="absolute right-2.5 top-2.5 rounded-lg bg-slate-950/75 p-1.5 text-slate-200 opacity-0 transition group-hover:opacity-100">
                  <Maximize2 className="h-4 w-4" />
                </div>
              </div>
              <div className="p-3.5">
                <div className="text-xs font-bold text-emerald-300">{r.title}</div>
                <p className="mt-1 text-xs leading-relaxed text-slate-300">{r.caption}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Physical Prototype Fabrication Hub */}
      <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-4">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="flex items-center gap-2 text-sm font-bold text-white">
              <Hammer className="h-4 w-4 text-amber-400" /> Techfest IIT Bombay 1:1 Physical Prototype Fabrication Kit
            </h2>
            <p className="text-xs text-slate-400">
              Prototype meshes and templates. Check the fabrication README, fitted device dimensions and slicer before making parts. Renders are concept illustrations.
            </p>
          </div>
          <span className="rounded-full border border-amber-500/40 bg-amber-500/15 px-3 py-1 text-[11px] font-bold text-amber-300">
            PROTOTYPE BUILD PACKAGE
          </span>
        </div>

        <div className="grid grid-cols-1 gap-3 md:grid-cols-2 lg:grid-cols-3">
          {FAB_FILES.map((f) => (
            <div
              key={f.name}
              className="flex flex-col justify-between rounded-xl border border-slate-800 bg-slate-950/90 p-3.5"
            >
              <div>
                <div className="flex items-center justify-between">
                  <span className="rounded bg-cyan-500/15 px-2 py-0.5 font-mono text-[10px] font-bold text-cyan-300">
                    {f.type}
                  </span>
                  <Box className="h-4 w-4 text-slate-500" />
                </div>
                <div className="mt-2 font-mono text-xs font-bold text-white break-all">{f.name}</div>
                <p className="mt-1.5 text-xs text-slate-400">{f.desc}</p>
              </div>
              <a
                href={f.file}
                download
                className="mt-3 flex items-center justify-center gap-1.5 rounded-lg bg-slate-800 px-3 py-2 text-xs font-semibold text-emerald-300 transition hover:bg-emerald-600 hover:text-white"
              >
                <Download className="h-3.5 w-3.5" /> Download CAD File
              </a>
            </div>
          ))}
        </div>

        {/* Step-by-step Physical Build Sequence */}
        <div className="mt-4 rounded-xl border border-slate-800 bg-slate-950/80 p-4">
          <h3 className="mb-2.5 flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-cyan-300">
            <Layers className="h-3.5 w-3.5" /> 4-Step IIT Bombay Prototype Assembly Sequence
          </h3>
          <div className="grid grid-cols-1 gap-3 text-xs text-slate-300 md:grid-cols-4">
            <div className="rounded-lg border border-slate-800 bg-slate-900/70 p-3">
              <div className="font-bold text-white">Step 1 · Plywood & Bezel Box</div>
              <p className="mt-1 text-slate-400">Cut 480×860×145 mm enclosure from SustLabs plywood using <code className="text-cyan-300">laser_cut_plywood_chassis_1to1.svg</code>; wrap outer bevel in matte graphite vinyl + alabaster door.</p>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-900/70 p-3">
              <div className="font-bold text-white">Step 2 · 3× PCB + Shield Plane</div>
              <p className="mt-1 text-slate-400">3D-print 3× <code className="text-cyan-300">pcb_46080mm2_carrier_tray.stl</code> (240×192 mm mock green FR-4 plates), mount on 14 mm standoffs behind 2 mm polycarbonate sheet.</p>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-900/70 p-3">
              <div className="font-bold text-white">Step 3 · DIN + 12-CT Monoblocks</div>
              <p className="mt-1 text-slate-400">Screw 7 DIN rails per drill marks; snap SustLabs MCBs, 36 relay modules &amp; 3× 3D-printed <code className="text-cyan-300">12ch_ct_monoblock_housing.stl</code> bars + 4 Mains CTs + CBCT.</p>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-900/70 p-3">
              <div className="font-bold text-white">Step 4 · Live Demo Hookup</div>
              <p className="mt-1 text-slate-400">Mount laser-cut smoked acrylic dead-front; place 3.5&quot; round screen or tablet inside door dial running this live Ohm·Core Digital Twin + Inverter stack overlay!</p>
            </div>
          </div>
        </div>
      </div>

      {/* Lightbox Modal */}
      {lightbox && (
        <div
          role="dialog" aria-modal="true" aria-label="Concept render preview"
          onKeyDown={(e) => { if (e.key === 'Escape') setLightbox(null); }}
          onClick={() => setLightbox(null)}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/85 p-6 backdrop-blur-sm"
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="relative max-w-5xl overflow-hidden rounded-2xl border border-slate-700 bg-slate-950 shadow-2xl"
          >
            <button
              aria-label="Close render preview" autoFocus
              onClick={() => setLightbox(null)}
              className="absolute right-3 top-3 rounded-lg bg-slate-900/90 p-2 text-slate-200 hover:text-white"
            >
              <X className="h-5 w-5" />
            </button>
            <img src={lightbox.src} alt={lightbox.title} className="max-h-[78vh] w-full object-contain bg-black" />
            <div className="p-4">
              <div className="text-sm font-bold text-emerald-400">{lightbox.title}</div>
              <div className="mt-1 text-xs text-slate-300">{lightbox.caption}</div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
