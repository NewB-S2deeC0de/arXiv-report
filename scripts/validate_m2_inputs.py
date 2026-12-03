"""Independent M2 handoff gate. No upstream pipeline imports or input rewrites."""
from bisect import bisect_right
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
EXPECTED=json.loads((ROOT/'tests/fixtures/m2_expected_sha256.json').read_text())
SOURCE=json.loads((ROOT/'tests/fixtures/m2_source_expectations.json').read_text())
RANGES=tuple(sorted(SOURCE['range_bindings']))
KINDS=('block_formula','document','figure','heading','item','list','paragraph','sentence')
TYPES=('article','book','booklet','conference','inbook','incollection','inproceedings','manual','mastersthesis','misc','other_or_missing','phdthesis','proceedings','techreport','unpublished')
FIELDS=('authors','doi','journal','title','url','year_invalid','year_nonmissing','year_plausible')
COUNTERS=('bibtex_after','bibtex_before','bibtex_conflict_fields','bibtex_conflicts','bibtex_duplicates','bibtex_unexportable','bibtex_unresolved','citations_unresolved','elements_after','elements_before','gather_failed','missing','versions_empty','versions_failed','versions_parsed','versions_partial','versions_pending','versions_total')
DIST_KEYS=tuple(sorted(['bibtex_per_processed_paper','edge_represented_versions_per_processed_paper','hierarchy_depth_occurrences','observed_versions_per_processed_paper','paper_seconds']+[f'elements_{k}_per_processed_paper' for k in KINDS]))


def need(ok,message):
    if not ok: raise ValueError(message)


def num(x,integer=False):
    need(type(x) in ((int,) if integer else (int,float)),'Invalid M2 numeric type')
    need(math.isfinite(x) and x>=0,'Invalid M2 numeric value')
    return x


def near(a,b):
    if a is None or b is None:need(a is b,'M2 missing/zero mismatch')
    else:
        num(a);num(b);need(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-7),'M2 metric mismatch')


def strict_json(text):
    def bad(_):raise ValueError('Nonfinite M2 JSON')
    def pairs(items):
        d={}
        for k,v in items:
            need(k not in d,'Duplicate M2 JSON key');d[k]=v
        return d
    obj=json.loads(text,parse_constant=bad,object_pairs_hook=pairs)
    def walk(x):
        if isinstance(x,dict):
            for v in x.values():walk(v)
        elif isinstance(x,list):
            for v in x:walk(v)
        elif type(x) in (int,float):num(x)
    walk(obj);return obj


def privacy_text(text):
    patterns=[r'/(?:home|Users|content/drive)/',r'[A-Za-z]:\\',r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
      r'gh[pousr]_[A-Za-z0-9]{20,}',r'\b\d{4}\.\d{4,5}(?:v\d+)?\b',
      r'(?i)(?:api_key|access_token|authorization)\s*[=:]\s*["\x27]?[A-Za-z0-9_-]{12,}']
    need(not any(re.search(p,text) for p in patterns),'M2 privacy rejection')


def privacy(obj):
    # JSON strings/keys only. Numeric lookalikes are legitimate finite metrics.
    if isinstance(obj,str):privacy_text(obj)
    elif isinstance(obj,dict):
        for k,v in obj.items():privacy_text(k);privacy(v)
    elif isinstance(obj,list):
        for x in obj:privacy(x)


def keys(obj,expected):need(type(obj) is dict and set(obj)==set(expected),'Unsupported M2 keys/schema')


def histogram(d,integer_values=False):
    keys(d,('histogram','n','sum','mean','quantile_method','quantiles'))
    need(type(d['histogram']) is list and d['quantile_method']=='linear_type7','M2 histogram schema')
    num(d['n'],True);num(d['sum']);pairs=d['histogram'];previous=None;cum=[];total=0
    for pair in pairs:
        need(type(pair) is list and len(pair)==2,'M2 histogram pair')
        value,count=pair;num(value,integer_values);num(count,True)
        need(count>0 and (previous is None or value>previous),'M2 histogram order/frequency')
        total+=count;cum.append(total);previous=value
    need(total==d['n'],'M2 histogram cohort mismatch')
    weighted=math.fsum(value*count for value,count in pairs);near(d['sum'],weighted)
    near(d['mean'],weighted/total if total else None)
    keys(d['quantiles'],('0','0.25','0.5','0.75','0.95','1'))
    for p in d['quantiles']:
        if not total:expected=None
        else:
            position=(total-1)*float(p);lo=math.floor(position);hi=math.ceil(position)
            a=pairs[bisect_right(cum,lo)][0];b=pairs[bisect_right(cum,hi)][0]
            expected=a+(b-a)*(position-lo)
        near(d['quantiles'][p],expected)
    return {v:n for v,n in pairs}


