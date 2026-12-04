"""Pinned aggregate gate; full private archive verification remains a local review step."""
import hashlib
import re
from pathlib import Path
from datetime import datetime
from validate_m2_inputs import ROOT,RANGES,need,num,near,strict_json,privacy

FILES={'cpu-microbenchmark/summary.json','cpu-microbenchmark/provenance.json','projection-review.json'}
RECEIPT=ROOT/'data/final-review-receipt.json'
ARCHIVE='f67ed81768ced9829f68e344e23032a2a75d8d35694bc15e77e4a77c7a3504d5'
HELPER='83af6ab14090a144c3782e92ae4ffff0450221a2'
PARSER='1f1ee64f3b7f349075b0221e109791749f60971e'
MARKER='75840f0d658bc671009ea8c2e4bdc9a67cfe6df337f507129dcb5764334056f3'
PROJECTION='dea7a59846e78f447c21627676ed158fb978ad26614509ed45fb8797f0380d45'
ATTEMPT_KEYS=set('id status failure_reason selected_publications selected_observed_versions selected_by_range seed workers all_selected_single_version returncode wall_seconds staging_complete staging_seconds staged_input_bytes staging_wall_fraction parser_invocation_seconds paper_seconds_sum paper_seconds_mean paper_seconds_n coverage_rows coverage_counters sample_count rss_sampled_seconds rss_sampled_peak_bytes rss_time_weighted_mean_bytes parser_parent_peak_rss_bytes sample_cadence_seconds sampler_overhead_seconds disk_sampling_state unstable_disk_samples output_sampled_peak_bytes scratch_sampled_peak_bytes final_output_logical_bytes core_parquet_bytes parquet_rows manifest_validation_warnings started_at finished_at'.split())
SUMMARY_KEYS={'schema_version','scope','attempts','environment','extrapolated_full_cohort_seconds','m1_network_benchmark','timing_scope','rss_scope','disk_scope','cohort_limit'}
TIMING_SCOPE='local_wrapper_including_drive_to_ssd_staging_parser_monitoring_excluding_setup_prior_downloads_and_drive_sync'
RSS_SCOPE='sampled_process_tree_sum_shared_pages_may_double_count_peaks_may_be_missed_mean_over_live_intervals'
DISK_SCOPE='owned_local_scratch_output_logical_bytes_not_corpus_or_physical_peak'


def safe(p):
    p=Path(p).absolute();need(not any(v.is_symlink() for v in [p,*p.parents]),'Final review symlink');return p


