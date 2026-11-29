"""Render the exact physical finish plan as a readable A4 handout.

Requires reportlab; the app's bundled Python runtime includes it. Source remains
docs/PHYSICAL_FINISH_PLAN.md. This does not rebuild the presentation or product.
"""
from pathlib import Path
from html import escape
import re
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'deliverables/physical_kit/PHYSICAL_BUILD_AND_VERIFICATION.pdf'

def ascii_text(value):
    for a,b in [('×',' x '),('±','+/-'),('−','-'),('–','-'),('—','-'),('≥','>='),('≤','<='),('°',' deg'),('“','"'),('”','"'),('’',"'")]:value=value.replace(a,b)
    return value

def inline(value):
    value=escape(ascii_text(value))
    value=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link href="\2" color="#126075">\1</link>',value)
    value=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',value)
    value=re.sub(r'`([^`]+)`',r'<font face="Courier" size="8.4">\1</font>',value)
    return value

def main():
    OUT.parent.mkdir(parents=True,exist_ok=True)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='GuideTitle',fontName='Helvetica-Bold',fontSize=23,leading=28,textColor=colors.HexColor('#103a47'),spaceAfter=13))
    styles.add(ParagraphStyle(name='GuideHeading',fontName='Helvetica-Bold',fontSize=13,leading=17,textColor=colors.HexColor('#126075'),spaceBefore=15,spaceAfter=7,keepWithNext=True))
    styles.add(ParagraphStyle(name='GuideBody',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=8,splitLongWords=True,allowWidows=0,allowOrphans=0))
    styles.add(ParagraphStyle(name='GuideCode',fontName='Courier',fontSize=8.1,leading=12,spaceAfter=8,backColor=colors.HexColor('#eef3f5'),borderPadding=7,splitLongWords=True))
    styles.add(ParagraphStyle(name='GuideCell',fontName='Helvetica',fontSize=8.5,leading=11,spaceAfter=0))
    styles.add(ParagraphStyle(name='GuideHeaderCell',parent=styles['GuideCell'],fontName='Helvetica-Bold',textColor=colors.white))
    story=[];lines=(ROOT/'docs/PHYSICAL_FINISH_PLAN.md').read_text(encoding='utf-8').splitlines();i=0
    while i<len(lines):
        line=lines[i].strip()
        if not line:i+=1;continue
        if line.startswith('# '):
            story += [Paragraph('OHM CORE DB-36',styles['GuideTitle']),Paragraph('Physical build and verification guide',styles['GuideHeading']),Paragraph('A practical completion plan for an unpowered exhibition model. No printer, laser cutter, inverter or battery is required. Revision: 29 November 2026.',styles['GuideBody'])];i+=1;continue
        if line.startswith('## '):story.append(Paragraph(inline(line[3:]),styles['GuideHeading']));i+=1;continue
        if line.startswith('```'):
            i+=1;code=[]
            while i<len(lines) and not lines[i].strip().startswith('```'):code.append(lines[i]);i+=1
            story.append(Paragraph('<br/>'.join(escape(ascii_text(c)) for c in code),styles['GuideCode']));i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                cells=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',c or '-') for c in cells):rows.append(cells)
                i+=1
            width=A4[0]-36*mm
            ratios={2:[.30,.70],3:[.42,.18,.40],4:[.37,.09,.34,.20]}.get(len(rows[0]))
            colwidths=[width*r for r in ratios] if ratios else None
            data=[[Paragraph(inline(c),styles['GuideHeaderCell'] if j==0 else styles['GuideCell']) for c in row] for j,row in enumerate(rows)]
            table=Table(data,colWidths=colwidths,repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#126075')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,1),(-1,-1),.35,colors.HexColor('#cad5db'))]))
            story += [KeepTogether([table]),Spacer(1,9)];continue
        paragraph=[line];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','```')):
            paragraph.append(lines[i].strip());i+=1
        story.append(Paragraph(inline(' '.join(paragraph)),styles['GuideBody']))
    def page(canvas,doc):
        canvas.saveState();canvas.setStrokeColor(colors.HexColor('#126075'));canvas.setLineWidth(1)
        canvas.line(18*mm,282*mm,A4[0]-18*mm,282*mm)
        canvas.setFont('Helvetica',7.5);canvas.setFillColor(colors.HexColor('#526673'))
        canvas.drawString(18*mm,12*mm,'OHM CORE | Form-model checks only; no electrical certification')
        canvas.drawRightString(A4[0]-18*mm,12*mm,str(doc.page));canvas.restoreState()
    doc=SimpleDocTemplate(str(OUT),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=20*mm,bottomMargin=20*mm,title='OHM CORE DB36 - Physical Build and Verification',author='OHM CORE project')
    doc.build(story,onFirstPage=page,onLaterPages=page)
    print(OUT)

if __name__=='__main__':main()
