"""Check team-entered form-model measurements and evidence-file presence.

Does not authenticate a physical build, photographs, measurements or safety.
Usage: python scripts/verify_physical_record.py path/to/worksheet.json --evidence-dir path/to/photos
An empty template fails by design. No live electrical tests are performed.
"""
from pathlib import Path
from datetime import datetime
import argparse
import hashlib
import json
import math

CHECKS=['unpowered','inventory','pcb','routing','cycles','access','stability','display','stack','photos']
PHOTO_IDS=['P01_closed','P02_open_inventory','P03_depth','P04_gap','P05_routing','P06_service','P07_swing','P08_stack']

def assess(record):
    errors=[];m={}
    if not isinstance(record,dict):
        return {'status':'incomplete_or_rework','conservative_gap_mm':None,'errors':['Record must be a JSON object'],'independent_physical_verification':False,'electrical_certification':False}
    measurements=record.get('measurements') if isinstance(record.get('measurements'),dict) else {}
    checks=record.get('checks') if isinstance(record.get('checks'),dict) else {}
    if record.get('schemaVersion')!=1:errors.append('Expected schemaVersion 1')
    if record.get('electricalCertification') is not False:errors.append('This form-model record must not claim electrical certification')
    for key in ['width','height','depth','doorInside','highestProjection','doorUncertainty','projectionUncertainty','swing']:
        raw=measurements.get(key)
        try:
            if isinstance(raw,bool) or raw is None or str(raw).strip()=='':raise ValueError()
            value=float(raw)
            if not math.isfinite(value):raise ValueError()
            m[key]=value
        except (ValueError,TypeError):errors.append('Missing/invalid measurement: '+key)
    if len(m)==8:
        for key,target in [('width',480),('height',860),('depth',145)]:
            if abs(m[key]-target)>2:errors.append(f'{key}: outside team target {target} +/-2 mm; revise and document')
        if not 0<m['highestProjection'] or not 0<m['doorInside']<m['depth']:errors.append('Projection / door datum is physically inconsistent')
        if m['doorUncertainty']<=0 or m['projectionUncertainty']<=0:errors.append('Record positive measurement uncertainties')
        lower=m['doorInside']-m['highestProjection']-m['doorUncertainty']-m['projectionUncertainty']
        if lower<2:errors.append(f'Conservative gap {lower:.2f} mm is below team exhibition target 2 mm')
        if not 105<=m['swing']<=115:errors.append('Door swing outside team target 110 +/-5 degrees')
    else:lower=None
    for key in CHECKS:
        if checks.get(key) is not True:errors.append('Incomplete inspection: '+key)
    try:
        stamp=record.get('createdAt')
        if not isinstance(stamp,str):raise ValueError()
        datetime.fromisoformat(stamp.replace('Z','+00:00'))
    except (ValueError,TypeError):errors.append('Record the actual build/review date in createdAt')
    return {'status':'record_complete' if not errors else 'incomplete_or_rework','conservative_gap_mm':lower,'errors':errors,'independent_physical_verification':False,'electrical_certification':False}

def evidence(folder):
    result=[];errors=[];root=folder.resolve()
    for name in PHOTO_IDS:
        choices=[folder/(name+ext) for ext in ['.jpg','.jpeg','.png'] if (folder/(name+ext)).is_file()]
        if len(choices)!=1:errors.append('Provide exactly one image for '+name);continue
        p=choices[0]
        if not p.resolve().is_relative_to(root):errors.append('Evidence path leaves selected folder');continue
        data=p.read_bytes()
        if not (data.startswith(b'\x89PNG\r\n\x1a\n') or data.startswith(b'\xff\xd8\xff')):errors.append('Unrecognized image bytes: '+p.name);continue
        result.append({'file':p.name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    video=folder/'V01_door_service.mp4'
    if not video.is_file():errors.append('Missing V01_door_service.mp4')
    elif not video.resolve().is_relative_to(root):errors.append('Video path leaves selected folder')
    else:
        with video.open('rb') as stream:
            header=stream.read(32)
            if len(header)<16 or b'ftyp' not in header:errors.append('Unrecognized MP4 container')
            else:
                stream.seek(0);digest=hashlib.file_digest(stream,'sha256').hexdigest()
                result.append({'file':video.name,'bytes':video.stat().st_size,'sha256':digest})
    return result,errors

def main():
    p=argparse.ArgumentParser();p.add_argument('record',type=Path);p.add_argument('--evidence-dir',type=Path,required=True);p.add_argument('--output',type=Path)
    args=p.parse_args()
    try:
        raw=args.record.read_bytes();report=assess(json.loads(raw.decode('utf-8')))
        report['record_sha256']=hashlib.sha256(raw).hexdigest()
    except (OSError,ValueError,UnicodeError) as error:
        print(json.dumps({'status':'incomplete_or_rework','errors':[str(error)],'electrical_certification':False}));raise SystemExit(1)
    files,errors=evidence(args.evidence_dir);report['evidence_files']=files;report['errors']+=errors
    report['status']='ready_for_team_review' if not report['errors'] else 'incomplete_or_rework'
    report['scope']='Checks values and file presence only. A team member must inspect the actual prototype, images and video.'
    content=json.dumps(report,indent=2)+'\n'
    if args.output:args.output.write_text(content,encoding='utf-8')
    print(content)
    raise SystemExit(0 if not report['errors'] else 1)

if __name__=='__main__':main()