def counts(d,names):
    keys(d,names)
    for x in d.values():num(x,True)


def summary(s,d,part=False):
    keys(s,('coverage','dedup','evidence','performance','storage','structure') if part else ('bibliography_fields_present','coverage','dedup','elements_by_kind','entry_types','evidence','papers_with_kind','performance','rows','storage'))
    c=s['coverage'];ct=c['counters'];r=s['structure']['rows'] if part else s['rows'];structure=s['structure'] if part else s
    counts(ct,COUNTERS);counts(r,('bibtex','elements','hierarchy'))
    for k in ('assigned_papers','processed_papers','missing_coverage_papers','papers_with_elements'):num(c[k],True)
    need(c['assigned_papers']==c['processed_papers']+c['missing_coverage_papers'],'M2 paper denominator')
    need(c['papers_with_elements']<=c['processed_papers'] and c['scope']=='complete_assigned','M2 paper scope')
    partition=sum(ct[k] for k in ('versions_parsed','versions_empty','versions_partial','versions_failed','missing','versions_pending'))
    need(partition==ct['versions_total'] and ct['gather_failed']<=ct['versions_failed'],'M2 status partition')
    near(c['version_parse_rate'],ct['versions_parsed']/ct['versions_total'] if ct['versions_total'] else None)
    need(ct['versions_pending']==0,'Nonterminal M2 versions')
    counts(structure['elements_by_kind'],KINDS);counts(structure['papers_with_kind'],KINDS)
    counts(structure['entry_types'],TYPES);counts(structure['bibliography_fields_present'],FIELDS)
    kinds=structure['elements_by_kind'];papers=structure['papers_with_kind'];fields=structure['bibliography_fields_present']
    need(sum(kinds.values())==r['elements'] and sum(structure['entry_types'].values())==r['bibtex'],'M2 row taxonomy sum')
    need(kinds['document']==ct['versions_parsed'] and papers['document']==c['papers_with_elements'],'M2 root denominator')
    need(all(x<=c['processed_papers'] for x in papers.values()),'M2 papers/kind denominator')
    need(all(x<=r['bibtex'] for x in fields.values()),'M2 field denominator')
    need(fields['year_plausible']+fields['year_invalid']==fields['year_nonmissing'],'M2 year accounting')
    need(ct['elements_after']==r['elements'] and ct['bibtex_after']==r['bibtex'],'M2 counter rows')
    need(ct['elements_before']==r['hierarchy']+ct['versions_parsed'],'M2 occurrence accounting')
    need(ct['elements_after']<=ct['elements_before'],'M2 dedup count')
    near(s['dedup']['element_savings_rate'],(ct['elements_before']-ct['elements_after'])/ct['elements_before'] if ct['elements_before'] else None)
    for k in ('bibtex_duplicates','bibtex_unexportable','bibtex_unresolved'):
        num(s['dedup'][k],True);need(s['dedup'][k]==ct[k],'M2 bibliography counters')
    keys(d,DIST_KEYS)
    for key,value in d.items():
        h=histogram(value,integer_values=key!='paper_seconds')
        if key!='hierarchy_depth_occurrences':need(value['n']==c['processed_papers'],'M2 distribution denominator')
        if key.startswith('elements_'):
            kind=key.removeprefix('elements_').removesuffix('_per_processed_paper')
            near(value['sum'],kinds[kind]);need(value['n']-h.get(0,0)==papers[kind],'M2 kind cohort')
    near(d['bibtex_per_processed_paper']['sum'],r['bibtex'])
    near(d['observed_versions_per_processed_paper']['sum'],ct['versions_total'])
    if part:
        num(c['unresolved_selected_papers'],True)
        need(c['read_only_m1'] is True and c['unresolved_selected_papers']==0,'M2 source assurance')
        h=structure['hierarchy']
        for k in ('document_roots','edges','root_only_versions_unattributed','versions_with_edges'):num(h[k],True)
        need(h['structure']=='verified' and h['semantic_accuracy'] is None,'M2 structure evidence')
        need(h['document_roots']==ct['versions_parsed'] and h['edges']==r['hierarchy'],'M2 hierarchy counts')
        need(h['versions_with_edges']+h['root_only_versions_unattributed']==h['document_roots'],'M2 root-only count')
        need(d['hierarchy_depth_occurrences']['n']==h['edges']+h['versions_with_edges'],'M2 depth occurrence denominator')
        near(d['edge_represented_versions_per_processed_paper']['sum'],h['versions_with_edges'])
        ev=s['evidence'];need(ev['audit'] in ('not_checked','not_present'),'M2 audit state')
        for k in ('audit_specific_metrics','qc_120_cases','semantic_parsing_accuracy'):need(ev[k] is None,'Unsupported M2 QC claim')
        need(ev['version_key_membership']=='unavailable','Unsupported M2 exact-version claim')
        p=s['performance']
        for k in ('elapsed_seconds','average_seconds_per_publication','peak_rss_bytes','output_bytes','parts_bytes'):num(p[k])
        for k in ('average_rss_bytes','complete_cpu_colab_benchmark','disk_peak_bytes'):need(p[k] is None,'Unsupported M2 benchmark')
        need(p['elapsed_scope']=='single_invocation_including_resume' and p['per_paper_seconds_scope']=='coverage_record_may_reuse_shard_time','M2 timing scope')
        st=s['storage']
        for name,value in st['present_bytes'].items():
            if value is not None:num(value,True)
            need(value is not None or name=='bibtex_audit.json','Missing M2 stat')
        need(st['present_core_bytes']==sum(st['present_bytes'][k] for k in ('elements.parquet','hierarchy.parquet','bibtex.parquet','coverage.csv')),'M2 core storage scope')
        need(st['measured_parts_bytes'] is None,'Unsupported M2 measured parts')
        near(p['output_bytes'],st['declared_output_bytes']);near(p['parts_bytes'],st['declared_parts_bytes'])
    else:
        need(s['evidence']=={'audit_specific_metrics':None,'core':'verified','m2_qc_accuracy':None,'version_key_membership':'unavailable'},'M2 combined evidence')
        num(s['performance']['rss_ranges_measured'],True)
        for k in ('complete_end_to_end_seconds','mean_rss_bytes'):need(s['performance'][k] is None,'Unsupported M2 combined benchmark')
        for k in ('disk_peak_bytes','full_final_tree_bytes'):need(s['storage'][k] is None,'Unsupported M2 full storage')


