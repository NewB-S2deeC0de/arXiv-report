"""Aggregate corruption/scope/privacy checks; never execute a production pipeline."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import validate_final_review as gate


def test_actual_reviewed_aggregates_pass():
    docs=gate.validate();assert docs['cpu-microbenchmark/summary.json']['attempts'][1]['coverage_rows']==4
    assert docs['projection-review.json']['per_id_counter_comparisons']==160000


@pytest.fixture
def bundle(tmp_path):
    root=tmp_path/'data';root.mkdir()
    for name in gate.FILES:
        p=root/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(gate.ROOT/'data'/name,p)
    receipt=root/'final-review-receipt.json';shutil.copyfile(gate.RECEIPT,receipt)
    return receipt,root


@pytest.mark.parametrize('mode',['corrupt','missing','symlink','extra_private','bad_archive'])
def test_receipt_and_private_boundary(bundle,mode,tmp_path):
    receipt,root=bundle;p=root/'cpu-microbenchmark/summary.json'
    if mode=='corrupt':p.write_bytes(p.read_bytes()+b' ')
    elif mode=='missing':p.unlink()
    elif mode=='symlink':
        q=tmp_path/'other';p.rename(q);p.symlink_to(q)
    elif mode=='extra_private':(root/'cpu-microbenchmark/resource_samples.csv').write_text('private')
    else:
        obj=json.loads(receipt.read_text());obj['source_archive_sha256']='0'*64;receipt.write_text(json.dumps(obj))
    with pytest.raises(ValueError):gate.validate(receipt,root)


def test_absence_is_pending_but_unreceipted_data_fails(tmp_path):
    root=tmp_path/'data';root.mkdir();receipt=root/'receipt.json'
    assert gate.validate(receipt,root) is None
    (root/'projection-review.json').write_text('{}')
    with pytest.raises(ValueError,match='Unreceipted'):gate.validate(receipt,root)


@pytest.mark.parametrize('mode',['extrapolation','failed_complete','failed_zero','stage_fraction','average','cohort','unknown_private_key','numeric_bool','path_leak'])
def test_semantics_even_if_payload_hash_is_resealed(bundle,mode):
    receipt,root=bundle;path=root/'cpu-microbenchmark/summary.json';obj=json.loads(path.read_text());fail,ok=obj['attempts']
    if mode=='extrapolation':obj['extrapolated_full_cohort_seconds']=1000
    elif mode=='failed_complete':fail.update(status='completed',staging_complete=True)
    elif mode=='failed_zero':fail['staging_seconds']=0
    elif mode=='stage_fraction':ok['staging_wall_fraction']=.5
    elif mode=='average':ok['paper_seconds_mean']=99
    elif mode=='cohort':ok['all_selected_single_version']=False
    elif mode=='unknown_private_key':obj['cohort_ids']=['private']
    elif mode=='numeric_bool':ok['workers']=True
    else:obj['environment']['cpu']='/content/drive/private'
    path.write_text(json.dumps(obj));r=json.loads(receipt.read_text());r['files']['cpu-microbenchmark/summary.json']=hashlib.sha256(path.read_bytes()).hexdigest();receipt.write_text(json.dumps(r))
    with pytest.raises(ValueError):gate.validate(receipt,root)


def test_render_uses_only_accepted_aggregate_data(monkeypatch):
    import cpu_microbenchmark_report as report
    captured=[];monkeypatch.setattr(report,'display',lambda *a:None)
    monkeypatch.setattr(report,'table',lambda ident,*args:captured.append(ident))
    monkeypatch.setattr(report,'figure',lambda ident,title,fig,caption:(captured.append(ident),report.plt.close(fig)))
    report.render();assert set(captured)=={'CPU-C1','CPU-C2','CPU-C3','CPU-C4','FINAL-PROJECTION','CPU-WALL-F','CPU-RSS-F'}
    def bad():raise ValueError('invalid receipt')
    monkeypatch.setattr(report,'validate',bad)
    with pytest.raises(ValueError,match='invalid receipt'):report.render()
