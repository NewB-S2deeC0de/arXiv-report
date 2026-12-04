"""Synthetic acceptance/corruption gates. No production pipeline or corpus."""
import copy
import csv
import hashlib
import json
from pathlib import Path
import sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import validate_supplemental_inputs as gate
from validate_supplemental_projection import authority,validate_projection,FIELDS


def coverage(n):
    counters={k:0 for k in ('versions_total','versions_parsed','versions_empty','versions_partial','versions_pending','versions_failed','missing','gather_failed')};counters.update(versions_total=n,versions_parsed=n)
    timing={'n':n,'histogram':[[1,n]],'sum':n,'mean':1,'quantiles':{}}
    c={'schema_version':1,'evidence':'verified_frozen','scope':'assigned_publications_paired_by_private_id','units':{'counts':'publications_or_versions','ratios':'fraction','paper_seconds':'seconds'},'cohort':'full_assigned_rows','time_window':'historical_frozen_coverage',
       'processed':n,'denominator':n,'counters':counters,'joint_histogram':[[1,1,n]],'categories':{'full':n,'partial':0,'none':0,'zero_denominator':0},'positive_denominator_papers':n,
       'macro_parsed_fraction':{'numerator':1,'denominator':1,'value':1},'micro_parsed_fraction':{'numerator':1,'denominator':1,'value':1},
       'observed_versions':{'n':n,'histogram':[[1,n]]},'parsed_versions':{'n':n,'histogram':[[1,n]]},'paper_seconds':timing,'version_key_membership':'unavailable','caveat':'Synthetic only'}
    return c,{'coverage':{'assigned_papers':n,'counters':counters}},{'paper_seconds':timing}


def scan(state='partial'):
    return {'state':state,'complete_logical_bytes':10 if state=='complete' else None,'observed_bytes_lower_bound':10,
       'categories':{'corpus':{'state':state,'observed_bytes_lower_bound':10,'complete_logical_bytes':10 if state=='complete' else None}},
       'evidence':'observed_partial' if state=='partial' else 'verified_current_metadata','errors':{'traversal_budget':1} if state=='partial' else {},
       'config_hash':'a'*64,'units':'logical_bytes_per_regular_path','direct_parsed_status':{'_parts':{'state':'complete','logical_bytes':None}}}


def test_paired_coverage_and_frozen_drift():
    c,f,d=coverage(5);assert gate.coverage(c,f,d)=={(1,1):5}
    for mutate in [lambda v:v['joint_histogram'].append([1,1,1]),lambda v:v['categories'].update(full=4),lambda v:v['macro_parsed_fraction'].update(value=.5),lambda v:v['counters'].update(versions_parsed=4),lambda v:v.update(version_key_membership='verified')]:
        obj=copy.deepcopy(c);mutate(obj)
        with pytest.raises(ValueError):gate.coverage(obj,f,d)


def test_partial_null_and_directory_stat():
    gate.storage_scan(scan());gate.storage_scan(scan('complete'))
    bad=scan();bad['complete_logical_bytes']=10
    with pytest.raises(ValueError,match='promoted'):gate.storage_scan(bad)
    bad=scan();bad['direct_parsed_status']['_parts']['logical_bytes']=10
    with pytest.raises(ValueError):gate.storage_scan(bad)


def test_pending_vs_invalid(tmp_path):
    receipt=tmp_path/'receipt.json';root=tmp_path/'public';assert gate.validate(receipt,root) is None
    root.mkdir();(root/'summary.json').write_text('{}')
    with pytest.raises(ValueError,match='Unreceipted'):gate.validate(receipt,root)
    receipt.write_text('{}')
    with pytest.raises(ValueError,match='Receipt fields'):gate.validate(receipt,root)