def check_summary(s):
    need(set(s)==SUMMARY_KEYS and s['scope']=='cpu_cohort_microbenchmark_not_full_dataset','Microbenchmark scope/schema')
    need(s['extrapolated_full_cohort_seconds'] is None and s['m1_network_benchmark']=='not_run','Forbidden extrapolation/M1 benchmark')
    need(s['timing_scope']==TIMING_SCOPE and s['rss_scope']==RSS_SCOPE and s['disk_scope']==DISK_SCOPE,'Measurement scope changed')
    need(s['cohort_limit']=='four_single_version_publications_one_per_range_not_representative_or_multiversion_test','Cohort limitation missing')
    env=s['environment'];need(set(env)=={'cpu','logical_cpus','host_ram_bytes','python','software'},'Environment schema')
    need(env['python']=='3.13.18' and env['software']=={'pyarrow':'23.0.1','psutil':'7.2.2'} and env['cpu']=='x86_64','Reviewed runtime')
    num(env['logical_cpus'],integer=True);num(env['host_ram_bytes'],integer=True)
    need(env['logical_cpus']>0 and env['host_ram_bytes']>0,'Environment capacity')
    need(len(s['attempts'])==2 and [a['id'] for a in s['attempts']]==['attempt_20','micro_4'],'Two separate attempts required')
    for a,n,versions in zip(s['attempts'],[20,4],[40,4]):
        need(set(a)==ATTEMPT_KEYS,'Attempt schema')
        for key in ('selected_publications','selected_observed_versions','seed','workers','returncode','unstable_disk_samples'):num(a[key],integer=True)
        need(type(a['staging_complete']) is bool and type(a['all_selected_single_version']) is bool,'Attempt flag types')
        need(a['selected_publications']==n and a['selected_observed_versions']==versions and a['seed']==63 and a['workers']==1,'Cohort denominator')
        need(a['selected_by_range']=={k:n//4 for k in RANGES},'Range balance')
        need(a['disk_sampling_state']=='complete' and a['unstable_disk_samples']==0 and a['sample_cadence_seconds']==.5,'Resource observation quality')
        for k in ('wall_seconds','rss_sampled_seconds','rss_time_weighted_mean_bytes','sampler_overhead_seconds'):num(a[k])
        for k in ('sample_count','rss_sampled_peak_bytes','scratch_sampled_peak_bytes','paper_seconds_n','coverage_rows'):num(a[k],integer=True)
        need(0<a['rss_sampled_seconds']<=a['wall_seconds'] and a['sampler_overhead_seconds']<=a['wall_seconds'] and a['sample_count']>1,'Sampling intervals')
        need(a['rss_time_weighted_mean_bytes']<=a['rss_sampled_peak_bytes'],'RSS mean/peak')
        delta=(datetime.fromisoformat(a['finished_at'])-datetime.fromisoformat(a['started_at'])).total_seconds();need(abs(delta-a['wall_seconds'])<1,'Wall time binding')
    failed,ok=s['attempts']
    need(failed['status']=='incomplete' and failed['failure_reason']=='staging_wall_budget' and failed['returncode']==1 and failed['staging_complete'] is False,'Failed attempt promoted')
    need(failed['all_selected_single_version'] is False and failed['coverage_rows']==failed['paper_seconds_n']==0,'Failed parser denominator')
    for k in ('staging_seconds','staged_input_bytes','staging_wall_fraction','parser_invocation_seconds','paper_seconds_sum','paper_seconds_mean','coverage_counters','parser_parent_peak_rss_bytes','output_sampled_peak_bytes','final_output_logical_bytes','core_parquet_bytes','parquet_rows','manifest_validation_warnings'):
        need(failed[k] is None,'Failed/unobserved metric promoted')
    need(ok['status']=='completed' and ok['failure_reason'] is None and ok['returncode']==0 and ok['staging_complete'] is True and ok['all_selected_single_version'] is True,'Accepted attempt status')
    need(ok['coverage_rows']==ok['paper_seconds_n']==4,'Success denominator')
    need(ok['coverage_counters']=={k:4 if k in ('versions_total','versions_parsed') else 0 for k in ('versions_total','versions_parsed','versions_empty','versions_partial','versions_pending','versions_failed','missing','gather_failed')},'Coverage mismatch')
    for value in ok['coverage_counters'].values():num(value,integer=True)
    for k in ('staging_seconds','staging_wall_fraction','parser_invocation_seconds','paper_seconds_sum','paper_seconds_mean'):num(ok[k])
    near(ok['staging_seconds']/ok['wall_seconds'],ok['staging_wall_fraction']);need(0<ok['staging_wall_fraction']<1,'Stage scope')
    near(ok['paper_seconds_mean']*4,ok['paper_seconds_sum'])
    need(ok['staging_seconds']+ok['parser_invocation_seconds']<=ok['wall_seconds'],'Time scopes overlap incorrectly')
    for k in ('staged_input_bytes','parser_parent_peak_rss_bytes','final_output_logical_bytes','output_sampled_peak_bytes','core_parquet_bytes','manifest_validation_warnings'):num(ok[k],integer=True)
    need(ok['core_parquet_bytes']<=ok['final_output_logical_bytes']==ok['output_sampled_peak_bytes']<=ok['scratch_sampled_peak_bytes'],'Output scope')
    need(set(ok['parquet_rows'])=={'elements','hierarchy','bibtex'},'Parquet scope')
    for value in ok['parquet_rows'].values():num(value,integer=True)
    return s


def validate(receipt=RECEIPT,root=None):
    root=safe(root or ROOT/'data');receipt=safe(receipt)
    if not receipt.exists():
        need(not any((root/n).exists() for n in FILES),'Unreceipted final aggregates');return None
    need(receipt.stat().st_size<10000,'Final receipt size');expected=strict_json(receipt.read_text())
    need(set(expected)=={'schema_version','source_archive_sha256','files'} and type(expected['schema_version']) is int and expected['schema_version']==1,'Final receipt schema')
    need(expected['source_archive_sha256']==ARCHIVE and set(expected['files'])==FILES,'Independent archive binding')
    docs={}
    need({p.relative_to(root).as_posix() for p in (root/'cpu-microbenchmark').rglob('*') if p.is_file()}=={n for n in FILES if n.startswith('cpu-microbenchmark/')},'No raw/private benchmark files allowed')
    for n,h in expected['files'].items():
        p=safe(root/n);need(p.is_file() and p.stat().st_size<100000,'Aggregate size/type')
        need(re.fullmatch('[0-9a-f]{64}',h) and hashlib.sha256(p.read_bytes()).hexdigest()==h,'Final checksum mismatch')
        obj=strict_json(p.read_text());privacy(obj);need(type(obj['schema_version']) is int and obj['schema_version']==1,'Final schema')
        docs[n]=obj
    check_summary(docs['cpu-microbenchmark/summary.json'])
    p=docs['cpu-microbenchmark/provenance.json']
    need(set(p)=={'schema_version','archive_sha256','archive_metadata_checksum_matched','helper_commit','parser_commit','snapshot_marker_sha256','receipt_sha256','verification','verification_limit','private_artifacts_published'},'Provenance schema')
    need(p['archive_sha256']==ARCHIVE and p['archive_metadata_checksum_matched'] is True and p['helper_commit']==HELPER and p['parser_commit']==PARSER and p['snapshot_marker_sha256']==MARKER,'Reviewed lineage')
    need(p['private_artifacts_published'] is False and p['verification_limit']=='offline_receipt_acceptance_not_cryptographic_execution_attestation_or_semantic_quality_certification','Private evidence scope')
    need(p['verification']=={'staged_files_rehashed':54,'manifest_outputs_rehashed':5,'parquet_metadata_rows_checked':True,'coverage_per_id_and_aggregates_checked':True,'resource_metrics_recomputed':True,'archive_extraction_bytes_bound':True},'Acceptance checks')
    for key in ('parquet_metadata_rows_checked','coverage_per_id_and_aggregates_checked','resource_metrics_recomputed','archive_extraction_bytes_bound'):need(type(p['verification'][key]) is bool,'Verification flag type')
    for key in ('staged_files_rehashed','manifest_outputs_rehashed'):num(p['verification'][key],integer=True)
    need(set(p['receipt_sha256'])=={'success','failed'},'Receipt attempts')
    for group,names in [('success',{'benchmark_review.json','resource_samples.csv','private_result.json','private_config.json','work/staging.json','work/output/coverage.csv','work/output/manifest.json'}),('failed',{'benchmark_review.json','resource_samples.csv','private_result.json','private_config.json'})]:
        need(set(p['receipt_sha256'][group])==names and all(re.fullmatch('[0-9a-f]{64}',v) for v in p['receipt_sha256'][group].values()),'Private receipt hash commitments')
    pr=docs['projection-review.json'];need(set(pr)=={'schema_version','status','rows','projection_sha256','source_marker_sha256','source_csv_sha256','per_id_counter_comparisons','private_artifact_published'},'Projection review schema')
    need(pr['status']=='accepted_private_not_released' and pr['rows']==20000 and pr['per_id_counter_comparisons']==160000 and pr['projection_sha256']==PROJECTION and pr['source_marker_sha256']==MARKER and pr['private_artifact_published'] is False,'Projection scope/release')
    need(re.fullmatch('[0-9a-f]{64}',pr['source_csv_sha256']),'Projection source binding')
    return docs


if __name__=='__main__':
    result=validate();print('PASS final review: accepted aggregate lineage/scopes/nulls; private archive recheck requires authorized local evidence' if result else 'PASS final review: pending')
