"""Offline frozen-input gate. Never rewrites inputs or expectations."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = json.loads((ROOT / 'tests/fixtures/m1_expected_sha256.json').read_text())
EXPORTS = ['export-8be52dbbf1f2', 'export-d4fa2bdb2581', 'export-7e3af1fb6642', 'export-1930291597e0']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def strict_json(text):
    def bad(_):
        raise ValueError('Nonfinite JSON')
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'Duplicate JSON key')
            result[key] = value
        return result
    result=json.loads(text, parse_constant=bad, object_pairs_hook=pairs)
    def finite(x):
        if isinstance(x,dict):
            for value in x.values(): finite(value)
        elif isinstance(x,list):
            for value in x: finite(value)
        elif type(x) is float: require(math.isfinite(x),'Nonfinite JSON')
    finite(result)
    return result


def privacy(text):
    patterns = [r'/(?:content/drive|home|Users)/', r'[A-Za-z]:\\',
                r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', r'gh[pousr]_[A-Za-z0-9]{20,}',
                r'(?i)(?:api_key|access_token|authorization)\s*[=:]\s*["\x27]?[A-Za-z0-9_-]{12,}']
    require(not any(re.search(p, text) for p in patterns), 'Privacy scan rejected input')


def numeric(value, integer=False):
    require(type(value) in ((int,) if integer else (int, float)), 'Invalid numeric type')
    require(math.isfinite(value) and value >= 0, 'Invalid numeric value')


def near(a, b):
    require(math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-9), 'Metric mismatch')


def summary(s, d):
    c=s['coverage']; p=s['performance']; src=s['source']; refs=s['references']
    for k,v in c.items():
        if isinstance(v,dict):
            for n in v.values(): numeric(n, True)
            require(set(v) <= {'succeeded','no_tex','not_found','failed'}, 'Nonterminal status')
        else: numeric(v, not k.endswith('rate'))
    for stage,den in [('discovery','assigned_papers'),('metadata','metadata_versions_total'),('source','source_versions_total'),('reference','reference_versions_total')]:
        require(sum(c[stage+'_status'].values())==c[den], 'Status denominator mismatch')
    for rate,num,den in [('paper_export_rate','exported_papers','assigned_papers'),('metadata_version_success_rate','metadata_versions_succeeded','metadata_versions_total'),('reference_version_success_rate','reference_versions_succeeded','reference_versions_total')]:
        require(c[den]>0,'Zero denominator');near(c[rate],c[num]/c[den])
    st=c['source_status'];near(c['tex_availability_rate'],st['succeeded']/c['source_versions_total']);near(c['source_coverage_rate'],(st['succeeded']+st['no_tex'])/c['source_versions_total'])
    for k in ['assigned_papers','exported_papers','metadata_versions_total','metadata_versions_succeeded','source_versions_total','reference_versions_total','reference_versions_succeeded']:
        numeric(c[k],True)
    require(c['metadata_versions_succeeded']==c['metadata_status']['succeeded'],'Metadata count mismatch')
    require(c['reference_versions_succeeded']==c['reference_status']['succeeded'],'Reference count mismatch')
    for k in ['successful_version_sample_count','paper_union_sample_count','paper_union_rows_with_arxiv_id','legacy_snapshots_excluded']:numeric(refs[k],True)
    require(refs['successful_version_sample_count']==c['reference_versions_succeeded'],'Reference cohort mismatch')
    require(refs['paper_union_sample_count']<=c['exported_papers'],'Paper union denominator')
    numeric(refs['mean_paper_union_with_snapshot'])
    for name in ['compressed_bytes','unpacked_bytes','kept_bytes']:
        numeric(src[name+'_sample_count'],True)
        numeric(src['mean_'+name])
        values=d['source_sizes'][name]
        require(len(values)==src[name+'_sample_count'], 'Size sample mismatch')
        for v in values: numeric(v)
        near(sum(values)/len(values),src['mean_'+name])
    for key,n,mean in [('references_per_successful_version',refs['successful_version_sample_count'],refs['mean_per_successful_version']),('paper_observed_spans_seconds',p['paper_observed_span_sample_count'],p['paper_observed_span_mean_seconds'])]:
        a=d[key]; require(len(a)==n,'Sample mismatch')
        for v in a: numeric(v)
        near(sum(a)/len(a),mean)
    for k in ['active_wall_seconds','calendar_elapsed_seconds','discovery_observed_span_seconds','rss_peak_bytes','rss_sampled_seconds','rss_time_weighted_mean_bytes','resource_sample_count','disk_observed_peak_bytes','export_snapshot_logical_bytes','sessions','wall_time_measured_sessions']: numeric(p[k])
    for k in ['resource_sample_count','sessions','wall_time_measured_sessions','paper_observed_span_sample_count']:numeric(p[k],True)
    require(type(p['wall_time_coverage_complete']) is bool,'Invalid completeness')
    require(p['final_data_logical_bytes'] is None,'Unexpected full storage measurement')
    require(p['disk_peak_scope']=='session_touched_paths','Disk scope')
    if not p['wall_time_coverage_complete']: require(p['mean_active_seconds_per_assigned_paper'] is None,'Partial wall mean')


def validate(directory=ROOT/'data/m1'):
    directory=Path(directory)
    require(not directory.is_symlink() and not any(p.is_symlink() for p in directory.parents),'Symlink root or ancestor')
    entries=list(directory.rglob('*'))
    require(not any(p.is_symlink() for p in entries),'Symlink input')
    files={p.relative_to(directory).as_posix():p for p in entries if p.is_file()}
    require(set(files)==set(EXPECTED),'Input whitelist mismatch')
    require(sum(p.stat().st_size for p in files.values())<=10_000_000,'Handoff too large')
    docs={}
    for name,path in files.items():
        raw=path.read_bytes();require(hashlib.sha256(raw).hexdigest()==EXPECTED[name], 'SHA256 mismatch: '+name)
        content=raw.decode();privacy(content)
        if name.endswith('.json'): docs[name]=strict_json(content)
    prov=docs['provenance.json']; require(prov['source_commit']=='768f065a270df66f0272be53da6ec561fa55cab3' and prov['dirty'] is False,'Source provenance')
    require(prov['output_checksums']=={k:v for k,v in EXPECTED.items() if k!='provenance.json'},'Provenance checksums')
    ranges=sorted(p.split('/')[1] for p in files if p.startswith('per_range/') and p.endswith('/summary.json'))
    require([r['key'] for r in prov['ranges']]==ranges,'Range provenance')
    require([r['export'] for r in prov['ranges']]==EXPORTS,'Export provenance')
    s=docs['summary.json'];summary(s,docs['distributions.json']);parts=[]
    for r,e in zip(ranges,EXPORTS):
        x=docs[f'per_range/{r}/summary.json'];summary(x,docs[f'per_range/{r}/distributions.json']);parts.append(x)
        require(x['coverage']['assigned_papers']==5000 and x['provenance']['export_run_id']==e,'Range identity')
        require(x['performance']['effective_crawler_throughput_per_hour'] is None,'Unexpected throughput')
    c=s['coverage'];require(c['assigned_papers']==c['exported_papers']==20000,'Paper oracle')
    require(c['metadata_versions_total']==c['source_versions_total']==c['reference_versions_total']==32936,'Version oracle')
    require(c['source_status']=={'succeeded':30594,'no_tex':2223,'not_found':119},'Source oracle')
    require(c['reference_status']=={'succeeded':32909,'not_found':27},'Reference oracle')
    for k,v in c.items():
        if isinstance(v,dict):
            for status,count in v.items(): require(sum(x['coverage'][k].get(status,0) for x in parts)==count,'Range status sum')
        elif not k.endswith('rate'): require(sum(x['coverage'][k] for x in parts)==v,'Range count sum')
    p=s['performance'];require(p['sessions']==45 and len(p['wall_time_incomplete_run_ids'])==8,'Session oracle')
    for k,v in {'active_wall_seconds':222564.847325914,'calendar_elapsed_seconds':781486.319771,'discovery_observed_span_seconds':4676.865477409,'paper_observed_span_mean_seconds':2328.00827864548,'rss_peak_bytes':478089216.,'rss_time_weighted_mean_bytes':345339637.65507895,'rss_sampled_seconds':127496.34952123697,'resource_sample_count':146648,'disk_observed_peak_bytes':4420495884.,'export_snapshot_logical_bytes':161764597}.items(): near(p[k],v)
    near(p['rss_time_weighted_mean_bytes'],sum(x['performance']['rss_time_weighted_mean_bytes']*x['performance']['rss_sampled_seconds'] for x in parts)/sum(x['performance']['rss_sampled_seconds'] for x in parts))
    return s, docs['distributions.json'], dict(zip(ranges,parts))

if __name__=='__main__':
    try: validate(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'data/m1');print('PASS: 12 frozen inputs, provenance, samples and baseline')
    except (ValueError,KeyError,TypeError,ZeroDivisionError) as exc: sys.exit('FAIL: '+str(exc))
