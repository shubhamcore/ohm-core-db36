"""Repair the supplied prototype solids using boolean unions and through bores.

Preserves nominal design envelopes. Units are millimetres. These are visual
prototype parts, not validated insulation, CT cores, or production DIN clips.
Requires: numpy, trimesh, manifold3d. Run from any working directory.
"""
from pathlib import Path
import json
import manifold3d as m
import trimesh

ROOT = Path(__file__).resolve().parents[1]

def box(x, y, z, w, h, d):
    return m.Manifold.cube((w, h, d)).translate((x, y, z))

def cylinder(x, y, z, radius, height):
    return m.Manifold.cylinder(height, radius, circular_segments=48).translate((x, y, z))

def build(output=None):
    out = Path(output) if output else ROOT / 'deliverables/fabrication_kit'
    out.mkdir(parents=True, exist_ok=True)
    ct = box(0, 0, 0, 224, 26, 4) + box(-6, 4, 0, 6, 18, 10) + box(224, 4, 0, 6, 18, 10)
    ct += box(90, 22, 4, 44, 4, 12)
    for i in range(12):
        ct += cylinder(13 + 18 * i, 13, 4, 8.4, 20)
    for i in range(12):
        ct -= cylinder(13 + 18 * i, 13, -1, 4.5, 26)
    for x in [-3, 227]:
        ct -= cylinder(x, 13, -1, 1.6, 12)

    pcb = box(0, 0, 0, 240, 8, 4) + box(0, 184, 0, 240, 8, 4)
    for x, width in [(0, 8), (116, 8), (232, 8)]:
        pcb += box(x, 8, 0, width, 176, 4)
    for x in [6, 120, 234]:
        for y in [6, 186]:
            pcb += cylinder(x, y, 4, 4.5, 14)
    for x in [6, 120, 234]:
        for y in [6, 186]:
            pcb -= cylinder(x, y, -1, 1.8, 20)

    latch = box(0, 0, 0, 90, 32, 3)
    for x in [6, 72]:
        latch += box(x, 4, 3, 12, 24, 11)
    for y in [4, 24]:
        latch += box(18, y, 3, 54, 4, 11)

    report = []
    for name, solid in [('12ch_ct_monoblock_housing.stl', ct), ('pcb_46080mm2_carrier_tray.stl', pcb), ('flush_bezel_latch_handle.stl', latch)]:
        mesh = solid.to_mesh()
        t = trimesh.Trimesh(vertices=mesh.vert_properties[:, :3], faces=mesh.tri_verts, process=True)
        assert t.is_watertight and t.is_winding_consistent and t.volume > 0, name
        t.export(out / name)
        reopened = trimesh.load(out / name)
        assert reopened.is_watertight and reopened.is_winding_consistent
        # A closed manifold is necessary, not proof of fit, strength or insulation.
        report.append(dict(file=name, triangles=len(reopened.faces), extents_mm=reopened.extents.tolist(),
                           volume_mm3=float(reopened.volume), watertight=True, winding_consistent=True,
                           connected_solids=len(solid.decompose())))
    (out / 'mesh_verification.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    return report

if __name__ == '__main__':
    print(json.dumps(build(), indent=2))
