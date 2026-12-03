import copy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import validate_m2_inputs as v

@pytest.fixture
def bundle(tmp_path):
    target=tmp_path/'data';shutil.copytree(v.ROOT/'data/m2',target);return target


def test_real_snapshot():v.validate()

@pytest.mark.parametrize('mutation',['missing','extra','symlink','corrupt'])
def test_integrity_blocks(bundle,mutation):
    p=bundle/'summary.json'
    if mutation=='missing':p.unlink()
    if mutation=='extra':(bundle/'audit.json').write_text('{}')
    if mutation=='symlink':p.unlink();p.symlink_to(v.ROOT/'data/m2/summary.json')
    if mutation=='corrupt':p.write_text(p.read_text()+' ')
    with pytest.raises(ValueError):v.validate(bundle)

@pytest.mark.parametrize('text',['{"x":NaN}','{"x":Infinity}','{"x":1e999}','{"x":1,"x":2}'])
def test_strict_json(text):
    with pytest.raises(ValueError):v.strict_json(text)

@pytest.mark.parametrize('value',[None,True,-1,1.5,'2',float('inf')])
def test_bad_count(value):
    with pytest.raises(ValueError):v.num(value,True)

@pytest.mark.parametrize('text',['2501.00001','2501.00001v2','/content/drive/MyDrive/private','/home/user/data','user@example.org','ghp_'+'x'*30,'C:\\Users\\private'])
def test_private_strings(text):
    with pytest.raises(ValueError):v.privacy({'value':text})
    with pytest.raises(ValueError):v.privacy({text:'value'})


def test_numeric_privacy_lookalikes():
    v.privacy({'metric':2024.12345,'quantiles':{'0.95':2501.12345},'api_wait_seconds':None})
    v.privacy_text('api_wait_seconds version_key_membership')

@pytest.fixture
def hist():return {'histogram':[[0,2],[10,2]],'n':4,'sum':20,'mean':5.,'quantiles':{'0':0,'0.25':0.,'0.5':5.,'0.75':10.,'0.95':10.,'1':10},'quantile_method':'linear_type7'}


def test_weighted_quantiles_without_expansion(hist):
    assert v.histogram(hist)=={0:2,10:2}
    # n is 20 million; pair count stays two. No rows/samples materialized.
    h=copy.deepcopy(hist);h['histogram']=[[0,10_000_000],[10,10_000_000]];h['n']=20_000_000;h['sum']=100_000_000
    assert v.histogram(h)=={0:10_000_000,10:10_000_000}

@pytest.mark.parametrize('mutation',['frequency','frequency_float','bool','n','sum','mean','quantile','duplicate','unsorted','negative'])
def test_invalid_histograms(hist,mutation):
    if mutation=='frequency':hist['histogram'][0][1]=0
    if mutation=='frequency_float':hist['histogram'][0][1]=2.0
    if mutation=='bool':hist['histogram'][0][0]=False
    if mutation=='n':hist['n']=3
    if mutation=='sum':hist['sum']=21
    if mutation=='mean':hist['mean']=None
    if mutation=='quantile':hist['quantiles']['0.5']=6
    if mutation=='duplicate':hist['histogram'].append([10,2])
    if mutation=='unsorted':hist['histogram'].reverse()
    if mutation=='negative':hist['histogram'][0][0]=-1
    with pytest.raises(ValueError):v.histogram(hist)


def test_empty_cohort_and_zero():
    h={'histogram':[],'n':0,'sum':0,'mean':None,'quantile_method':'linear_type7','quantiles':{k:None for k in ('0','0.25','0.5','0.75','0.95','1')}}
    assert v.histogram(h)=={}
    h['mean']=0
    with pytest.raises(ValueError):v.histogram(h)

