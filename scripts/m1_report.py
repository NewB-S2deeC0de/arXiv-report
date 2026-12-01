"""Build-time tables/figures using only validated frozen aggregates."""
from pathlib import Path
import sys
import html
import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, HTML, Image


def repo_root(start=None):
    for p in [Path(start or Path.cwd()).resolve(), *Path(start or Path.cwd()).resolve().parents]:
        if (p/'tests/fixtures/m1_expected_sha256.json').is_file(): return p
    raise FileNotFoundError('Report repository root not found')

ROOT=repo_root()
sys.path.insert(0,str(ROOT/'scripts'))
from validate_m1_inputs import validate
S,D,R=validate(ROOT/'data/m1')
plt.rcParams.update({'font.family':'DejaVu Sans','figure.figsize':(9,4),'figure.dpi':120,'axes.spines.top':False,'axes.spines.right':False})
MISSING='Chưa đủ bằng chứng'


def fmt(x):
    if x is None: return MISSING
    if type(x) is bool: return 'Có' if x else 'Không'
    if isinstance(x,float): return f'{x:,.4f}'
    return str(x)


def mb(x): return None if x is None else x/1e6

def mib(x): return None if x is None else x/2**20


def table(identifier, title, rows, source):
    frame=pd.DataFrame(rows,dtype=object)
    frame=frame.map(fmt)
    display(HTML(f'<section id="{identifier}"><h3>{identifier} · {html.escape(title)}</h3>'+frame.to_html(index=False,escape=True)+f'<p>Nguồn: {html.escape(source)}</p></section>'))


def show_figure(fig):
    buffer=io.BytesIO()
    fig.savefig(buffer,format='png',bbox_inches='tight')
    display(Image(data=buffer.getvalue(),alt='Biểu đồ thống kê M1; đơn vị, cohort và nguồn được ghi trong caption và bảng kèm theo.'))
    plt.close(fig)


def figure(identifier, title, ax, caption):
    ax.set_title(title);ax.grid(axis='y',alpha=.2);ax.figure.tight_layout();show_figure(ax.figure)
    display(HTML(f'<p><strong>{identifier}</strong> · {html.escape(caption)}</p>'))


def coverage():
    c=S['coverage']
    rows=[]
    for stage,den,rate in [('discovery','assigned_papers','paper_export_rate'),('metadata','metadata_versions_total','metadata_version_success_rate'),('source','source_versions_total','source_coverage_rate'),('reference','reference_versions_total','reference_version_success_rate')]:
        for status,n in c[stage+'_status'].items(): rows.append({'Stage':stage,'Trạng thái':status,'n':n,'Mẫu số':c[den],'Đơn vị':'paper' if stage=='discovery' else 'version','Tỷ lệ trạng thái (%)':100*n/c[den]})
    table('C1','Coverage và mẫu số theo stage',rows,'summary.coverage; exported_papers = assigned_papers = 20000; source coverage gồm no_tex')
    fig,axs=plt.subplots(1,4,figsize=(11,4))
    for ax,stage,den in zip(axs,['discovery','metadata','source','reference'],['assigned_papers','metadata_versions_total','source_versions_total','reference_versions_total']):
        statuses=c[stage+'_status'];ax.bar(range(len(statuses)),list(statuses.values()),color=['#24758a','#d28a36','#a24646'][:len(statuses)])
        ax.set_xticks(range(len(statuses)),list(statuses),rotation=35,ha='right');ax.set_title(f'{stage}\nn={c[den]:,}');ax.set_ylabel('paper' if stage=='discovery' else 'version')
        for i,n in enumerate(statuses.values()):ax.text(i,n,str(n),ha='center',va='bottom',fontsize=8)
    fig.tight_layout();show_figure(fig)
    display(HTML('<p><strong>C2</strong> · Status độc lập từng stage, nguồn summary.coverage. Các panel có mẫu số riêng.</p>'))
    rows=[]
    for key,s in R.items():
        c=s['coverage'];rows.append({'Range':key,'Assigned':c['assigned_papers'],'Exported':c['exported_papers'],'Version n':c['source_versions_total'],**c['source_status'],'Source coverage (%)':100*c['source_coverage_rate'],'TeX (%)':100*c['tex_availability_rate'],'Reference (%)':100*c['reference_version_success_rate']})
    table('C3','So sánh bốn range',rows,'per_range/*/summary.coverage; no_tex khác succeeded')


def sizes():
    rows=[]
    fig,axs=plt.subplots(1,3,figsize=(11,4))
    for ax,(name,values) in zip(axs,D['source_sizes'].items()):
        a=np.asarray(values); q=np.quantile(a,[.25,.5,.75,.95])
        rows.append({'Metric':name,'n':len(a),'Mean bytes/version':S['source']['mean_'+name],'Q25 bytes':q[0],'Median bytes':q[1],'Q75 bytes':q[2],'Q95 bytes':q[3],'Zero n':int((a==0).sum())})
        ax.plot(np.sort(a)/1e6,np.arange(1,len(a)+1)/len(a));ax.set_xscale('symlog',linthresh=.001);ax.set_xlabel('MB/version (symlog, gồm 0)');ax.set_ylabel('ECDF');ax.set_title(name+'\nn='+str(len(a)))
    fig.tight_layout();show_figure(fig)
    table('C4','Kích thước source: các mẫu biên riêng',rows,'distributions.source_sizes; summary.source. 1 MB = 10^6 bytes. Không ghép cặp arrays.')


