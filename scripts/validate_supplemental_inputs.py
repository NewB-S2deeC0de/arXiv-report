"""Independent fourteen-file gate: absence is pending, invalid advertised data fails."""
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
from validate_m2_inputs import ROOT,RANGES,need,num,near,strict_json,privacy,validate as validate_m2
from validate_m1_inputs import validate as validate_m1

PRODUCER=json.loads((ROOT/'tests/fixtures/supplemental_producer.json').read_text())
PINS=PRODUCER['pins']
NAMES={'summary.json','metric_dictionary.md','provenance.json','m1_telemetry.json','m2_coverage.json','storage.json'}|{f'per_range/{k}/{n}.json' for k in RANGES for n in ('summary','m2_coverage')}
RECEIPT=ROOT/'data/supplemental-receipt.json'


def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()).hexdigest()


def safe(path):
    path=Path(path).absolute();need(not any(p.is_symlink() for p in [path,*path.parents]),'Supplemental symlink');return path


def coverage(actual,frozen,distribution):
    need(actual['evidence']=='verified_frozen' and actual['scope']=='assigned_publications_paired_by_private_id','Coverage evidence')
    need(actual['units']=={'counts':'publications_or_versions','ratios':'fraction','paper_seconds':'seconds'} and actual['cohort']=='full_assigned_rows' and actual['time_window']=='historical_frozen_coverage','Coverage scope')
    for field in ('processed','denominator','positive_denominator_papers'):num(actual[field],integer=True)
    for value in actual['categories'].values():num(value,integer=True)
    n=frozen['coverage']['assigned_papers'];need(actual['processed']==actual['denominator']==n,'Coverage population')
    need(actual['counters']==frozen['coverage']['counters'],'Frozen counter mismatch')
    for v in actual['counters'].values():num(v,integer=True)
    joint=Counter();categories=Counter({'full':0,'partial':0,'none':0,'zero_denominator':0});macro=Fraction(0);eligible=0;observed=Counter();parsed=Counter()
    for row in actual['joint_histogram']:
        need(isinstance(row,list) and len(row)==3,'Joint row shape');t,p,f=row
        for v in row:num(v,integer=True)
        need(p<=t and f>0 and (t,p) not in joint,'Joint counts');joint[t,p]=f;observed[t]+=f;parsed[p]+=f
        categories['zero_denominator' if t==0 else 'full' if t==p else 'none' if p==0 else 'partial']+=f
        if t:macro+=Fraction(p,t)*f;eligible+=f
    need(sum(joint.values())==n and dict(categories)==actual['categories'],'Joint partition')
    need(sum(t*f for (t,p),f in joint.items())==actual['counters']['versions_total'],'Observed count mismatch')
    need(sum(p*f for (t,p),f in joint.items())==actual['counters']['versions_parsed'],'Parsed count mismatch')
    need(eligible==actual['positive_denominator_papers'],'Macro cohort')
    for field,expected in [('macro_parsed_fraction',macro/eligible if eligible else None),('micro_parsed_fraction',Fraction(actual['counters']['versions_parsed'],actual['counters']['versions_total']) if actual['counters']['versions_total'] else None)]:
        value=actual[field]
        if expected is None:need(value is None,'Missing fraction')
        else:
            num(value['numerator'],integer=True);num(value['denominator'],integer=True)
            need(value['numerator']==expected.numerator and value['denominator']==expected.denominator,'Fraction mismatch');near(value['value'],float(expected))
    for name,hist in [('observed_versions',observed),('parsed_versions',parsed)]:
        need(actual[name]['histogram']==[list(row) for row in sorted(hist.items())] and actual[name]['n']==n,'Paired histogram mismatch')
    timing=actual['paper_seconds'];frozen_time=distribution['paper_seconds']
    need(timing['n']==frozen_time['n'] and len(timing['histogram'])==len(frozen_time['histogram']),'Frozen timing cohort')
    for a,b in zip(timing['histogram'],frozen_time['histogram']):
        need(len(a)==2 and a[1]==b[1],'Frozen timing frequency');near(a[0],b[0])
    for field in ('sum','mean'):near(timing[field],frozen_time[field])
    need(set(timing['quantiles'])==set(frozen_time['quantiles']),'Timing quantile keys')
    for field in timing['quantiles']:near(timing['quantiles'][field],frozen_time['quantiles'][field])
    need(actual['version_key_membership']=='unavailable','Unsupported version membership');return joint