@pytest.mark.parametrize('mutation',['status','negative','bool','cohort','root','kind','type','year','field','null','key'])
def test_semantic_mismatches(mutation):
    s,d,_,_=v.validate()
    if mutation=='status':s['coverage']['counters']['versions_failed']+=1
    if mutation=='negative':s['coverage']['processed_papers']=-1
    if mutation=='bool':s['coverage']['counters']['missing']=False
    if mutation=='cohort':d['paper_seconds']['n']-=1
    if mutation=='root':s['elements_by_kind']['document']-=1
    if mutation=='kind':s['elements_by_kind']['unknown']=1
    if mutation=='type':s['entry_types']['unknown']=1
    if mutation=='year':s['bibliography_fields_present']['year_invalid']+=1
    if mutation=='field':s['bibliography_fields_present']['doi']=s['rows']['bibtex']+1
    if mutation=='null':s['evidence']['m2_qc_accuracy']=0
    if mutation=='key':del s['rows']['elements']
    with pytest.raises((ValueError,KeyError)):v.summary(s,d)

@pytest.mark.parametrize('mutation',['commit','dirty','module','lineage','policy','schema','receipt','qc'])
def test_provenance(mutation):
    _,_,_,p=v.validate()
    if mutation=='commit':p['code']['commit']='0'*40
    if mutation=='dirty':p['code']['dirty']=True
    if mutation=='module':p['code']['module_sha256']['metrics.py']='0'*64
    if mutation=='lineage':p['downstream_lineage']['same_downstream_snapshot']=False
    if mutation=='policy':p['ranges'][v.RANGES[0]]['include_partial']=False
    if mutation=='schema':p['ranges'][v.RANGES[0]]['manifest_schema']=True
    if mutation=='receipt':p['downstream_lineage']['receipt_sha256']='0'*64
    if mutation=='qc':p['downstream_lineage']['qc']='verified'
    with pytest.raises(ValueError):v.provenance(p)


def test_merged_histogram_blocks_without_hash_bypass(bundle,monkeypatch):
    # Rebind only test fixture expectations so the semantic merge gate is exercised.
    expected=dict(v.EXPECTED);file=bundle/'distributions.json';d=json.loads(file.read_text())
    h=d['paper_seconds'];h['histogram'][0][1]+=1
    # This mutation must be rejected even if a hash gate were separately authorized.
    file.write_text(json.dumps(d));expected['distributions.json']=hashlib.sha256(file.read_bytes()).hexdigest()
    monkeypatch.setattr(v,'EXPECTED',expected)
    with pytest.raises(ValueError,match='histogram cohort'):v.validate(bundle)


def test_m1_frozen_files_unchanged():
    import subprocess
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only','3b90e039389e043029ea5ea155f585d3b1c481f6','m1','data/m1'],cwd=v.ROOT,text=True).splitlines()
    for name in paths:
        baseline=subprocess.check_output(['git','show','3b90e039389e043029ea5ea155f585d3b1c481f6:'+name],cwd=v.ROOT)
        assert (v.ROOT/name).read_bytes()==baseline,name


def test_units_null_and_weighted_ecdf():
    import m2_report as r
    assert r.fmt(None)==r.MISSING and r.fmt(0)=='0'
    assert r.mb(1_000_000)==1 and r.gib(2**30)==1 and r.mb(None) is None
    assert r.repo_root(v.ROOT/'m2')==v.ROOT


def test_independent_range_baseline():
    _,_,parts,_=v.validate()
    expected=[(7509,8249,3587038,4588467,230176),(7561,8357,3361419,4287128,207881),
              (7606,8276,3363309,4276345,226554),(7367,8054,3450991,4331539,232559)]
    for a,oracle in zip(parts.values(),expected):
        c=a['coverage']['counters'];rows=a['structure']['rows']
        assert (c['versions_parsed'],c['versions_total'],rows['elements'],rows['hierarchy'],rows['bibtex'])==oracle


def test_audit_and_run_gaps():
    s,_,parts,p=v.validate()
    assert [a['evidence']['audit'] for a in parts.values()]==['not_checked','not_present','not_checked','not_present']
    assert s['performance']['mean_rss_bytes'] is None
    assert s['performance']['complete_end_to_end_seconds'] is None
    assert s['storage']['full_final_tree_bytes'] is None
    assert p['downstream_lineage']['e2_e3_run_receipts']=='unavailable'


def test_public_files_identical_to_expected():
    for name,expected in v.EXPECTED.items():
        assert hashlib.sha256((v.ROOT/'data/m2'/name).read_bytes()).hexdigest()==expected
