"""Verify the delivered artifacts with Python's standard library.

Checks are geometric/software consistency checks, not electrical certification.
Run from any directory: python scripts/verify_bundle.py
"""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib
import json
import math
import struct
import zipfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

def triangles(path):
    data = path.read_bytes()
    count = struct.unpack_from('<I', data, 80)[0]
    assert len(data) == 84 + 50 * count, f'{path.name}: invalid binary STL length'
    return [tuple(tuple(v[a:a+3]) for a in (3, 6, 9))
            for v in (struct.unpack_from('<12fH', data, 84 + 50*i) for i in range(count))]

def crosses_vertical(tri, x, y):
    # Barycentric hit against XY-projected triangle; vertical faces are ignored.
    a, b, c = tri
    den = (b[1]-c[1])*(a[0]-c[0]) + (c[0]-b[0])*(a[1]-c[1])
    if abs(den) < 1e-10: return False
    u = ((b[1]-c[1])*(x-c[0]) + (c[0]-b[0])*(y-c[1])) / den
    v = ((c[1]-a[1])*(x-c[0]) + (a[0]-c[0])*(y-c[1])) / den
    return min(u, v, 1-u-v) >= -1e-8

def verify_mesh(path, expected):
    tris = triangles(path)
    edges = Counter(); directions = Counter(); graph = defaultdict(set)
    volume = 0.0
    for triangle in tris:
        assert all(math.isfinite(v) for p in triangle for v in p)
        vertices = [tuple(round(v, 5) for v in p) for p in triangle]
        for i, j in [(0, 1), (1, 2), (2, 0)]:
            a, b = vertices[i], vertices[j]
            assert a != b, f'{path.name}: degenerate edge'
            key = tuple(sorted((a, b))); edges[key] += 1
            directions[key] += 1 if a < b else -1
            graph[a].add(b); graph[b].add(a)
        a, b, c = triangle
        volume += (a[0]*(b[1]*c[2]-b[2]*c[1]) + a[1]*(b[2]*c[0]-b[0]*c[2]) + a[2]*(b[0]*c[1]-b[1]*c[0])) / 6
    assert all(n == 2 for n in edges.values()), f'{path.name}: non-manifold/open edge'
    assert all(n == 0 for n in directions.values()), f'{path.name}: inconsistent face winding'
    assert volume > 0, f'{path.name}: nonpositive signed volume'
    pending = [next(iter(graph))]; visited = set()
    while pending:
        vertex = pending.pop()
        if vertex in visited: continue
        visited.add(vertex); pending.extend(graph[vertex] - visited)
    assert len(visited) == len(graph), f'{path.name}: disconnected shells'
    extents = [max(p[i] for p in graph)-min(p[i] for p in graph) for i in range(3)]
    assert all(abs(a-b) < 0.001 for a, b in zip(extents, expected)), (path.name, extents)
    if path.name.startswith('12ch'):
        probes = [(13+18*i, 13) for i in range(12)] + [(-3, 13), (227, 13)]
    elif path.name.startswith('pcb'):
        probes = [(x, y) for x in [6, 120, 234] for y in [6, 186]]
    else: probes = []
    for x, y in probes:
        assert not any(crosses_vertical(t, x, y) for t in tris), f'{path.name}: blocked bore at {x},{y}'
    return dict(file=path.name, triangles=len(tris), extents_mm=extents, watertight=True,
                winding_consistent=True, connected_solids=1, open_bore_centers=len(probes))

def main():
    fab = ROOT / 'deliverables/fabrication_kit'
    expected = {'12ch_ct_monoblock_housing.stl': (236, 26, 24),
                'pcb_46080mm2_carrier_tray.stl': (240, 192, 18),
                'flush_bezel_latch_handle.stl': (90, 32, 14)}
    result = [verify_mesh(fab/name, bounds) for name, bounds in expected.items()]
    declared = {r['file']: r for r in json.loads((fab/'mesh_verification.json').read_text())}
    for r in result: assert declared[r['file']]['triangles'] == r['triangles']
    for name, dims in [('laser_cut_plywood_chassis_1to1.svg', (480, 860)), ('laser_cut_acrylic_deadfront_1to1.svg', (472, 850))]:
        doc = ET.parse(fab/name).getroot()
        assert doc.get('viewBox') == f'0 0 {dims[0]} {dims[1]}'
        assert doc.get('width') == f'{dims[0]}mm' and doc.get('height') == f'{dims[1]}mm'
        assert '100 mm scale check' in (fab/name).read_text()
    assets = ROOT/'smart-db-prototype/public/assets'
    copied = 0
    for p in (ROOT/'deliverables').rglob('*'):
        if not p.is_file(): continue
        mirror = assets/p.relative_to(ROOT/'deliverables')
        assert mirror.is_file() and hashlib.sha256(p.read_bytes()).digest() == hashlib.sha256(mirror.read_bytes()).digest(), f'Asset copy differs: {p}'
        copied += 1
    deck = ROOT/'deliverables/SustLabs_SmartDB_Techfest_2026_Deck.pptx'
    with zipfile.ZipFile(deck) as z:
        slides = [n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml')]
        assert len(slides) == 17
        text = ' '.join(e.text or '' for n in slides for e in ET.fromstring(z.read(n)).iter() if e.tag.endswith('}t'))
        for claim in ['11.4 ms', '15 Minutes Early', 'Verified Electricity Bill Savings', 'Top 1%', '62020-1-1', '24.6 K', '6.1×']:
            assert claim not in text, f'Withdrawn claim in final deck: {claim}'
    for name in ['ENGINEERING_REVIEW', 'JURY_REVIEW', 'DEMO_GUIDE', 'REQUIREMENTS']:
        assert (ROOT/f'docs/{name}.md').is_file()
    kit=ROOT/'deliverables/physical_kit'
    for name in ['PHYSICAL_BUILD_AND_VERIFICATION.pdf','README.md','carpenter_cutlist_12mm.csv','physical-model-worksheet.template.json']:
        assert (kit/name).is_file(), name
    assert (kit/'PHYSICAL_BUILD_AND_VERIFICATION.pdf').read_bytes().startswith(b'%PDF-')
    blank=json.loads((kit/'physical-model-worksheet.template.json').read_text())
    assert all(v == '' for v in blank['measurements'].values()) and not any(blank['checks'].values())
    for p in kit.glob('*.svg'):
        svg=ET.parse(p).getroot();_,_,w,h=map(float,svg.get('viewBox').split())
        assert abs(float(svg.get('width').removesuffix('mm'))-w)<1e-6
        assert abs(float(svg.get('height').removesuffix('mm'))-h)<1e-6
    import csv
    with (kit/'carpenter_cutlist_12mm.csv').open(encoding='utf-8',newline='') as f: cut={r['part']:r for r in csv.DictReader(f)}
    assert float(cut['Sides']['face_b_mm'])+2*float(cut['Rear']['thickness_mm'])+2.5+1 == 145
    assert float(cut['Top/bottom']['face_a_mm'])+2*float(cut['Sides']['thickness_mm']) == 480
    print(json.dumps(dict(meshes=result, mirrored_files=copied, slides=17, status='PASS'), indent=2))

if __name__ == '__main__': main()
