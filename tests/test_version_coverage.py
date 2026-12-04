"""Release pins detect re-sealing and identity mutations; original frozen gates remain active."""
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import validate_version_coverage as gate
from validate_supplemental_projection import validate_projection
import version_coverage_report as presentation

@pytest.fixture
def candidate(tmp_path):
    target=tmp_path/'coverage';shutil.copytree(gate.DIRECTORY,target);return target

def test_exact_population():
    data=gate.validate();assert len(data['rows'])==20000
    assert hashlib.sha256(data['csv_path'].read_bytes()).hexdigest()==gate.PROJECTION_SHA

@pytest.mark.parametrize('mutation',['sha','duplicate','missing','range','counter','permutation','field','negative','partition','gather'])
def test_mutations_and_resealing_rejected(candidate,mutation):
    path=candidate/'coverage_by_publication.csv'
    with path.open(newline='') as stream:
        reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
    if mutation=='sha':path.write_bytes(path.read_bytes()+b' ')
    else:
        if mutation=='duplicate':rows[1]['arxiv_id']=rows[0]['arxiv_id']
        if mutation=='missing':rows.pop()
        if mutation=='range':rows[0]['range_key']='wrong'
        if mutation=='counter':rows[0]['versions_parsed']=str(int(rows[0]['versions_parsed'])+1)
        if mutation=='permutation':
            other=next(i for i,row in enumerate(rows[1:],1) if row['range_key']==rows[0]['range_key'] and any(row[f]!=rows[0][f] for f in fields[2:]))
            for f in fields[2:]:rows[0][f],rows[other][f]=rows[other][f],rows[0][f]
        if mutation=='field':fields=fields+['private_path'];[row.update(private_path='forbidden') for row in rows]
        if mutation=='negative':rows[0]['missing']='-1'
        if mutation=='partition':rows[0]['versions_empty']=str(int(rows[0]['versions_empty'])+1)
        if mutation=='gather':rows[0]['gather_failed']=str(int(rows[0]['versions_failed'])+1)
        with path.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    with pytest.raises(ValueError):gate.validate(candidate)
    receipt=candidate/'release.json';obj=json.loads(receipt.read_text());obj['projection_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();receipt.write_text(json.dumps(obj))
    with pytest.raises(ValueError,match='Independent projection binding'):gate.validate(candidate)
    if mutation not in ('sha','permutation'):
        with pytest.raises(ValueError):validate_projection(path,obj['projection_sha256'])
    if mutation=='permutation':
        # Aggregate/joint checks alone accept this; the independent exact-byte pin is essential.
        assert validate_projection(path,obj['projection_sha256'])==20000

def test_missing_download(candidate):
    (candidate/'coverage_by_publication.csv').unlink()
    with pytest.raises(ValueError,match='whitelist'):gate.validate(candidate)

def test_exact_packaging_and_lookup(tmp_path):
    presentation.package_static_site(tmp_path)
    assert (tmp_path/'coverage_by_publication.csv').read_bytes()==(gate.DIRECTORY/'coverage_by_publication.csv').read_bytes()
    text=(tmp_path/'coverage_lookup.html').read_text()
    assert '__CSV_SHA256__' not in text and '__RELEASE_STATUS__' not in text
    assert gate.PROJECTION_SHA in text and 'pageSize=50' in text