def storage_scan(scan):
    need(scan['state'] in ('complete','partial','not_present'),'Storage scan state')
    if scan['state']=='not_present':
        need(scan['complete_logical_bytes'] is None and scan['observed_bytes_lower_bound']==0,'Absent storage');return
    need(sum(v['observed_bytes_lower_bound'] for v in scan['categories'].values())==scan['observed_bytes_lower_bound'],'Storage category sum')
    for value in [scan,*scan['categories'].values()]:
        num(value['observed_bytes_lower_bound'],integer=True);need(value['state']==scan['state'],'Storage category state')
        need(value['complete_logical_bytes']==(value['observed_bytes_lower_bound'] if scan['state']=='complete' else None),'Partial total promoted')
    need(scan['evidence']==('verified_current_metadata' if scan['state']=='complete' else 'observed_partial'),'Storage evidence')
    if scan['state']=='complete':need(not scan['errors'],'Complete scan errors')
    need(scan['config_hash'] and scan['units']=='logical_bytes_per_regular_path','Storage scope')
    for value in scan.get('direct_parsed_status',{}).values():
        if value.get('logical_bytes') is not None:
            num(value['logical_bytes'],integer=True)
            need(value.get('state')=='complete' and value.get('evidence')=='verified_current_metadata' and value.get('scope')=='direct_entry_stat_only' and value.get('content_verified') is False,'Direct stat evidence')
    need(scan.get('direct_parsed_status',{}).get('_parts',{}).get('logical_bytes') is None,'Directory treated as file')


def historical():
    value=dict(PINS['historical_storage']);parts=value['m2_per_range']
    value['m2_group_declared']={field:sum(p[field] for p in parts.values()) for field in ('declared_output_bytes','declared_parts_bytes')}
    value['m2_group_declared'].update(scope='frozen_manifest_declarations_not_present_tree_or_peak',evidence='verified_frozen');return value


def validate_storage(st,config_hash):
    scans=st['per_range'];need(set(scans)<=set(RANGES) and st['covered_ranges']==len(scans) and scans,'Storage ranges')
    complete=len(scans)==4
    for part in scans.values():
        storage_scan(part['canonical']);need(part['canonical']['config_hash']==config_hash,'Storage config binding')
        if 'recovery' in part:
            storage_scan(part['recovery']);need(part['recovery']['config_hash']==config_hash,'Recovery config binding')
        complete &= part['canonical']['state']=='complete' and part.get('recovery',{'state':'complete'})['state'] in ('complete','not_present')
        need(part['virtual_recovery_overlay_bytes'] is None,'Unsupported recovery overlay')
        export=part['selected_export_nonadditive']
        need(export['state'] in ('complete','partial') and export['scope']=='selected_frozen_export_nonadditive','Selected export scope')
        need(export['complete_logical_bytes']==(export['observed_bytes_lower_bound'] if export['state']=='complete' else None),'Export partial promoted')
    need(st['state']==('complete' if complete else 'partial'),'Storage completeness')
    lower=sum(x['canonical']['observed_bytes_lower_bound'] for x in scans.values())
    need(st['observed_bytes_lower_bound']==lower and st['complete_logical_bytes']==(lower if complete else None),'Storage total scope')
    need(st['historical_peak_bytes'] is None and st['historical_frozen']==historical(),'Frozen storage or peak changed')
    if not complete:need(st['direct_parsed_present_bytes'] is None and st['direct_stat_drift_bytes'] is None,'Partial direct group promoted')
    else:
        direct=sum(sum(part['canonical'].get('direct_parsed_bytes',{}).values()) for part in scans.values())
        need(st['direct_parsed_present_bytes']==direct,'Complete direct group mismatch')
    need(st['scope']=='canonical_trees_including_separate_parsed_categories_recovery_excluded','Recovery added to canonical')
    cats=Counter()
    for part in scans.values():
        for k,v in part['canonical']['categories'].items():cats[k]+=v['observed_bytes_lower_bound']
    need(set(st['current_categories'])==set(cats),'Group category keys')
    for key,total in cats.items():need(st['current_categories'][key]=={'complete_logical_bytes':total if complete else None,'observed_bytes_lower_bound':total,'covered_ranges':len(scans)},'Group category totals')