@pytest.fixture
def bundle(tmp_path,monkeypatch):
    # Entirely SYNTHETIC production-shaped receipt; never eligible for release.
    c,f,d=coverage(20000);parts={};docs={};monkeypatch.setattr(gate,'ROOT',tmp_path)
    for key in gate.RANGES:
        rc,rf,rd=coverage(5000);parts[key]=rf;p=tmp_path/f'data/m2/per_range/{key}/distributions.json';p.parent.mkdir(parents=True);p.write_text(json.dumps(rd))
        docs[f'per_range/{key}/m2_coverage.json']=rc
        docs[f'per_range/{key}/summary.json']={'schema_version':1,'range':key,'m1_telemetry':{},'storage':{'state':'unavailable'},'m2_coverage_evidence':'verified_frozen'}
    monkeypatch.setattr(gate,'validate_m2',lambda:(f,d,parts,{}));monkeypatch.setattr(gate,'validate_m1',lambda:None)
    s={'schema_version':1,'production':True,'assigned_papers':20000,'m1_conclusion':'no_new_complete_telemetry','m2_coverage_evidence':'verified_frozen','storage_state':'partial'}
    part={'canonical':scan(),'virtual_recovery_overlay_bytes':None,'selected_export_nonadditive':{'state':'complete','scope':'selected_frozen_export_nonadditive','observed_bytes_lower_bound':4,'complete_logical_bytes':4}}
    st={'schema_version':1,'state':'partial','covered_ranges':1,'per_range':{gate.RANGES[0]:part},'complete_logical_bytes':None,'observed_bytes_lower_bound':10,'historical_peak_bytes':None,'direct_parsed_present_bytes':None,'direct_stat_drift_bytes':None,'scope':'canonical_trees_including_separate_parsed_categories_recovery_excluded','historical_frozen':gate.historical(),'current_categories':{'corpus':{'complete_logical_bytes':None,'observed_bytes_lower_bound':10,'covered_ranges':1}}}
    docs[f'per_range/{gate.RANGES[0]}/summary.json']['storage']=part
    m={'schema_version':1,'baseline':{k:v for k,v in gate.PINS['baseline']['m1'].items() if not k.endswith('_run_ids')},'conclusion':'no_new_complete_telemetry','api_wait_seconds':None,'effective_crawler_seconds':None,'mean_active_seconds_per_assigned_paper':None,'per_range':{k:{} for k in gate.RANGES}}
    p={'schema_version':1,'production':True,'freeze_attestation':True,'coverage':'directly_verified_frozen','code':{'commit':gate.PRODUCER['runtime_commit'],'dirty':False,'module_hashes':gate.PRODUCER['module_hashes']},'pins_sha256':gate.PRODUCER['pins_sha256'],'oracle_report_commit':gate.PINS['report_commit'],'m1_producer':gate.PINS['m1_producer'],'m2_producer_commit':gate.PINS['m2_producer']['commit'],'software':{'pyarrow':'23.0.1'},'aggregator_scope':'supplemental_not_crawler_parser_benchmark','config_hash':'a'*64,'m2_lineage':'inherited_verified_snapshot_only_no_parquet_or_manifest_rehash','consumed_input_sha256':list(set(gate.PINS['handoffs']['m1'].values())|set(gate.PINS['handoffs']['m2'].values())|{v['m2_inputs']['coverage.csv'] for v in gate.PINS['ranges'].values()})}
    dictionary='Synthetic dictionary, never published';monkeypatch.setitem(gate.PRODUCER['module_hashes'],'docs/supplemental-metric-dictionary.md',hashlib.sha256(dictionary.encode()).hexdigest())
    docs.update({n+'.json':v for n,v in [('summary',s),('provenance',p),('m1_telemetry',m),('m2_coverage',c),('storage',st)]})
    for name,obj in docs.items():
        kind='range_summary' if name.startswith('per_range/') and name.endswith('/summary.json') else Path(name).stem
        if kind in gate.PRODUCER['public_keys']:
            for field in gate.PRODUCER['public_keys'][kind]:obj.setdefault(field,None)
    p['evidence_seal']=gate.digest({'summary':s,'m1_telemetry':m,'m2_coverage':c,'storage':st,'per_range':{k:{'m1_telemetry':{},'m2_coverage':docs[f'per_range/{k}/m2_coverage.json']} for k in gate.RANGES}})
    root=tmp_path/'public';root.mkdir();hashes={}
    for name in gate.NAMES:
        path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(docs[name]) if name.endswith('.json') else dictionary);hashes[name]=hashlib.sha256(path.read_bytes()).hexdigest()
    receipt=tmp_path/'receipt.json';receipt.write_text(json.dumps({'schema_version':1,'reviewed_producer_commit':gate.PRODUCER['runtime_commit'],'files':hashes}));return receipt,root,docs


def test_full_synthetic_acceptance(bundle):assert gate.validate(*bundle[:2])['storage.json']['state']=='partial'


@pytest.mark.parametrize('mode',['checksum','extra_private','symlink','missing_hash','producer','schema'])
def test_bad_handoff_rejected(bundle,mode,tmp_path):
    receipt,root,_=bundle
    if mode=='checksum':(root/'summary.json').write_text('{}')
    elif mode=='extra_private':(root/'publications.csv').write_text('private')
    elif mode=='symlink':
        p=root/'summary.json';raw=p.read_bytes();p.unlink();q=tmp_path/'other';q.write_bytes(raw);p.symlink_to(q)
    else:
        r=json.loads(receipt.read_text())
        if mode=='missing_hash':r['files'].pop('storage.json')
        elif mode=='schema':
            p=root/'summary.json';obj=json.loads(p.read_text());obj['raw_tex']='unexpected';p.write_text(json.dumps(obj));r['files']['summary.json']=hashlib.sha256(p.read_bytes()).hexdigest()
        else:r['reviewed_producer_commit']='0'*40
        receipt.write_text(json.dumps(r))
    with pytest.raises(ValueError):gate.validate(receipt,root)


def test_projection_all_20000_exact_ids_and_aggregates(bundle,tmp_path):
    _,_,docs=bundle;path=tmp_path/'projection.csv'
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader()
        for key in gate.RANGES:
            for paper in sorted(authority(gate.PINS['ranges'][key]['range'])):
                writer.writerow({'arxiv_id':paper,'range_key':key,**{f:1 if f in ('versions_total','versions_parsed') else 0 for f in FIELDS[2:]}})
    h=hashlib.sha256(path.read_bytes()).hexdigest();assert validate_projection(path,h,docs=docs)==20000
    raw=path.read_text();path.write_text(raw+raw.splitlines()[1]+'\n')
    with pytest.raises(ValueError):validate_projection(path,hashlib.sha256(path.read_bytes()).hexdigest(),docs=docs)


def test_pending_render(monkeypatch):
    import supplemental_report as report
    monkeypatch.setattr(report,'validate',lambda:None);captured=[];monkeypatch.setattr(report,'table',lambda *args:captured.append(args));monkeypatch.setattr(report,'display',lambda *args:None)
    report.render();assert [r[0] for r in captured]==['SUP-STATUS']


def test_accepted_render_synthetic_figure(bundle,monkeypatch):
    import supplemental_report as report
    monkeypatch.setattr(report,'validate',lambda:bundle[2]);captured=[];monkeypatch.setattr(report,'table',lambda *args:captured.append(args[0]));monkeypatch.setattr(report,'display',lambda *args:None)
    monkeypatch.setattr(report,'figure',lambda ident,title,fig,caption:(captured.append(ident),report.plt.close(fig)))
    report.render();assert {'SUP-COVERAGE','SUP-COVERAGE-F','SUP-DIRECT','SUP-M1'}<=set(captured)