def provenance(p):
    keys(p,('aggregator_observation','code','downstream_lineage','input_fingerprint_scope','limitations','m1_cohort_comparison','metric_dictionary_sha256','operator_attestation','policy_compatibility','policy_review_scope','production_assignments','ranges','schema_version','software','tool'))
    need(p['tool']=='m2_report/1.0.0','M2 tool schema')
    num(p['aggregator_observation']['elapsed_seconds'])
    num(p['aggregator_observation']['process_rss_at_end_bytes'],True)
    need(p['schema_version']==1 and type(p['schema_version']) is int,'M2 provenance schema')
    need(p['code']['commit']=='1f1ee64f3b7f349075b0221e109791749f60971e' and p['code']['dirty'] is False,'M2 source revision')
    need(p['code']['module_sha256']==SOURCE['module_sha256'],'M2 module provenance')
    need(p['production_assignments'] is True and p['operator_attestation'] is True,'M2 assignment attestation')
    need(p['metric_dictionary_sha256']==EXPECTED['metric_dictionary.md'],'M2 dictionary provenance')
    need(p['software']=={'ijson':'3.4.0.post0','ijson_backend':'yajl2_c','pyarrow':'23.0.1','python':'3.13.18'},'M2 aggregate software')
    need(p['policy_compatibility']=='identical_policy_fingerprints','M2 policy evidence')
    keys(p['ranges'],RANGES);keys(p['policy_review_scope'],RANGES)
    for key,r in p['ranges'].items():
        need(r['core']=='verified' and r['include_partial'] is True,'M2 range evidence')
        need(r['parser_version']=='1.0.0' and type(r['manifest_schema']) is int and r['manifest_schema']==1,'M2 parser schema')
        need(r['declared_software']=={'parser':'1.0.0','pyarrow':'23.0.1','python':'3.13.18'},'M2 declared software')
        need(r['policy_fingerprint']==p['policy_review_scope'][key]=='b353faffd8857dd4bbb02ea5046e17afe5d9f7d63328e5cd09568265e5e81eee','M2 policy mismatch')
        need(r['schema_fingerprint']=='0756b0f681c8782cd3dff4286b61c4466ac69918146235979ca5bf3ecbab3aa2','M2 schema fingerprint')
        for name,expected in SOURCE['range_bindings'][key].items():need(r['input_sha256'][name]==expected,'M2 release input binding')
    line=p['downstream_lineage']
    need(line['status']=='verified' and line['same_downstream_snapshot'] is True and line['release']=='e1-d7bb40a','M2 downstream release')
    need(line['receipt_sha256']==SOURCE['receipt_sha256']=='364ae3c45ae01d2fb469d333ab87e1f392995105c97ef5a0bf423eb77e808f7a','M2 E3 pin receipt')
    need(line['qc']==line['e2_e3_run_receipts']=='unavailable','Unsupported M2 run/QC claim')
    need([r['range'] for r in line['ranges']]==list(RANGES),'M2 lineage ranges')
    need(all(r['status']=='verified' and r['binding']=='exact_three_tables_and_manifest_sha256' for r in line['ranges']),'M2 lineage binding')
    need(p['m1_cohort_comparison']=={'status':'unavailable','two_source_recovery_attribution':None},'Unsupported M1 drift attribution')
    need(p['input_fingerprint_scope']=='sorted_publication_ids_only_not_source_bytes','M2 fingerprint scope')
    need(p['aggregator_observation']['scope']=='report_aggregation_not_parser_benchmark','M2 aggregation timing scope')


