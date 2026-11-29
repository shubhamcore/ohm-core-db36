import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { CircuitChannel, ScenarioId } from '../data/dbSpec';
import { Layers, DoorOpen, Eye, Cpu, Home, RotateCcw, Shield, Zap } from 'lucide-react';

export interface SelectedPartInfo {
  id: string;
  title: string;
  category: string;
  dims: string;
  standard: string;
  details: string;
  channelId?: string;
}

interface Props {
  channels: CircuitChannel[];
  scenario: ScenarioId;
  islanded: boolean;
  totalWatts: number;
  batterySoc: number;
  onToggleRelay: (id: string) => void;
  onToggleMcb: (id: string) => void;
}

type CameraPreset = 'front' | 'open_34' | 'exploded' | 'side_profile' | 'full_stack';

export const ThreeTwinCanvas: React.FC<Props> = ({
  channels,
  scenario,
  islanded,
  totalWatts,
  batterySoc,
  onToggleRelay,
  onToggleMcb,
}) => {
  const mountRef = useRef<HTMLDivElement | null>(null);

  const [doorOpenPct, setDoorOpenPct] = useState<number>(85);
  const [explodePct, setExplodePct] = useState<number>(0);
  const [removeDeadFront, setRemoveDeadFront] = useState<boolean>(true);
  const [xrayMode, setXrayMode] = useState<boolean>(false);
  const [showStack, setShowStack] = useState<boolean>(true);
  const [showRoom, setShowRoom] = useState<boolean>(true);
  const [selectedPart, setSelectedPart] = useState<SelectedPartInfo | null>({
    id: 'db-overview',
    title: 'OHM·CORE DB-36 Enclosure',
    category: 'Smart Distribution Board',
    dims: '480 (W) × 860 (H) × 145 (D) mm',
    standard: 'IEC 61439-3 review target · IP / IK untested',
    details: 'Click any MCB, Latching Relay, 12-CT Monoblock, 46,080 mm² PCB, CBCT, Inverter, or Battery in 3D to inspect specs & toggle circuits.',
  });

  // Refs for syncing state cleanly into 60fps animation loop
  const stateRef = useRef({
    doorOpenPct,
    explodePct,
    removeDeadFront,
    xrayMode,
    showStack,
    showRoom,
    channels,
    scenario,
  islanded,
    totalWatts,
    batterySoc,
  });
  stateRef.current = {
    doorOpenPct,
    explodePct,
    removeDeadFront,
    xrayMode,
    showStack,
    showRoom,
    channels,
    scenario,
  islanded,
    totalWatts,
    batterySoc,
  };

  const cameraGoalRef = useRef<{ pos: THREE.Vector3; target: THREE.Vector3 } | null>(null);

  const applyPreset = (preset: CameraPreset) => {
    if (preset === 'front') {
      setDoorOpenPct(0);
      setExplodePct(0);
      setRemoveDeadFront(false);
      setXrayMode(false);
      setShowStack(false);
      setShowRoom(true);
      cameraGoalRef.current = { pos: new THREE.Vector3(0, 15.8, 13.5), target: new THREE.Vector3(0, 15.8, 0) };
    } else if (preset === 'open_34') {
      setDoorOpenPct(95);
      setExplodePct(0);
      setRemoveDeadFront(true);
      setXrayMode(false);
      setShowStack(true);
      setShowRoom(true);
      cameraGoalRef.current = { pos: new THREE.Vector3(6.8, 16.5, 11.5), target: new THREE.Vector3(-0.3, 15.6, 0.4) };
    } else if (preset === 'exploded') {
      setDoorOpenPct(0);
      setExplodePct(100);
      setRemoveDeadFront(false);
      setXrayMode(true);
      setShowStack(false);
      setShowRoom(false);
      cameraGoalRef.current = { pos: new THREE.Vector3(13, 18, 24), target: new THREE.Vector3(0, 15.8, 2) };
    } else if (preset === 'side_profile') {
      setDoorOpenPct(0);
      setExplodePct(0);
      setRemoveDeadFront(false);
      setXrayMode(false);
      setShowStack(true);
      setShowRoom(true);
      cameraGoalRef.current = { pos: new THREE.Vector3(13.5, 11.2, 6.0), target: new THREE.Vector3(0, 11.0, 0.8) };
    } else if (preset === 'full_stack') {
      setDoorOpenPct(0);
      setExplodePct(0);
      setRemoveDeadFront(false);
      setXrayMode(false);
      setShowStack(true);
      setShowRoom(true);
      cameraGoalRef.current = { pos: new THREE.Vector3(7.5, 11.5, 19.5), target: new THREE.Vector3(0, 11.0, 0.5) };
    }
  };

  useEffect(() => {
    const container = mountRef.current;
    if (!container) return;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#070B12');
    scene.fog = new THREE.Fog('#070B12', 26, 60);

    const camera = new THREE.PerspectiveCamera(40, container.clientWidth / container.clientHeight, 0.1, 100);
    camera.position.set(7.5, 15.8, 14.5);

    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.target.set(0, 14.2, 0.4);
    controls.minDistance = 4;
    controls.maxDistance = 35;

    // Lighting
    const hemi = new THREE.HemisphereLight('#E2E8F0', '#1E293B', 0.9);
    scene.add(hemi);

    const keyLight = new THREE.DirectionalLight('#FFFBEB', 1.65);
    keyLight.position.set(10, 26, 16);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(2048, 2048);
    keyLight.shadow.camera.near = 2;
    keyLight.shadow.camera.far = 50;
    keyLight.shadow.camera.left = -14;
    keyLight.shadow.camera.right = 14;
    keyLight.shadow.camera.top = 26;
    keyLight.shadow.camera.bottom = -4;
    scene.add(keyLight);

    const fillLight = new THREE.DirectionalLight('#38BDF8', 0.55);
    fillLight.position.set(-12, 14, 10);
    scene.add(fillLight);

    const rimLight = new THREE.PointLight('#10B981', 0.65, 22);
    rimLight.position.set(0, 18, 6);
    scene.add(rimLight);

    // -------------------------------------------------------------------------
    // Dynamic Canvas Texture for Front Circular Ora-Link OLED Dial
    // -------------------------------------------------------------------------
    const dialCanvas = document.createElement('canvas');
    dialCanvas.width = 256;
    dialCanvas.height = 256;
    const dialCtx = dialCanvas.getContext('2d')!;
    const dialTexture = new THREE.CanvasTexture(dialCanvas);
    dialTexture.colorSpace = THREE.SRGBColorSpace;

    const updateDialTexture = () => {
      const { scenario: sc, islanded: onBackup, totalWatts: tw, batterySoc: soc } = stateRef.current;
      dialCtx.fillStyle = '#070D14';
      dialCtx.fillRect(0, 0, 256, 256);

      const accent =
        sc === 'nominal' ? '#10B981' : onBackup ? '#38BDF8' : sc === 'arc_fault' ? '#F59E0B' : '#EF4444';

      // Outer ring
      dialCtx.strokeStyle = '#1E293B';
      dialCtx.lineWidth = 12;
      dialCtx.beginPath();
      dialCtx.arc(128, 128, 104, 0, Math.PI * 2);
      dialCtx.stroke();

      // Active load arc
      const pct = Math.min(1, tw / 12000);
      dialCtx.strokeStyle = accent;
      dialCtx.lineWidth = 12;
      dialCtx.lineCap = 'round';
      dialCtx.beginPath();
      dialCtx.arc(128, 128, 104, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.max(0.12, pct));
      dialCtx.stroke();

      dialCtx.fillStyle = '#94A3B8';
      dialCtx.font = 'bold 18px sans-serif';
      dialCtx.textAlign = 'center';
      dialCtx.fillText('OHM·CORE', 128, 76);

      dialCtx.fillStyle = '#F8FAFC';
      dialCtx.font = 'bold 42px monospace';
      dialCtx.fillText(`${(tw / 1000).toFixed(2)}kW`, 128, 134);

      dialCtx.fillStyle = accent;
      dialCtx.font = 'bold 17px sans-serif';
      const badge =
        sc === 'nominal' ? 'GRID OK · 36 CH' : onBackup ? `BACKUP · ${soc}%` : 'FAULT ISOLATED';
      dialCtx.fillText(badge, 128, 174);

      dialCtx.fillStyle = '#64748B';
      dialCtx.font = '14px monospace';
      dialCtx.fillText('415V 3P · 50Hz', 128, 202);
      dialTexture.needsUpdate = true;
    };

    // Helper for registering clickable parts
    const clickables: THREE.Object3D[] = [];
    const registerPart = (obj: THREE.Object3D, info: SelectedPartInfo) => {
      obj.userData.partInfo = info;
      clickables.push(obj);
    };

    // Materials
    const matAlabaster = new THREE.MeshStandardMaterial({ color: '#E8E3D9', roughness: 0.42, metalness: 0.12 });
    const matGraphite = new THREE.MeshStandardMaterial({ color: '#1E2530', roughness: 0.35, metalness: 0.65 });
    const matChassis = new THREE.MeshStandardMaterial({ color: '#151B24', roughness: 0.5, metalness: 0.55 });
    const matSteel = new THREE.MeshStandardMaterial({ color: '#94A3B8', roughness: 0.3, metalness: 0.85 });
    const matCopper = new THREE.MeshStandardMaterial({ color: '#D97706', roughness: 0.25, metalness: 0.9 });
    const matPcb = new THREE.MeshStandardMaterial({ color: '#065F46', roughness: 0.4, metalness: 0.25 });
    const matShield = new THREE.MeshPhysicalMaterial({
      color: '#F59E0B',
      transparent: true,
      opacity: 0.42,
      roughness: 0.2,
    });
    const matDeadFront = new THREE.MeshPhysicalMaterial({
      color: '#334155',
      transparent: true,
      opacity: 0.62,
      roughness: 0.18,
      metalness: 0.1,
    });
    const matLightbar = new THREE.MeshStandardMaterial({
      color: '#10B981',
      emissive: '#10B981',
      emissiveIntensity: 1.6,
    });

    // -------------------------------------------------------------------------
    // 1. ROOM CONTEXT (Foyer Wall, Oak Slats, Floor, Swing Arc)
    // -------------------------------------------------------------------------
    const roomGroup = new THREE.Group();
    scene.add(roomGroup);

    const floorGeo = new THREE.PlaneGeometry(36, 26);
    const floorMat = new THREE.MeshStandardMaterial({ color: '#111827', roughness: 0.8, metalness: 0.05 });
    const floorMesh = new THREE.Mesh(floorGeo, floorMat);
    floorMesh.rotation.x = -Math.PI / 2;
    floorMesh.receiveShadow = true;
    roomGroup.add(floorMesh);

    const gridHelper = new THREE.GridHelper(32, 32, '#1E293B', '#0F172A');
    gridHelper.position.y = 0.01;
    roomGroup.add(gridHelper);

    const wallMesh = new THREE.Mesh(
      new THREE.BoxGeometry(24, 27, 0.8),
      new THREE.MeshStandardMaterial({ color: '#282623', roughness: 0.9 })
    );
    wallMesh.position.set(0, 13.5, -0.4);
    wallMesh.receiveShadow = true;
    roomGroup.add(wallMesh);

    // Decorative wood slats on right of foyer
    const woodMat = new THREE.MeshStandardMaterial({ color: '#6B4E35', roughness: 0.72 });
    for (let sx = 4.6; sx <= 10.6; sx += 0.36) {
      const slat = new THREE.Mesh(new THREE.BoxGeometry(0.18, 26.8, 0.16), woodMat);
      slat.position.set(sx, 13.4, 0.08);
      slat.castShadow = true;
      roomGroup.add(slat);
    }

    // 110° Door Swing Floor Footprint Arc (projected onto floor y=0.03)
    const swingRadius = 4.8;
    const arcShape = new THREE.Shape();
    arcShape.moveTo(0, 0);
    arcShape.absarc(0, 0, swingRadius, 0, (110 * Math.PI) / 180, false);
    arcShape.lineTo(0, 0);
    const arcGeo = new THREE.ShapeGeometry(arcShape, 36);
    const arcMesh = new THREE.Mesh(
      arcGeo,
      new THREE.MeshBasicMaterial({ color: '#38BDF8', transparent: true, opacity: 0.16, side: THREE.DoubleSide })
    );
    arcMesh.rotation.x = Math.PI / 2;
    arcMesh.position.set(-2.35, 0.03, 1.45);
    roomGroup.add(arcMesh);

    // -------------------------------------------------------------------------
    // 2. VERTICAL INVERTER + BATTERY STACK (Bottom 180mm..1140mm AFF)
    // -------------------------------------------------------------------------
    const stackGroup = new THREE.Group();
    scene.add(stackGroup);

    // Continuous stepped spine
    const spineMesh = new THREE.Mesh(new THREE.BoxGeometry(4.9, 18.8, 0.42), matGraphite);
    spineMesh.position.set(0, 11.0, 0.21);
    spineMesh.castShadow = true;
    stackGroup.add(spineMesh);
    registerPart(spineMesh, {
      id: 'rear-spine',
      title: 'Stepped Structural Raceway Spine',
      category: 'Stack Integration Hardware',
      dims: '480 (W) × 1,840 (H) × 38 (D) mm (concept)',
      standard: 'IEC 61439-1 Segregated AC / DC / SELV',
      details: 'Continuous dark-graphite mounting spine concealing 3 segregated channels: 51.2V DC Battery, 415V AC Grid/Backup, and CAN/RS485 comms.',
    });

    // LiFePO4 Battery (4.8 x 5.0 x 1.90, centered at y=4.3 -> 180..680mm AFF)
    const batteryGroup = new THREE.Group();
    batteryGroup.position.set(0, 4.3, 0.95);
    const batBody = new THREE.Mesh(new THREE.BoxGeometry(4.8, 5.0, 1.9), matAlabaster);
    batBody.castShadow = true;
    batBody.receiveShadow = true;
    const batBezel = new THREE.Mesh(new THREE.BoxGeometry(4.88, 5.08, 1.65), matGraphite);
    batBezel.position.z = -0.1;
    const batLed = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.07, 0.04), new THREE.MeshBasicMaterial({ color: '#10B981' }));
    batLed.position.set(1.3, 1.8, 0.96);
    batteryGroup.add(batBezel, batBody, batLed);
    stackGroup.add(batteryGroup);
    registerPart(batBody, {
      id: 'lifepo4-battery',
      title: 'LiFePO4 Wall-Mount Battery Module',
      category: 'Energy Storage (ESS)',
      dims: '480 (W) × 500 (H) × 190 (D) mm | 180mm AFF',
      standard: 'IEC 62619 · UN 38.3 · 10.24 kWh (51.2V 200Ah)',
      details: '180 mm floor mop/flood clearance. Communicates SOC, cell temp & charge limit via CAN-bus inside concealed rear spine.',
    });

    // Hybrid 3-Phase Inverter (4.8 x 4.4 x 1.75, centered at y=9.2 -> 700..1140mm AFF)
    const invGroup = new THREE.Group();
    invGroup.position.set(0, 9.2, 0.875);
    const invBody = new THREE.Mesh(new THREE.BoxGeometry(4.8, 4.4, 1.75), matAlabaster);
    invBody.castShadow = true;
    const invBezel = new THREE.Mesh(new THREE.BoxGeometry(4.88, 4.48, 1.52), matGraphite);
    invBezel.position.z = -0.1;
    const invDial = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.08, 32), matGraphite);
    invDial.rotation.x = Math.PI / 2;
    invDial.position.set(0, 0.1, 0.88);
    // Side cooling louvers
    for (let ly = -1.4; ly <= 1.4; ly += 0.22) {
      const louver = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.08, 1.1), matGraphite);
      louver.position.set(2.43, ly, 0);
      invGroup.add(louver);
    }
    invGroup.add(invBezel, invBody, invDial);
    stackGroup.add(invGroup);
    registerPart(invBody, {
      id: 'hybrid-inverter',
      title: '10 kW 3-Phase Hybrid Solar Inverter',
      category: 'Power Conversion',
      dims: '480 (W) × 440 (H) × 175 (D) mm | 700–1,140mm AFF',
      standard: 'Proposed inverter; model, thermal spacing and transfer unverified',
      details: 'Stepped 175 mm depth bridges cleanly between 190 mm Battery & 145 mm Smart DB via 20 mm shadow-gap thermal break.',
    });

    // -------------------------------------------------------------------------
    // 3. SMART DB-36 ENCLOSURE & EXPLODING INTERNAL LAYERS (1160..2020mm AFF)
    // -------------------------------------------------------------------------
    const dbRoot = new THREE.Group();
    dbRoot.position.set(0, 15.9, 0); // Center of 8.6-unit box -> 11.6..20.2 units (1160..2020mm)
    scene.add(dbRoot);

    // Layer -2: Steel Enclosure Box (back, left, right, top, bottom walls)
    const chassisGroup = new THREE.Group();
    dbRoot.add(chassisGroup);
    const backWall = new THREE.Mesh(new THREE.BoxGeometry(4.8, 8.6, 0.08), matChassis);
    backWall.position.z = 0.04;
    backWall.receiveShadow = true;
    const leftWall = new THREE.Mesh(new THREE.BoxGeometry(0.08, 8.6, 1.24), matGraphite);
    leftWall.position.set(-2.36, 0, 0.62);
    const rightWall = new THREE.Mesh(new THREE.BoxGeometry(0.08, 8.6, 1.24), matGraphite);
    rightWall.position.set(2.36, 0, 0.62);
    const topWall = new THREE.Mesh(new THREE.BoxGeometry(4.8, 0.08, 1.24), matGraphite);
    topWall.position.set(0, 4.26, 0.62);
    const botWall = new THREE.Mesh(new THREE.BoxGeometry(4.8, 0.08, 1.24), matGraphite);
    botWall.position.set(0, -4.26, 0.62);
    chassisGroup.add(backWall, leftWall, rightWall, topWall, botWall);

    // Slotted side PVC wiring ducts inside chassis
    const ductMat = new THREE.MeshStandardMaterial({ color: '#334155', roughness: 0.7 });
    const ductL = new THREE.Mesh(new THREE.BoxGeometry(0.4, 6.2, 0.45), ductMat);
    ductL.position.set(-1.92, -0.45, 0.58);
    const ductR = new THREE.Mesh(new THREE.BoxGeometry(0.4, 6.2, 0.45), ductMat);
    ductR.position.set(1.92, -0.45, 0.58);
    chassisGroup.add(ductL, ductR);

    // Layer -1: 3 × Phase Intelligence PCBs (240 × 192 mm = 46,080 mm² exact!)
    const pcbGroup = new THREE.Group();
    dbRoot.add(pcbGroup);
    const phaseYOffsets = [1.45, -0.65, -2.75];
    const phaseNames = ['Phase R (L1)', 'Phase Y (L2)', 'Phase B (L3)'];
    phaseYOffsets.forEach((py, idx) => {
      const pcb = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.92, 0.04), matPcb);
      pcb.position.set(0, py, 0.22);
      // DSP + AFE + H-Bridge IC chips on PCB
      const dsp = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.38, 0.06), matGraphite);
      dsp.position.set(-0.55, 0.35, 0.04);
      const afe = new THREE.Mesh(new THREE.BoxGeometry(0.95, 0.26, 0.05), matGraphite);
      afe.position.set(0.35, 0.35, 0.04);
      const led = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 8), new THREE.MeshBasicMaterial({ color: '#10B981' }));
      led.position.set(0.95, 0.7, 0.05);
      pcb.add(dsp, afe, led);
      pcbGroup.add(pcb);
      registerPart(pcb, {
        id: `pcb-${idx}`,
        title: `Phase ${phaseNames[idx]} Intelligence PCB`,
        category: 'SELV Sensing & Control Plane',
        dims: '240 × 192 mm (46,080 mm² exact)',
        standard: 'IEC 60664-1 assessment target · sensing concept',
        details: 'Contains 12-channel 24-bit simultaneous AFE, STM32/DSP arc-fault FFT engine, 12× bistable H-bridge drivers, and opto-isolated RS-485 bus.',
      });
    });

    // Layer 0: 2mm UL94 V-0 Dielectric Isolation Shield
    const shieldGroup = new THREE.Group();
    dbRoot.add(shieldGroup);
    const shieldMesh = new THREE.Mesh(new THREE.BoxGeometry(4.4, 6.4, 0.03), matShield);
    shieldMesh.position.set(0, -0.65, 0.34);
    shieldGroup.add(shieldMesh);
    registerPart(shieldMesh, {
      id: 'dielectric-shield',
      title: 'UL94 V-0 Dielectric Separation Barrier',
      category: 'Electrical Safety Barrier',
      dims: '440 × 640 × 2.0 mm + 14 mm Standoff Gap',
      standard: 'Proposed insulation coordination; untested',
      details: 'Physically separates the 230/415V LV Power Zone from the 3.3V/12V SELV Intelligence PCB plane.',
    });

    // Layer +1: CTs (3 × 12-CT Monoblocks + 4 Mains CTs + 1 CBCT) & Zone 0 Gateway
    const ctGroup = new THREE.Group();
    dbRoot.add(ctGroup);

    // 3 × 12-CT Monoblocks
    phaseYOffsets.forEach((py, pIdx) => {
      const bar = new THREE.Mesh(new THREE.BoxGeometry(2.24, 0.26, 0.24), matGraphite);
      bar.position.set(0, py - 0.85, 0.72);
      for (let c = 0; c < 12; c++) {
        const ring = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.02, 8, 16), matCopper);
        ring.rotation.x = Math.PI / 2;
        ring.position.set(-0.99 + c * 0.18, 0, 0.02);
        bar.add(ring);
      }
      ctGroup.add(bar);
      registerPart(bar, {
        id: `ct-monoblock-${pIdx}`,
        title: `${phaseNames[pIdx]} 12-CT Monoblock Array`,
        category: 'Channel Current Sensing (12 of 41 CTs)',
        dims: '224 × 26 × 24 mm (18 mm Pitch)',
        standard: 'Class 0.5 accuracy target; bandwidth unverified',
        details: 'Consolidates 12 channel CTs into one modular plug-and-play housing aligned 1:1 directly beneath the 12 latching relays, eliminating 24 loose leads.',
      });
    });

    // Zone 0: 4 Mains CTs (R, Y, B, N) + 1 CBCT + PE/N Brass Bars + Edge Gateway
    const mainsCtCols = ['#EF4444', '#F59E0B', '#3B82F6', '#CBD5E1'];
    const mainsLabels = ['Mains CT-R (#37)', 'Mains CT-Y (#38)', 'Mains CT-B (#39)', 'Mains CT-N (#40)'];
    mainsCtCols.forEach((col, i) => {
      const mct = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.28, 0.28), new THREE.MeshStandardMaterial({ color: col, roughness: 0.4 }));
      mct.position.set(-0.65 + i * 0.3, 3.65, 0.72);
      ctGroup.add(mct);
      registerPart(mct, {
        id: `mains-ct-${i}`,
        title: mainsLabels[i],
        category: 'Mains Revenue & Power Quality CT',
        dims: '22 × 28 × 28 mm Toroidal (100A Cl 0.5)',
        standard: 'IEC 61869-2 / IEC 62053-21',
        details: 'Monitors incoming phase/neutral current, THD harmonics, surge sag/swell, and neutral shift imbalances.',
      });
    });

    const cbctMesh = new THREE.Mesh(new THREE.TorusGeometry(0.22, 0.075, 16, 32), new THREE.MeshStandardMaterial({ color: '#10B981', roughness: 0.35 }));
    cbctMesh.position.set(-0.15, 3.05, 0.74);
    ctGroup.add(cbctMesh);
    registerPart(cbctMesh, {
      id: 'cbct-41',
      title: 'CBCT Residual Earth-Leakage Toroid (#41)',
      category: 'Life-Safety Differential Protection',
      dims: '48 mm OD × 22 mm ID × 24 mm',
      standard: 'IEC 62020 (15 mA – 300 mA Sensitivity)',
      details: 'Encompasses R+Y+B+N main conductors to catch 15–30 mA insulation degradation & earth leakage before electrocution or fire.',
    });

    const peBar = new THREE.Mesh(new THREE.BoxGeometry(1.45, 0.16, 0.18), matCopper);
    peBar.position.set(1.35, 3.85, 0.65);
    const nBar = new THREE.Mesh(new THREE.BoxGeometry(1.45, 0.16, 0.18), new THREE.MeshStandardMaterial({ color: '#3B82F6', metalness: 0.5 }));
    nBar.position.set(1.35, 3.58, 0.65);
    const gateway = new THREE.Mesh(new THREE.BoxGeometry(1.35, 0.48, 0.42), matPcb);
    gateway.position.set(1.35, 3.05, 0.68);
    ctGroup.add(peBar, nBar, gateway);

    // Layer +2: Switchgear (1 × 3P MCB + 36 × 1P MCBs + 36 × 1P Latching Relays)
    const switchgearGroup = new THREE.Group();
    dbRoot.add(switchgearGroup);

    const mcb3p = new THREE.Mesh(new THREE.BoxGeometry(0.54, 0.85, 0.73), new THREE.MeshStandardMaterial({ color: '#F1F5F9', roughness: 0.35 }));
    mcb3p.position.set(-1.75, 3.45, 0.76);
    const mcb3pToggle = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.1, 0.16), new THREE.MeshStandardMaterial({ color: '#0F172A' }));
    mcb3pToggle.position.set(0, 0.04, 0.41);
    mcb3p.add(mcb3pToggle);
    switchgearGroup.add(mcb3p);
    registerPart(mcb3p, {
      id: 'main-3p-mcb',
      title: 'Three-Pole Main Incomer MCB (100A)',
      category: 'Main Overcurrent Isolation',
      dims: '54 × 85 × 73 mm (3 DIN Modules)',
      standard: 'IS/IEC 60898-1 · 10 kA Icn · C-Curve',
      details: 'Primary manual & short-circuit isolator feeding the R/Y/B busbar riser network in Zone 0.',
    });

    // Store refs to update 36 MCB toggles + 36 Relay LEDs dynamically
    const mcbToggleMeshes: Record<string, THREE.Mesh> = {};
    const relayLedMeshes: Record<string, THREE.Mesh> = {};
    const phaseColorMap = { R: '#EF4444', Y: '#F59E0B', B: '#3B82F6' };

    channels.forEach((ch) => {
      const pIdx = ch.phase === 'R' ? 0 : ch.phase === 'Y' ? 1 : 2;
      const py = phaseYOffsets[pIdx];
      const cx = -0.99 + (ch.slotInPhase - 1) * 0.18;

      // 1P MCB
      const mcb = new THREE.Mesh(
        new THREE.BoxGeometry(0.165, 0.82, 0.72),
        new THREE.MeshStandardMaterial({ color: '#F1F5F9', roughness: 0.4 })
      );
      mcb.position.set(cx, py + 0.44, 0.76);
      const tog = new THREE.Mesh(
        new THREE.BoxGeometry(0.11, 0.09, 0.16),
        new THREE.MeshStandardMaterial({ color: phaseColorMap[ch.phase], roughness: 0.3 })
      );
      tog.position.set(0, 0.04, 0.4);
      mcb.add(tog);
      mcbToggleMeshes[ch.id] = tog;
      switchgearGroup.add(mcb);
      registerPart(mcb, {
        id: `mcb-${ch.id}`,
        title: `${ch.id} MCB (${ch.mcbRatingA}A) — ${ch.name}`,
        category: `Phase ${ch.phase} Branch Protection`,
        dims: '18 × 85 × 73 mm (1 DIN Module)',
        standard: 'IS/IEC 60898-1 · 10 kA',
        details: `${ch.appliance} | ${ch.baseWatts}W | CT: ${ch.ctId}. Click Toggle button below to simulate MCB trip/reset.`,
        channelId: ch.id,
      });

      // 1P Latching Relay
      const rel = new THREE.Mesh(
        new THREE.BoxGeometry(0.165, 0.76, 0.62),
        new THREE.MeshStandardMaterial({ color: '#CBD5E1', roughness: 0.45 })
      );
      rel.position.set(cx, py - 0.38, 0.71);
      const led = new THREE.Mesh(
        new THREE.SphereGeometry(0.032, 8, 8),
        new THREE.MeshBasicMaterial({ color: '#10B981' })
      );
      led.position.set(0, 0.16, 0.33);
      rel.add(led);
      relayLedMeshes[ch.id] = led;
      switchgearGroup.add(rel);
      registerPart(rel, {
        id: `relay-${ch.id}`,
        title: `${ch.id} Bistable Latching Relay — ${ch.name}`,
        category: `Phase ${ch.phase} Autonomous Actuator`,
        dims: '18 × 78 × 62 mm (0W Hold Power)',
        standard: 'IEC 61810-1 · <12 ms Trip Latency',
        details: `Priority: ${ch.priority} | Appliance: ${ch.appliance} | Temp: ${ch.tempC}°C. Click Toggle Relay to actuate remotely.`,
        channelId: ch.id,
      });
    });

    // Layer +3: Smoked Translucent IP2XC Dead-Front Escutcheon
    const deadFrontGroup = new THREE.Group();
    dbRoot.add(deadFrontGroup);
    const dfMesh = new THREE.Mesh(new THREE.BoxGeometry(4.56, 8.32, 0.04), matDeadFront);
    dfMesh.position.set(0, 0, 1.15);
    deadFrontGroup.add(dfMesh);
    registerPart(dfMesh, {
      id: 'deadfront',
      title: 'IP2XC Polycarbonate Dead-Front Escutcheon',
      category: 'Finger-Safe Service Shroud',
      dims: '456 × 832 × 2.5 mm (UL94 V-0)',
      standard: 'IEC 60529 IP2XC · Tool-Less Quarter-Turn',
      details: 'Exposes only MCB toggles & relay status indicators while preventing accidental human contact with live busbars & terminals.',
    });

    // Layer +4: Hinged Outer Door (Pivots around left edge x = -2.38, z = 1.32)
    const doorPivot = new THREE.Group();
    doorPivot.position.set(-2.38, 0, 1.32);
    dbRoot.add(doorPivot);

    const doorGroup = new THREE.Group();
    doorGroup.position.set(2.38, 0, 0);
    doorPivot.add(doorGroup);

    const doorBezel = new THREE.Mesh(new THREE.BoxGeometry(4.82, 8.62, 0.14), matGraphite);
    doorBezel.position.z = -0.02;
    const doorPanel = new THREE.Mesh(new THREE.BoxGeometry(4.62, 8.42, 0.12), matAlabaster);
    doorPanel.position.z = 0.03;
    doorPanel.castShadow = true;

    // Circular Ora-Link OLED Dial on front door
    const dialRim = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.08, 32), matGraphite);
    dialRim.rotation.x = Math.PI / 2;
    dialRim.position.set(0, 0.1, 0.09);
    const dialFace = new THREE.Mesh(
      new THREE.CircleGeometry(0.37, 32),
      new THREE.MeshBasicMaterial({ map: dialTexture })
    );
    dialFace.position.set(0, 0.1, 0.135);

    // Right edge vertical RGBW telemetry lightbar
    const lightbar = new THREE.Mesh(new THREE.BoxGeometry(0.08, 8.0, 0.06), matLightbar);
    lightbar.position.set(2.26, 0, 0.09);

    doorGroup.add(doorBezel, doorPanel, dialRim, dialFace, lightbar);
    registerPart(doorPanel, {
      id: 'outer-door',
      title: 'Architectural Outer Door + Ora-Link Dial',
      category: 'Industrial Design Envelope',
      dims: '480 × 860 × 14 mm Leaf (23 mm Cavity)',
      standard: 'RAL 9002 CRCA + 6063-T5 Bezel · IP42 / IK08',
      details: 'Concealed 110° SUS-304 pivot hinges, flush magnetic detent push-latch, braided 6 mm² Cu PE bonding strap, and ambient lightguide.',
    });

    // -------------------------------------------------------------------------
    // Raycasting on Click (differentiate drag vs click)
    // -------------------------------------------------------------------------
    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    let downX = 0;
    let downY = 0;

    const onPointerDown = (e: PointerEvent) => {
      downX = e.clientX;
      downY = e.clientY;
    };

    const onPointerUp = (e: PointerEvent) => {
      if (Math.hypot(e.clientX - downX, e.clientY - downY) > 6) return;
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(clickables, false);
      if (hits.length > 0) {
        const info = hits[0].object.userData.partInfo as SelectedPartInfo | undefined;
        if (info) setSelectedPart(info);
      }
    };

    renderer.domElement.addEventListener('pointerdown', onPointerDown);
    renderer.domElement.addEventListener('pointerup', onPointerUp);

    // Resize Observer
    const handleResize = () => {
      if (!container) return;
      camera.aspect = container.clientWidth / container.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(container.clientWidth, container.clientHeight);
    };
    window.addEventListener('resize', handleResize);

    // -------------------------------------------------------------------------
    // 60FPS Animation Loop
    // -------------------------------------------------------------------------
    let animId = 0;
    let curDoorRad = 0;
    let curExplode = 0;
    let frameCount = 0;

    const animate = () => {
      animId = requestAnimationFrame(animate);
      const st = stateRef.current;

      // Smoothly interpolate door swing & explode factor
      const targetDoorRad = -((st.doorOpenPct / 100) * 110 * Math.PI) / 180;
      curDoorRad += (targetDoorRad - curDoorRad) * 0.12;
      doorPivot.rotation.y = curDoorRad;

      const targetExplode = st.explodePct / 100;
      curExplode += (targetExplode - curExplode) * 0.1;

      chassisGroup.position.z = -1.6 * curExplode;
      pcbGroup.position.z = -0.6 * curExplode;
      shieldGroup.position.z = 0.6 * curExplode;
      ctGroup.position.z = 1.9 * curExplode;
      switchgearGroup.position.z = 3.2 * curExplode;
      deadFrontGroup.position.z = 4.6 * curExplode;
      doorPivot.position.z = 1.32 + 6.1 * curExplode;

      deadFrontGroup.visible = !st.removeDeadFront || curExplode > 0.08;
      stackGroup.visible = st.showStack;
      roomGroup.visible = st.showRoom;

      // X-Ray mode adjusts outer walls & door opacity
      matAlabaster.transparent = st.xrayMode;
      matAlabaster.opacity = st.xrayMode ? 0.22 : 1.0;
      matChassis.transparent = st.xrayMode;
      matChassis.opacity = st.xrayMode ? 0.25 : 1.0;

      // Update lightbar color based on scenario
      const barCol =
        st.scenario === 'nominal'
          ? '#10B981'
          : st.islanded
          ? '#38BDF8'
          : st.scenario === 'arc_fault'
          ? '#F59E0B'
          : '#EF4444';
      matLightbar.color.set(barCol);
      matLightbar.emissive.set(barCol);

      // Update live 36 MCB toggles & 36 Relay LEDs
      for (const ch of st.channels) {
        const tog = mcbToggleMeshes[ch.id];
        if (tog) {
          tog.position.y = ch.mcbOn ? 0.06 : -0.1;
          tog.rotation.x = ch.mcbOn ? -0.35 : 0.45;
        }
        const led = relayLedMeshes[ch.id];
        if (led) {
          const mat = led.material as THREE.MeshBasicMaterial;
          if (!ch.mcbOn || ch.relayState === 'FAULT_ISOLATED') mat.color.set('#EF4444');
          else if (ch.relayState === 'SHED') mat.color.set('#F59E0B');
          else if (ch.relayState === 'OPEN') mat.color.set('#475569');
          else mat.color.set('#10B981');
        }
      }

      if (frameCount % 15 === 0) updateDialTexture();
      frameCount++;

      // Smooth camera tween if preset triggered
      if (cameraGoalRef.current) {
        camera.position.lerp(cameraGoalRef.current.pos, 0.1);
        controls.target.lerp(cameraGoalRef.current.target, 0.1);
        if (camera.position.distanceTo(cameraGoalRef.current.pos) < 0.08) {
          cameraGoalRef.current = null;
        }
      }

      controls.update();
      renderer.render(scene, camera);
    };

    updateDialTexture();
    animate();

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener('resize', handleResize);
      renderer.domElement.removeEventListener('pointerdown', onPointerDown);
      renderer.domElement.removeEventListener('pointerup', onPointerUp);
      controls.dispose();
      scene.traverse(object => {
        const mesh = object as THREE.Mesh;
        mesh.geometry?.dispose();
        const materials = Array.isArray(mesh.material) ? mesh.material : mesh.material ? [mesh.material] : [];
        materials.forEach(material => material.dispose());
      });
      dialTexture.dispose();
      renderer.dispose();
      if (renderer.domElement.parentNode === container) {
        container.removeChild(renderer.domElement);
      }
    };
  }, []);

  // Resolve live channel details if a channel was clicked
  const liveSelectedChannel = selectedPart?.channelId
    ? channels.find((c) => c.id === selectedPart.channelId)
    : undefined;

  return (
    <div className="relative h-[calc(100vh-140px)] min-h-[640px] w-full overflow-hidden rounded-xl border border-slate-800 bg-[#070B12]">
      <div ref={mountRef} className="h-full w-full cursor-grab active:cursor-grabbing" />

      {/* Top Left Camera Presets */}
      <div className="absolute left-4 top-4 flex flex-wrap gap-2">
        {(
          [
            ['open_34', '3/4 Open Inspection'],
            ['front', 'Closed in Room'],
            ['exploded', 'Exploded CAD Layers'],
            ['side_profile', 'Stepped Side Profile'],
            ['full_stack', 'Full Wall Stack'],
          ] as [CameraPreset, string][]
        ).map(([preset, label]) => (
          <button
            key={preset}
            onClick={() => applyPreset(preset)}
            className="rounded-lg border border-slate-700/80 bg-slate-900/90 px-3 py-1.5 text-xs font-semibold text-slate-200 backdrop-blur-md transition hover:border-emerald-400/70 hover:text-emerald-300"
          >
            {label}
          </button>
        ))}
      </div>

      {/* Bottom Left Engineering Controls */}
      <div className="absolute bottom-4 left-4 w-[min(20rem,calc(100%-2rem))] rounded-xl border border-slate-800 bg-slate-950/90 p-4 shadow-2xl backdrop-blur-md">
        <div className="mb-3 flex items-center justify-between">
          <span className="text-xs font-bold uppercase tracking-wider text-emerald-400">
            CAD Kinematics & Layers
          </span>
          <button
            onClick={() => applyPreset('open_34')}
            className="flex items-center gap-1 text-[11px] text-slate-400 hover:text-white"
          >
            <RotateCcw className="h-3 w-3" /> Reset
          </button>
        </div>

        <div className="space-y-3">
          <div>
            <div className="mb-1 flex justify-between text-xs">
              <span className="flex items-center gap-1.5 text-slate-300">
                <DoorOpen className="h-3.5 w-3.5 text-cyan-400" /> Door Swing
              </span>
              <span className="font-mono text-cyan-300">{Math.round((doorOpenPct / 100) * 110)}° / 110°</span>
            </div>
            <input
              type="range"
              aria-label="CAD layer control"
              min={0}
              max={100}
              value={doorOpenPct}
              onChange={(e) => setDoorOpenPct(Number(e.target.value))}
              className="w-full accent-cyan-400"
            />
          </div>

          <div>
            <div className="mb-1 flex justify-between text-xs">
              <span className="flex items-center gap-1.5 text-slate-300">
                <Layers className="h-3.5 w-3.5 text-emerald-400" /> Explode Layers
              </span>
              <span className="font-mono text-emerald-300">{explodePct}%</span>
            </div>
            <input
              type="range"
              aria-label="CAD layer control"
              min={0}
              max={100}
              value={explodePct}
              onChange={(e) => setExplodePct(Number(e.target.value))}
              className="w-full accent-emerald-400"
            />
          </div>

          <div className="grid grid-cols-2 gap-2 pt-1">
            <button
              onClick={() => setRemoveDeadFront(!removeDeadFront)}
              className={`flex items-center justify-center gap-1.5 rounded-lg border px-2 py-1.5 text-[11px] font-medium transition ${
                removeDeadFront
                  ? 'border-emerald-500/60 bg-emerald-500/15 text-emerald-300'
                  : 'border-slate-700 bg-slate-900 text-slate-400'
              }`}
            >
              <Shield className="h-3.5 w-3.5" /> {removeDeadFront ? 'Shroud Off' : 'IP2XC Shroud'}
            </button>

            <button
              onClick={() => setXrayMode(!xrayMode)}
              className={`flex items-center justify-center gap-1.5 rounded-lg border px-2 py-1.5 text-[11px] font-medium transition ${
                xrayMode
                  ? 'border-amber-500/60 bg-amber-500/15 text-amber-300'
                  : 'border-slate-700 bg-slate-900 text-slate-400'
              }`}
            >
              <Eye className="h-3.5 w-3.5" /> X-Ray PCBs
            </button>

            <button
              onClick={() => setShowStack(!showStack)}
              className={`flex items-center justify-center gap-1.5 rounded-lg border px-2 py-1.5 text-[11px] font-medium transition ${
                showStack
                  ? 'border-cyan-500/60 bg-cyan-500/15 text-cyan-300'
                  : 'border-slate-700 bg-slate-900 text-slate-400'
              }`}
            >
              <Cpu className="h-3.5 w-3.5" /> Inv + Battery
            </button>

            <button
              onClick={() => setShowRoom(!showRoom)}
              className={`flex items-center justify-center gap-1.5 rounded-lg border px-2 py-1.5 text-[11px] font-medium transition ${
                showRoom
                  ? 'border-indigo-500/60 bg-indigo-500/15 text-indigo-300'
                  : 'border-slate-700 bg-slate-900 text-slate-400'
              }`}
            >
              <Home className="h-3.5 w-3.5" /> Room & Swing
            </button>
          </div>
        </div>
      </div>

      {/* Right Component Inspector Card */}
      {selectedPart && (
        <div className="absolute right-4 top-20 hidden md:block w-84 rounded-xl border border-slate-700/80 bg-slate-950/92 p-4 shadow-2xl backdrop-blur-md">
          <div className="mb-1 flex items-center justify-between">
            <span className="rounded bg-emerald-500/15 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-emerald-400">
              {selectedPart.category}
            </span>
            <span className="font-mono text-[10px] text-slate-500">CLICK 3D PART</span>
          </div>
          <h3 className="mt-1 text-sm font-bold text-white">{selectedPart.title}</h3>
          <div className="mt-2 space-y-1.5 rounded-lg bg-slate-900/90 p-2.5 text-xs">
            <div className="flex justify-between gap-2">
              <span className="text-slate-400">Dimensions:</span>
              <span className="font-mono text-cyan-300 text-right">{selectedPart.dims}</span>
            </div>
            <div className="flex justify-between gap-2">
              <span className="text-slate-400">Standard:</span>
              <span className="font-mono text-amber-300 text-right">{selectedPart.standard}</span>
            </div>
          </div>
          <p className="mt-2.5 text-xs leading-relaxed text-slate-300">{selectedPart.details}</p>

          {liveSelectedChannel && (
            <div className="mt-3 border-t border-slate-800 pt-3">
              <div className="mb-2 flex items-center justify-between text-xs">
                <span className="text-slate-400">Live Channel Telemetry:</span>
                <span className="font-mono font-bold text-emerald-400">
                  {liveSelectedChannel.mcbOn && liveSelectedChannel.relayState === 'CLOSED'
                    ? `${liveSelectedChannel.baseWatts} W · ${(liveSelectedChannel.baseWatts / 230).toFixed(2)} A`
                    : '0 W (ISOLATED)'}
                </span>
              </div>
              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => onToggleRelay(liveSelectedChannel.id)}
                  className="flex items-center justify-center gap-1 rounded-lg bg-emerald-600 px-2.5 py-1.5 text-xs font-semibold text-white transition hover:bg-emerald-500"
                >
                  <Zap className="h-3.5 w-3.5" />
                  {liveSelectedChannel.relayState === 'CLOSED' ? 'Open Relay' : 'Close Relay'}
                </button>
                <button
                  onClick={() => onToggleMcb(liveSelectedChannel.id)}
                  className="rounded-lg border border-slate-700 bg-slate-800 px-2.5 py-1.5 text-xs font-semibold text-slate-200 transition hover:border-rose-500"
                >
                  {liveSelectedChannel.mcbOn ? 'Trip MCB' : 'Reset MCB'}
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