def validate(receipt=RECEIPT,root=None):
    receipt=safe(receipt)
    if not receipt.exists():
        candidate=Path(root) if root else ROOT/'data/supplemental'
        need(not candidate.exists() or not any(candidate.iterdir()),'Unreceipted supplemental payload');return None
    need(receipt.is_file() and receipt.stat().st_size<=100000,'Receipt size/type');expected=strict_json(receipt.read_text())
    need(set(expected)=={'schema_version','reviewed_producer_commit','files'},'Receipt fields')
    need(type(expected['schema_version']) is int and expected['schema_version']==1,'Receipt schema')
    need(expected['reviewed_producer_commit']==PRODUCER['runtime_commit'],'Unreviewed runtime')
    need(set(expected['files'])==NAMES and all(isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v) for v in expected['files'].values()),'Fourteen independent hashes required')
    root=safe(root or ROOT/'data/supplemental');need(root.is_dir(),'Missing supplemental directory');found=set();total=0
    for index,path in enumerate(root.rglob('*')):
        need(index<64,'Supplemental entry budget');safe(path)
        if path.is_dir():continue
        need(path.is_file(),'Nonregular supplemental input');found.add(path.relative_to(root).as_posix());total+=path.stat().st_size
    need(found==NAMES and total<=10000000,'Supplemental whitelist/size');docs={}
    for name in sorted(NAMES):
        raw=(root/name).read_bytes();need(hashlib.sha256(raw).hexdigest()==expected['files'][name],'Supplemental checksum mismatch')
        if name.endswith('.json'):
            obj=strict_json(raw.decode());privacy(obj);need(type(obj['schema_version']) is int and obj['schema_version']==1,'Supplemental schema')
            kind='range_summary' if name.startswith('per_range/') and name.endswith('/summary.json') else Path(name).stem
            if kind in PRODUCER['public_keys']:need(set(obj)==set(PRODUCER['public_keys'][kind]),'Supplemental schema keys')
            docs[name]=obj
        else:
            privacy(raw.decode());need(expected['files'][name]==PRODUCER['module_hashes']['docs/supplemental-metric-dictionary.md'],'Metric dictionary revision')
    s,p,m,c,st=(docs[n+'.json'] for n in ('summary','provenance','m1_telemetry','m2_coverage','storage'))
    need(s=={'schema_version':1,'production':True,'assigned_papers':20000,'m1_conclusion':'no_new_complete_telemetry','m2_coverage_evidence':'verified_frozen','storage_state':st['state']},'Supplemental summary')
    need(p['production'] is True and p['freeze_attestation'] is True and p['coverage']=='directly_verified_frozen','Supplemental freeze')
    need(p['code']=={'commit':PRODUCER['runtime_commit'],'dirty':False,'module_hashes':PRODUCER['module_hashes']},'Supplemental code binding')
    need(p['pins_sha256']==PRODUCER['pins_sha256'] and p['oracle_report_commit']==PINS['report_commit'],'Supplemental oracle binding')
    need(p['m1_producer']==PINS['m1_producer'] and p['m2_producer_commit']==PINS['m2_producer']['commit'],'Frozen producer revision')
    need(p['software']['pyarrow']=='23.0.1' and p['aggregator_scope']=='supplemental_not_crawler_parser_benchmark','Runtime/scope')
    need(p['m2_lineage'] in ('inherited_tables_and_direct_manifest_rehash','inherited_verified_snapshot_only_no_parquet_or_manifest_rehash'),'M2 lineage scope')
    required=set(PINS['handoffs']['m1'].values())|set(PINS['handoffs']['m2'].values())|{x['m2_inputs']['coverage.csv'] for x in PINS['ranges'].values()}
    need(required<=set(p['consumed_input_sha256']),'Missing consumed evidence')
    need(m['baseline']=={k:v for k,v in PINS['baseline']['m1'].items() if not k.endswith('_run_ids')},'M1 baseline changed')
    need(m['conclusion']=='no_new_complete_telemetry' and all(m[k] is None for k in ('api_wait_seconds','effective_crawler_seconds','mean_active_seconds_per_assigned_paper')),'M1 unsupported telemetry claim')
    frozen,dist,parts,_=validate_m2();validate_m1();group=coverage(c,frozen,dist);joined=Counter();sealed_parts={}
    for key in RANGES:
        rs=docs[f'per_range/{key}/summary.json'];rc=docs[f'per_range/{key}/m2_coverage.json']
        need(rs['range']==key and rs['m2_coverage_evidence']=='verified_frozen','Range identity')
        joined.update(coverage(rc,parts[key],strict_json((ROOT/f'data/m2/per_range/{key}/distributions.json').read_text())))
        need(rs['m1_telemetry']==m['per_range'][key] and rs['storage']==st['per_range'].get(key,{'state':'unavailable'}),'Range evidence binding')
        sealed_parts[key]={'m1_telemetry':rs['m1_telemetry'],'m2_coverage':rc}
    need(group==joined,'Group/range joint mismatch')
    need(p['evidence_seal']==digest({'summary':s,'m1_telemetry':m,'m2_coverage':c,'storage':st,'per_range':sealed_parts}),'Supplemental evidence seal')
    validate_storage(st,p['config_hash']);return docs


if __name__=='__main__':
    result=validate();print('PASS supplemental: pending independently reviewed handoff' if result is None else 'PASS supplemental: fourteen hashes, frozen lineage, paired coverage and scoped storage')