def validate(directory=ROOT/'data/m2'):
    directory=Path(directory);need(not directory.is_symlink() and not any(p.is_symlink() for p in directory.parents),'M2 symlink input root')
    entries=list(directory.rglob('*'));need(not any(p.is_symlink() for p in entries),'M2 symlink input')
    files={p.relative_to(directory).as_posix():p for p in entries if p.is_file()}
    need(set(files)==set(EXPECTED),'M2 input whitelist')
    need(sum(p.stat().st_size for p in files.values())<=10_000_000,'M2 payload size')
    docs={}
    for name,path in files.items():
        raw=path.read_bytes();need(hashlib.sha256(raw).hexdigest()==EXPECTED[name],'M2 SHA256 mismatch: '+name)
        if name.endswith('.json'):
            docs[name]=strict_json(raw.decode());privacy(docs[name])
        else:privacy_text(raw.decode())
    s=docs['summary.json'];d=docs['distributions.json'];p=docs['provenance.json'];provenance(p);summary(s,d)
    parts={k:docs[f'per_range/{k}/summary.json'] for k in RANGES}
    for k,a in parts.items():
        summary(a,docs[f'per_range/{k}/distributions.json'],part=True)
        need(a['coverage']['assigned_papers']==a['coverage']['processed_papers']==5000,'M2 assigned oracle')
        need(a['evidence']['audit']==p['ranges'][k]['audit'],'M2 audit provenance')
    for k in ('assigned_papers','processed_papers','missing_coverage_papers','papers_with_elements'):
        need(s['coverage'][k]==sum(a['coverage'][k] for a in parts.values()),'M2 combined paper sum')
    for k in COUNTERS:need(s['coverage']['counters'][k]==sum(a['coverage']['counters'][k] for a in parts.values()),'M2 combined counter sum')
    for group in ('rows','elements_by_kind','papers_with_kind','bibliography_fields_present','entry_types'):
        for key,value in s[group].items():need(value==sum(a['structure'][group][key] for a in parts.values()),'M2 combined structure sum')
    for key in DIST_KEYS:
        merged=Counter()
        for r in RANGES:merged.update(dict(docs[f'per_range/{r}/distributions.json'][key]['histogram']))
        need(dict(d[key]['histogram'])==dict(merged),'M2 merged histogram mismatch')
    near(s['performance']['observed_invocation_elapsed_sum_seconds'],sum(a['performance']['elapsed_seconds'] for a in parts.values()))
    near(s['performance']['observed_process_peak_rss_bytes'],max(a['performance']['peak_rss_bytes'] for a in parts.values()))
    need(s['performance']['rss_ranges_measured']==4,'M2 RSS measured ranges')
    need(s['storage']['present_core_bytes']==sum(a['storage']['present_core_bytes'] for a in parts.values()),'M2 combined storage')
    baseline=json.loads((ROOT/'tests/fixtures/m2_baseline.json').read_text())
    for group,values in baseline.items():
        target=s['coverage']['counters'] if group=='counters' else s['coverage'] if group=='coverage' else s[group]
        for key,expected in values.items():near(target[key],expected)
    return s,d,parts,p

if __name__=='__main__':
    try:
        validate(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'data/m2')
        print('PASS M2: 12 SHA256, schema/provenance, histogram cohorts and baseline')
    except (ValueError,KeyError,TypeError,ZeroDivisionError) as exc:sys.exit('FAIL M2: '+str(exc))
