"""Validate a separately reviewed keyed projection; never publish/copy it."""
import argparse
from collections import Counter
import csv
from datetime import datetime
import hashlib
from pathlib import Path
from validate_supplemental_inputs import validate,PINS,RANGES,need,safe

FIELDS=('arxiv_id','range_key','versions_total','versions_parsed','versions_empty','versions_partial','versions_pending','versions_failed','missing','gather_failed')


def authority(bounds):
    month=datetime.strptime(bounds['start_month'],'%Y-%m');last=datetime.strptime(bounds['end_month'],'%Y-%m');ids=set()
    while month<=last:
        key=month.strftime('%Y-%m');low=bounds['start_id'] if key==bounds['start_month'] else 1
        high=bounds['end_id'] if key==bounds['end_month'] else bounds['monthly_end_ids'][key]
        ids.update(f'{month:%y%m}.{n:05d}' for n in range(low,high+1))
        month=month.replace(year=month.year+1,month=1) if month.month==12 else month.replace(month=month.month+1)
    return ids


def validate_projection(path,expected_sha256,*,docs=None):
    docs=validate() if docs is None else docs;need(docs is not None,'Verified supplemental handoff required before projection')
    path=safe(path);need(path.is_file() and path.stat().st_size<=10000000,'Projection size/type')
    need(hashlib.sha256(path.read_bytes()).hexdigest()==expected_sha256,'Independent projection hash mismatch')
    expected={k:authority(PINS['ranges'][k]['range']) for k in RANGES};seen=set();joint={k:Counter() for k in RANGES};counts={k:Counter() for k in RANGES}
    with path.open(newline='',encoding='utf8') as stream:
        reader=csv.DictReader(stream);need(reader.fieldnames==list(FIELDS),'Projection privacy/header')
        for i,row in enumerate(reader):
            need(i<20000 and None not in row and all(v is not None for v in row.values()),'Projection row budget/shape')
            key,paper=row['range_key'],row['arxiv_id'];need(key in expected and paper in expected[key] and paper not in seen,'Projection ID assignment/duplicate');seen.add(paper);values={}
            for field in FIELDS[2:]:
                v=row[field];need(v.isascii() and v.isdecimal() and len(v)<=12,'Projection numeric counter');values[field]=int(v)
            need(sum(values[f] for f in ('versions_parsed','versions_empty','versions_partial','versions_pending','versions_failed','missing'))==values['versions_total'],'Projection status partition')
            need(values['gather_failed']<=values['versions_failed'],'Projection gather-failed subset')
            need(values['versions_parsed']<=values['versions_total'],'Projection paired counts');counts[key].update(values);joint[key][values['versions_total'],values['versions_parsed']]+=1
    need(seen==set.union(*expected.values()),'Projection exact 20000 IDs required')
    for key in RANGES:
        target=docs[f'per_range/{key}/m2_coverage.json'];need(joint[key]==Counter({(t,p):n for t,p,n in target['joint_histogram']}),'Projection joint mismatch')
        need(all(v==target['counters'][k] for k,v in counts[key].items()),'Projection frozen counter mismatch')
    return len(seen)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--projection',type=Path,required=True);p.add_argument('--expected-sha256',required=True);args=p.parse_args()
    print(f'PASS projection: {validate_projection(args.projection,args.expected_sha256)} IDs; not released')
