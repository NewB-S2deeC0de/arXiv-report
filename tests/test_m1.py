import copy
import json
from pathlib import Path
import shutil
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import validate_m1_inputs as v

@pytest.fixture
def bundle(tmp_path):
    dest=tmp_path/'data';shutil.copytree(v.ROOT/'data/m1',dest);return dest


def test_snapshot(): v.validate()

@pytest.mark.parametrize('mutation',['extra','missing','hash','symlink'])
def test_integrity_blocks(bundle,mutation):
    p=bundle/'summary.json'
    if mutation=='extra': (bundle/'audit.json').write_text('{}')
    if mutation=='missing': p.unlink()
    if mutation=='hash': p.write_text(p.read_text()+' ')
    if mutation=='symlink': p.unlink();p.symlink_to(v.ROOT/'data/m1/summary.json')
    with pytest.raises(ValueError): v.validate(bundle)

@pytest.mark.parametrize('text',['{"x": 1e999}','{"x": NaN}','{"x": Infinity}','{"x": -Infinity}','{"x":1,"x":2}'])
def test_strict_json(text):
    with pytest.raises(ValueError): v.strict_json(text)

@pytest.mark.parametrize('value',[None,-1,True,'2',float('inf')])
def test_bad_count(value):
    with pytest.raises(ValueError):v.numeric(value,True)

@pytest.mark.parametrize('field,value',[('assigned_papers',None),('assigned_papers',True),('source_versions_total',32935),('assigned_papers',-1)])
def test_semantic_schema(field,value):
    s=json.loads((v.ROOT/'data/m1/summary.json').read_text());d=json.loads((v.ROOT/'data/m1/distributions.json').read_text());s['coverage'][field]=value
    with pytest.raises((ValueError,TypeError)):v.summary(s,d)


def test_missing_field():
    s,d,_=v.validate();del s['coverage']['assigned_papers']
    with pytest.raises(KeyError):v.summary(s,d)

@pytest.mark.parametrize('text',['/home/person/private','/content/drive/MyDrive/data','person@example.org','ghp_'+'x'*30,'api_key="'+'a'*30+'"'])
def test_privacy(text):
    with pytest.raises(ValueError):v.privacy(text)


def test_metric_names_not_secrets():v.privacy('api_wait_seconds api_wait_coverage_complete source_commit')


def test_format_units_and_root():
    import m1_report as r
    assert r.fmt(None)==r.MISSING and r.fmt(0)=='0'
    assert r.mb(1_000_000)==1 and r.mib(1_048_576)==1
    assert r.mb(None) is None
    assert r.repo_root(v.ROOT/'m1')==v.ROOT


def test_no_invented_waits():
    s,_,ranges=v.validate()
    assert 'api_wait_seconds' not in s['performance']
    assert s['performance']['mean_active_seconds_per_assigned_paper'] is None
    for x in ranges.values():
        assert x['performance']['effective_crawler_throughput_per_hour'] is None
        if not x['performance']['api_wait_coverage_complete']:
            assert x['performance']['api_wait_seconds']['total_rate_limit_seconds'] is None


@pytest.mark.parametrize('value',[0,0.0])
def test_zero_is_measured(value):
    v.numeric(value)
    import m1_report as r
    assert r.fmt(value)!=r.MISSING


def test_zero_denominator_rejected():
    s,d,_=v.validate();s['coverage']['assigned_papers']=0;s['coverage']['discovery_status']={'succeeded':0}
    with pytest.raises(ValueError):v.summary(s,d)


def test_wrong_sample_count():
    s,d,_=v.validate();s['source']['kept_bytes_sample_count']-=1
    with pytest.raises(ValueError):v.summary(s,d)