def references():
    refs=S['references'];a=np.asarray(D['references_per_successful_version'])
    table('C5','Reference snapshot và paper union',[{'Cohort':'Successful version','n':refs['successful_version_sample_count'],'Mean references':refs['mean_per_successful_version'],'Query success (%)':S['coverage']['reference_version_success_rate']*100},{'Cohort':'Paper union có snapshot (gồm legacy nếu có)','n':refs['paper_union_sample_count'],'Mean references':refs['mean_paper_union_with_snapshot'],'Query success (%)':None},{'Cohort':'Cặp citing-paper/reference-arXiv dedup','n':refs['paper_union_rows_with_arxiv_id'],'Mean references':None,'Query success (%)':None}],'summary.references; coverage.reference_version_success_rate; legacy_snapshots_excluded='+str(refs['legacy_snapshots_excluded']))
    fig,ax=plt.subplots();ax.plot(np.sort(a),np.arange(1,len(a)+1)/len(a));ax.set_xlabel('References / successful version');ax.set_ylabel('ECDF');figure('C5-F','Phân phối references theo version',ax,f'distributions.references_per_successful_version; n={len(a)}. Không phải phân phối per-paper; not_found không phải empty thành công.')


def performance():
    p=S['performance']
    fields=['sessions','wall_time_measured_sessions','wall_time_coverage_complete','active_wall_seconds','calendar_elapsed_seconds','discovery_observed_span_seconds','paper_observed_span_mean_seconds','paper_observed_span_sample_count','mean_active_seconds_per_assigned_paper']
    table('C6','Thời gian quan sát và mức đầy đủ',[{'Field':k,'Giá trị':p[k],'Đơn vị':'seconds' if 'seconds' in k else 'count / flag'} for k in fields],'summary.performance; wall có overlap và thiếu coverage; observed span gồm chờ, không phải CPU time')
    a=np.asarray(D['paper_observed_spans_seconds']);fig,ax=plt.subplots();ax.hist(a/60,bins=40,color='#24758a');ax.set_xlabel('Observed span (phút/paper)');ax.set_ylabel('Paper count');figure('C6-F','Observed spans của paper',ax,f'distributions.paper_observed_spans_seconds; n={len(a)}; worker overlap/chờ được giữ nguyên.')
    rows=[]
    for key,s in [('Tổng hợp',S),*R.items()]:
        q=s['performance'];rows.append({'Range':key,'RSS peak MiB':mib(q['rss_peak_bytes']),'RSS weighted mean MiB':mib(q['rss_time_weighted_mean_bytes']),'Sample n':q['resource_sample_count'],'Sampled seconds':q['rss_sampled_seconds']})
    table('C7','Process RSS quan sát',rows,'summary/per_range.performance; 1 MiB = 2^20 bytes; peak là max, mean weighted theo sampled seconds')
    fig,ax=plt.subplots();x=np.arange(len(rows));ax.bar(x-.18,[r['RSS peak MiB'] for r in rows],.36,label='Peak');ax.bar(x+.18,[r['RSS weighted mean MiB'] for r in rows],.36,label='Time-weighted mean');ax.set_xticks(x,['Group','R1','R2','R3','R4']);ax.set_ylabel('Process RSS (MiB)');ax.legend();figure('C7-F','RSS tổng hợp và bốn range',ax,'Mẫu số và interval xem C7. Không cộng các peak, không phải RAM toàn hệ thống.')
    rows=[]
    for key,s in [('Tổng hợp (max quan sát)',S),*R.items()]:
        q=s['performance'];rows.append({'Range':key,'Touched-path peak MB':mb(q['disk_observed_peak_bytes']),'Export logical MB':mb(q['export_snapshot_logical_bytes']),'Final full tree MB':mb(q['final_data_logical_bytes'])})
    table('C8','Disk theo hai scope riêng',rows,'summary/per_range.performance; session_touched_paths và export_snapshot_logical_bytes. Hai cột không phải before/after; full dataset chưa đo.')
    fig,axs=plt.subplots(1,2,figsize=(9,4))
    for ax,field in zip(axs,['Touched-path peak MB','Export logical MB']):
        ax.bar(['R1','R2','R3','R4'],[r[field] for r in rows[1:]],color='#24758a');ax.set_ylabel('MB');ax.set_title(field)
    fig.tight_layout();show_figure(fig)
    display(HTML('<p><strong>C8-F</strong> · per_range.performance; trục y riêng cho hai scope, không phải mức giảm dung lượng.</p>'))
    rows=[]
    for key,s in R.items():
        q=s['performance'];rows.append({'Range':key,'Sessions':q['sessions'],'Wall measured':q['wall_time_measured_sessions'],'Wall incomplete n':len(q['wall_time_incomplete_run_ids']),'Wall complete':q['wall_time_coverage_complete'],'API wait complete':q['api_wait_coverage_complete'],'Reference metadata accuracy':None,'Full final size':q['final_data_logical_bytes']})
    table('C9','Evidence coverage và gaps',rows,'per_range.performance; API wait chỉ chấp nhận frozen events checksum/pairing, không cộng historical summaries')
    display(HTML('<p>M1_EXECUTION_VERIFIED: frozen inputs validated and C6–C9 rendered.</p>'))
