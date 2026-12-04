"""Exact-byte release candidate/public projection gate; private review stays immutable."""
import csv
from pathlib import Path
from validate_supplemental_projection import validate_projection,FIELDS
from validate_m2_inputs import ROOT,need,strict_json
from validate_supplemental_inputs import safe

PROJECTION_SHA='dea7a59846e78f447c21627676ed158fb978ad26614509ed45fb8797f0380d45'
MARKER_SHA='75840f0d658bc671009ea8c2e4bdc9a67cfe6df337f507129dcb5764334056f3'
SOURCE_SHA='f5a5056bc41890d29393bff12255fea7cb5aa52fc8765bd11ea85565e5f1727b'
DIRECTORY=ROOT/'data/m2-version-coverage'


def validate(root=DIRECTORY):
    root=safe(root);release=root/'release.json';csv_path=root/'coverage_by_publication.csv'
    if not root.exists():return None
    need(root.is_dir() and {p.name for p in root.iterdir()}=={'release.json','coverage_by_publication.csv'},'Coverage release whitelist')
    safe(release);safe(csv_path);need(release.stat().st_size<10000,'Coverage release size')
    obj=strict_json(release.read_text())
    need(set(obj)=={'schema_version','release_status','projection_sha256','source_marker_sha256','private_source_csv_sha256','fields','rows','per_range_rows'},'Coverage release schema')
    need(type(obj['schema_version']) is int and obj['schema_version']==1,'Coverage release schema version')
    need(obj['release_status'] in ('candidate_not_authorized','public_release_authorized'),'Coverage release state')
    need(obj['projection_sha256']==PROJECTION_SHA and obj['source_marker_sha256']==MARKER_SHA and obj['private_source_csv_sha256']==SOURCE_SHA,'Independent projection binding')
    need(obj['fields']==list(FIELDS) and type(obj['rows']) is int and obj['rows']==20000 and type(obj['per_range_rows']) is int and obj['per_range_rows']==5000,'Coverage release population/header')
    # Pin the independently reviewed exact bytes, even if someone reseals release.json.
    need(validate_projection(csv_path,PROJECTION_SHA)==20000,'Coverage release validation')
    with csv_path.open(newline='',encoding='utf8') as stream:rows=list(csv.DictReader(stream))
    return {'release':obj,'rows':rows,'csv_path':csv_path}


if __name__=='__main__':
    data=validate();print('PASS exact projection/header/20000 IDs/status partition/frozen counters/joint; state='+data['release']['release_status'] if data else 'PASS coverage lookup: unavailable')
