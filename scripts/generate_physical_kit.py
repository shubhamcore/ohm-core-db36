"""Generate ruler-friendly, non-energized form-model assets; no CAD rebuild.

Python standard library only. SVG dimensions are mm. Red = cut; blue = fold or
engrave; dark lines = labels. Do not send these files directly to a cutter without
separating operations. Cardboard nets are open-backed visual envelopes.
"""
from pathlib import Path
import csv
import json
from html import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'deliverables/physical_kit'

def start(width, height, title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" height="{height}mm" viewBox="0 0 {width} {height}">', f'<title>{escape(title)}</title>', '<rect width="100%" height="100%" fill="white"/>']

def text(x, y, label, size=4, color='#172033', anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(label)}</text>'

def rect(x, y, w, h, color='#d22', fill='none', dash=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{color}" stroke-width="0.3"{(" stroke-dasharray=" + chr(34) + dash + chr(34)) if dash else ""}/>'

def save(name, lines):
    (OUT/name).write_text('\n'.join(lines+['</svg>']), encoding='utf-8')

def row_net(name, height, depth, label):
    w = 216; margin = 10
    lines = start(w+2*depth+2*margin, height+2*depth+2*margin, f'{label}: open-back card model, 216 x {height} x {depth} mm')
    x, y = depth+margin, depth+margin
    # Continuous cross outline: cut perimeter, fold central face edges.
    points = [(x,y-depth),(x+w,y-depth),(x+w,y),(x+w+depth,y),(x+w+depth,y+height),(x+w,y+height),(x+w,y+height+depth),(x,y+height+depth),(x,y+height),(x-depth,y+height),(x-depth,y),(x,y)]
    lines.append('<polygon points="'+' '.join(f'{a},{b}' for a,b in points)+'" fill="none" stroke="#d22" stroke-width="0.3"/>')
    lines.append(rect(x,y,w,height,'#1265c5',dash='2 1'))
    for i in range(1,12):
        lines.append(f'<line x1="{x+18*i}" y1="{y}" x2="{x+18*i}" y2="{y+height}" stroke="#777" stroke-width="0.2"/>')
    for i in range(12): lines.append(text(x+9+18*i,y+height/2,f'{i+1:02}',4,anchor='middle'))
    lines += [text(x+108,y-8,f'{label}: 12 visual positions, 18 mm pitch',4,anchor='middle'), text(x+108,y+height+12,f'{depth} mm fold depth; tape corners; leave rear open',4,anchor='middle'), text(10,6,'NON-ENERGIZED MOCKUP | red cut, blue fold | print at 100%, measure first',3)]
    lines += [f'<line x1="{x}" y1="{y+height+25}" x2="{x+100}" y2="{y+height+25}" stroke="#1265c5" stroke-width="0.4"/>',text(x,y+height+31,'100 mm scale check',3)]
    save(name,lines)

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    row_net('mcb_row_card_net.svg',85,73,'MCB row')
    row_net('relay_row_card_net.svg',78,62,'Relay row')
    lines=start(270,222,'240 x 192 mm flat PCB representation')
    lines += [rect(15,15,240,192),text(135,103,'PCB CARD: 240 x 192 mm',7,anchor='middle'),text(135,115,'46,080 mm2 footprint; no populated PCB fit claim',4,anchor='middle'), text(15,217,'Make 3. Measure thickness; laminate only as needed for the stated model.',3)]
    save('pcb_card_240x192.svg',lines)
    lines=start(254,66,'224 x 26 mm CT strip face; mounting tabs make 236 mm overall')
    lines += [rect(15,15,224,26), rect(9,19,6,18),rect(239,19,6,18)]
    for i in range(12):
        cx=28+18*i
        lines += [f'<circle cx="{cx}" cy="28" r="4.5" stroke="#172033" stroke-width="0.3" fill="none"/>',text(cx,49,f'{i+1:02}',3,anchor='middle')]
    lines += [text(127,8,'CT FACE: copy 3; rings are visual sensor positions, not CT cores',3,anchor='middle'),text(15,61,'224 mm body / 236 mm with tabs. Use a 24 mm-deep card support.',3)]
    save('ct_strip_card_face.svg',lines)
    lines=start(480,860,'1:1 physical model placement; origin outside backplate top-left')
    lines += [rect(0.5,0.5,479,859,'#111'),rect(12,12,456,836,'#777',dash='3 2'),text(240,24,'OHM CORE: NON-ENERGIZED PLACEMENT GUIDE',6,anchor='middle')]
    lines += [rect(24,44,54,85,'#333',fill='#eee'),text(51,86,'3P MAIN',4,anchor='middle')]
    for i,label in enumerate(['CT-R','CT-Y','CT-B','CT-N','CBCT']):
        x=112+35*i;lines += [rect(x,44,28,32,'#333'),text(x+14,62,label,3,anchor='middle')]
    lines += [rect(302,44,128,30,'#333'),text(366,62,'N / PE BAR MODELS',4,anchor='middle'),rect(302,86,128,43,'#333'),text(366,108,'GATEWAY / PSU MODELS',4,anchor='middle')]
    for x in [16,419]:lines += [rect(x,165,45,645,'#777',fill='#eee')]
    for idx,phase in enumerate(['R','Y','B']):
        y=165+215*idx
        lines += [rect(120,y+11,240,192,'#16816a',dash='3 2'),text(240,y+8,f'PHASE {phase}: rear PCB outline dashed',4,anchor='middle'),rect(132,y+16,216,85,'#333'),rect(132,y+105,216,78,'#333'),rect(128,y+186,224,26,'#16816a')]
        for i in range(12):
            cx=141+18*i
            lines += [text(cx,y+52,f'{phase}{i+1:02}',3,anchor='middle'),text(cx,y+140,f'K{i+1:02}',3,anchor='middle'),f'<circle cx="{cx}" cy="{y+199}" r="4.5" fill="none" stroke="#333" stroke-width="0.3"/>']
            if i:lines += [f'<line x1="{132+18*i}" y1="{y+16}" x2="{132+18*i}" y2="{y+101}" stroke="#aaa" stroke-width="0.2"/>',f'<line x1="{132+18*i}" y1="{y+105}" x2="{132+18*i}" y2="{y+183}" stroke="#aaa" stroke-width="0.2"/>']
            lines += [rect(372,y+30+6.2*i,42,6,'#777')]
        lines += [text(393,y+116,'TERM x12',3,anchor='middle')]
    lines += [text(240,832,'All positions are nominal mock envelopes. Fit real devices before apertures.',4,anchor='middle'),f'<line x1="150" y1="843" x2="250" y2="843" stroke="#1265c5" stroke-width="0.4"/>',text(270,845,'100 mm',3)]
    save('physical_layout_1to1.svg',lines)
    with (OUT/'carpenter_cutlist_12mm.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['part','quantity','face_a_mm','face_b_mm','thickness_mm','note'])
        w.writerows([['Rear',1,480,860,12,'full outside outline'],['Door',1,480,860,12,'overlay; hinge projection measured separately'],['Sides',2,860,117.5,12,'between rear and cover'],['Top/bottom',2,456,117.5,12,'between side walls'],['Dead-front model',1,472,850,2.5,'overlay; removable; apertures after fit'],['Cover support cleats',6,20,20,12,'offcuts; locate under actual fixing holes']])
    record={'schemaVersion':1,'recordType':'team-reported physical form-model worksheet','createdAt':'','measurements':{k:'' for k in ['width','height','depth','doorInside','highestProjection','doorUncertainty','projectionUncertainty','swing']},'checks':{k:False for k in ['unpowered','inventory','pcb','routing','cycles','access','stability','display','stack','photos']},'electricalCertification':False}
    (OUT/'physical-model-worksheet.template.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print('Generated five SVG templates, a carpenter cut list and a blank physical worksheet.')

if __name__=='__main__':main()
