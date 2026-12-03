"""M2 build-time analysis: validated aggregates only, exact weighted histograms."""
from pathlib import Path
import sys
import html
import io
import base64
import hashlib
import uuid
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, HTML


def repo_root(start=None):
    p=Path(start or Path.cwd()).resolve()
    for root in [p,*p.parents]:
        if (root/'tests/fixtures/m2_expected_sha256.json').is_file():return root
    raise FileNotFoundError('M2 report repository root unavailable')

ROOT=repo_root();sys.path.insert(0,str(ROOT/'scripts'))
from validate_m2_inputs import validate, KINDS, EXPECTED, strict_json
S,D,R,P=validate(ROOT/'data/m2')
plt.rcParams.update({'font.family':'DejaVu Sans','figure.figsize':(9,4.5),'figure.dpi':140,'axes.spines.top':False,'axes.spines.right':False})
MISSING='Chưa đủ bằng chứng'
STATUS=('versions_parsed','versions_empty','versions_partial','versions_failed','missing','versions_pending')
COLORS=('#0072B2','#56B4E9','#E69F00','#D55E00','#CC79A7','#999999')
LABELS=('Parsed (có tree)','Empty','Partial (chưa tree)','Failed','Missing','Pending')
ALIASES={key:'R'+str(i) for i,key in enumerate(R,1)}


def fmt(x):
    if x is None:return MISSING
    if type(x) is bool:return 'Có' if x else 'Không'
    if isinstance(x,(int,np.integer)):return f'{x:,}'
    if isinstance(x,(float,np.floating)):return f'{x:,.4f}'
    return str(x)


def gib(x):return None if x is None else x/2**30

def mb(x):return None if x is None else x/10**6


def table(identifier,title,rows,source):
    frame=pd.DataFrame(rows,dtype=object).map(fmt)
    display(HTML(f'<section id="{identifier}"><h3>{identifier} · {html.escape(title)}</h3>'
      f'<div style="max-width:100%;overflow-x:auto" tabindex="0" role="region" aria-label="{html.escape(title)}">'
      +frame.to_html(index=False,escape=True)+'</div><p>Nguồn/cohort: '+html.escape(source)+'</p></section>'))


def figure(identifier,title,fig,caption):
    fig.suptitle(title,fontsize=12);fig.tight_layout()
    buffer=io.BytesIO();fig.savefig(buffer,format='png',bbox_inches='tight')
    alt=identifier+' — '+title+'. '+caption
    display({'image/png':base64.b64encode(buffer.getvalue()).decode('ascii'),'text/plain':alt},
            raw=True,metadata={'image/png':{'alt':alt}})
    plt.close(fig)
    display(HTML('<p><strong>'+identifier+'</strong> · '+html.escape(caption)+'</p>'))


def ecdf(ax,dist,xlabel):
    pairs=dist['histogram']
    if dist['n']==0:
        ax.text(.5,.5,MISSING,ha='center',transform=ax.transAxes);return
    x=np.asarray([v for v,n in pairs]);y=np.cumsum([n for v,n in pairs])/dist['n']
    ax.step(x,y,where='post',color=COLORS[0]);ax.set_xlabel(xlabel);ax.set_ylabel('Tần suất tích lũy');ax.set_ylim(0,1.02);ax.grid(alpha=.2)


def distrow(name,dist):
    return {'Metric':name,'n':dist['n'],'Mean':dist['mean'],'Median':dist['quantiles']['0.5'],'Q95':dist['quantiles']['0.95']}


def coverage():
    table('M2-C1','Phạm vi paper và version',[
      {'Range':ALIASES[k]+' · '+k,'Assigned papers':a['coverage']['assigned_papers'],'Processed papers':a['coverage']['processed_papers'],
       'Có elements':a['coverage']['papers_with_elements'],'Missing coverage':a['coverage']['missing_coverage_papers'],
       'Observed versions':a['coverage']['counters']['versions_total'],'Parse rate (%)':100*a['coverage']['version_parse_rate']} for k,a in R.items()],
       'per_range.summary.coverage. Paper và version là hai mẫu số riêng; 5.000 assigned/range.')
    table('M2-C1-status','Trạng thái version — không cộng gather_failed lần nữa',[
       {'Range':ALIASES[k],**{label:a['coverage']['counters'][field] for field,label in zip(STATUS,LABELS)},'n observed':a['coverage']['counters']['versions_total'],
        'Gather failed (subset failed)':a['coverage']['counters']['gather_failed']} for k,a in R.items()], 'per_range.summary.coverage.counters; parsed/all observed. include_partial=true cho cả bốn range.')
    fig,ax=plt.subplots(figsize=(9,4.5));bottom=np.zeros(4);x=np.arange(4)
    for field,label,color in zip(STATUS,LABELS,COLORS):
        values=np.array([a['coverage']['counters'][field]/a['coverage']['counters']['versions_total']*100 for a in R.values()])
        ax.bar(x,values,bottom=bottom,label=label,color=color);bottom+=values
    ax.set_xticks(x,[f'{ALIASES[k]}\nn={a["coverage"]["counters"]["versions_total"]:,}' for k,a in R.items()]);ax.set_ylabel('% observed versions');ax.set_ylim(0,101)
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.16),ncol=3,fontsize=8)
    figure('M2-C1-F','Status theo range, cùng mẫu số trong mỗi cột',fig,'Nguồn: coverage.counters; empty không phải failure. Parsed là finalized tree xuất được dưới include_partial=true, không bảo đảm sạch hoàn toàn.')


def versions():
    dist=D['observed_versions_per_processed_paper']
    table('M2-C2','Observed versions mỗi processed paper',[distrow('Group',dist)]+[distrow(ALIASES[k],load_dist(k,'observed_versions_per_processed_paper')) for k in R],
          'distributions.observed_versions_per_processed_paper; n=processed papers, Type-7 quantiles, không có ID hoặc exact version keys.')
    fig,ax=plt.subplots();ecdf(ax,dist,'Observed versions / processed paper')
    figure('M2-C2-F','Phân phối số version được quan sát',fig,f'Exact weighted ECDF, n={dist["n"]:,} paper; histogram biên không cho phép suy per-paper success rate hoặc đầy đủ lịch sử revision.')


def load_dist(key,name):return RD[key][name]

RD={}
for k in R:
    name=f'per_range/{k}/distributions.json'
    raw=(ROOT/'data/m2'/name).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED[name]:raise ValueError('M2 distributions changed after validation')
    RD[k]=strict_json(raw.decode())


def elements():
    rows=[]
    for kind in KINDS:
        rows.append({'Kind':kind,'Stored unique rows':S['elements_by_kind'][kind],'Papers có kind':S['papers_with_kind'][kind],
                     **{k:v for k,v in distrow(kind,D[f'elements_{kind}_per_processed_paper']).items() if k!='Metric'}})
    table('M2-C3','Element kinds và phân phối counts/paper',rows,'summary.elements_by_kind / papers_with_kind; distributions.elements_*_per_processed_paper. n=20.000 processed paper, gồm zero thật; mean/median/Q95 có đơn vị rows/paper.')
    fig,ax=plt.subplots();ax.barh(KINDS,[S['elements_by_kind'][k] for k in KINDS],color=COLORS[0]);ax.set_xlabel('Stored unique rows');ax.ticklabel_format(axis='x',style='plain')
    figure('M2-C3-F','Số element được lưu theo kind',fig,'Unique store qua các versions; không phải số occurrences. Figure gồm cả table/algorithm; không có evidence để tách table count.')


def hierarchy():
    rows=[]
    for k,a in R.items():
        h=a['structure']['hierarchy'];rows.append({'Range':ALIASES[k],'Edges':h['edges'],'Document roots':h['document_roots'],'Versions có edges':h['versions_with_edges'],
                'Root-only chưa gán version':h['root_only_versions_unattributed'],'Exact key set':a['evidence']['version_key_membership']})
    table('M2-C4','Cấu trúc hierarchy và giới hạn version keys',rows,'per_range.summary.structure.hierarchy; root document không là child edge, shared non-root qua versions hợp lệ. Structural verified khác semantic accuracy.')
    dist=D['hierarchy_depth_occurrences'];table('M2-C4-depth','Depth của occurrences trong version tree',[distrow('Depth (edges từ root)',dist)],'distributions.hierarchy_depth_occurrences; n=edges + versions_with_edges. Root depth=0; root-only không thuộc traversal cohort này.')
    fig,ax=plt.subplots();ecdf(ax,dist,'Depth (số cạnh từ root)')
    figure('M2-C4-F','Depth có trọng số theo occurrence',fig,f'n={dist["n"]:,} node occurrences; không bung histogram, không gọi đây là phân phối unique elements.')


def dedup():
    rows=[]
    for label,a in [('Tổng',S),*[(ALIASES[k],a) for k,a in R.items()]]:
        c=a['coverage']['counters'];rows.append({'Range':label,'Before occurrences':c['elements_before'],'After unique rows':c['elements_after'],
              'Removed':c['elements_before']-c['elements_after'],'Savings (%)':a['dedup']['element_savings_rate']*100})
    table('M2-C5','Element deduplication sau cleanup',rows,'summary/per_range.coverage.counters và dedup.element_savings_rate; total ratio = summed removed / summed before, không mean của bốn tỷ lệ.')
    fig,ax=plt.subplots();x=np.arange(4)
    ax.bar(x-.18,[a['coverage']['counters']['elements_before'] for a in R.values()],.36,label='Before occurrences',color=COLORS[1])
    ax.bar(x+.18,[a['coverage']['counters']['elements_after'] for a in R.values()],.36,label='After unique store',color=COLORS[0])
    ax.set_xticks(x,list(ALIASES.values()));ax.set_ylabel('Element counts');ax.legend();ax.ticklabel_format(axis='y',style='plain')
    figure('M2-C5-F','Before/after element dedup theo range',fig,'Before gồm roots + per-version edges; after là unique store. Không ghép hai histogram biên thành paired observations.')


def bibliography():
    table('M2-C6','BibTeX counters có scope khác nhau',[
      {'Range':label,**{key:a['coverage']['counters'][key] for key in ('bibtex_before','bibtex_after','bibtex_duplicates','bibtex_unexportable','bibtex_unresolved')}}
      for label,a in [('Tổng',S),*[(ALIASES[k],a) for k,a in R.items()]]],
      'summary/per_range.coverage.counters; before=occurrences, after=merged exportable records, duplicates=merged members minus groups. Unresolved có thể overlap unexportable.')
    table('M2-C6-distribution','BibTeX entries mỗi processed paper',[distrow('Entries/paper',D['bibtex_per_processed_paper'])],
          'distributions.bibtex_per_processed_paper; n=20.000 processed papers, zero được giữ. Không phải distribution references/version của M1.')
    fig,ax=plt.subplots();ecdf(ax,D['bibtex_per_processed_paper'],'Exported BibTeX entries / processed paper');ax.set_xscale('symlog',linthresh=1)
    figure('M2-C6-F','BibTeX entries/paper — zero và đuôi dài',fig,'Weighted ECDF exact; trục x symlog, tuyến tính đến 1. Mean có mẫu số toàn bộ processed papers, không chỉ paper có bibliography.')


def fields():
    n=S['rows']['bibtex'];f=S['bibliography_fields_present']
    table('M2-C7','Field availability trên toàn bộ BibTeX rows',[{'Field':k,'Present count':v,'Exported denominator':n,'Presence (%)':v/n*100} for k,v in f.items()],
          'summary.bibliography_fields_present / rows.bibtex. Nonblank/non-null proxy; year plausible 1000–2100, invalid giữ riêng, plausible+invalid=nonmissing.')
    table('M2-C7-types','Entry types đã xuất',[{'Type':k,'Count':v,'n exported':n,'Share (%)':100*v/n} for k,v in S['entry_types'].items()],
          'summary.entry_types; other_or_missing là nhóm taxonomy, không phát raw type strings.')
    labels=['title','authors','year_nonmissing','journal','doi','url'];fig,ax=plt.subplots()
    ax.barh(labels,[100*f[k]/n for k in labels],color=COLORS[0]);ax.set_xlim(0,100);ax.set_xlabel('% exported BibTeX rows')
    figure('M2-C7-F','Mức hiện diện metadata bibliography',fig,f'n={n:,} exported entries. Thiếu title/DOI không tự chứng minh metadata sai; presence không phải semantic correctness.')


def diagnostics():
    table('M2-C8','Citation và conflict diagnostics',[
      {'Range':label,**{k:a['coverage']['counters'][k] for k in ('citations_unresolved','bibtex_conflicts','bibtex_conflict_fields')},
       'Semantic accuracy':None,'Parser QC':None} for label,a in [('Tổng',S),*[(ALIASES[k],a) for k,a in R.items()]]],
       'coverage.counters; citations_unresolved = distinct missing keys summed per publication, conflicts = records, conflict_fields = fields. Không có tổng citation occurrences nên không suy tỷ lệ accuracy.')


def performance():
    table('M2-C9','Invocation timing và process peak RSS',[
      {'Range':ALIASES[k],'Invocation elapsed s':a['performance']['elapsed_seconds'],'Invocation average s/publication':a['performance']['average_seconds_per_publication'],
       'Process peak GiB':gib(a['performance']['peak_rss_bytes']),'Coverage timing n':RD[k]['paper_seconds']['n'],
       'Mean RSS':a['performance']['average_rss_bytes']} for k,a in R.items()],
       'per_range.summary.performance và distributions.paper_seconds. 1 GiB=2^30 bytes; historical invocation có resume, per-paper time có thể reused shard seconds.')
    table('M2-C9-cohort','Per-paper seconds distribution',[distrow('Coverage record seconds/paper',D['paper_seconds'])],
          'distributions.paper_seconds; scope coverage_record_may_reuse_shard_time, không cộng với invocation elapsed và không gọi complete end-to-end latency.')
    fig,ax=plt.subplots();ecdf(ax,D['paper_seconds'],'Coverage record seconds / processed paper')
    figure('M2-C9-time','Phân phối thời gian trong coverage records',fig,f'n={D["paper_seconds"]["n"]:,}; exact weighted ECDF. Invocation sum và sum per-paper seconds có scope khác nhau.')
    fig,ax=plt.subplots();ax.bar(list(ALIASES.values()),[gib(a['performance']['peak_rss_bytes']) for a in R.values()],color=COLORS[0]);ax.set_ylabel('Observed process peak RSS (GiB)')
    figure('M2-C9-rss','Peak RSS quan sát theo range',fig,'summary observed peak = max của bốn peak; không cộng thành RAM đồng thời toàn hệ thống, average RSS chưa đo.')


def evidence():
    table('M2-C10','Storage: present core và declared outputs',[
      {'Range':ALIASES[k],'Present core MB':mb(a['storage']['present_core_bytes']),'Declared output MB':mb(a['storage']['declared_output_bytes']),
       'Declared parts MB':mb(a['storage']['declared_parts_bytes']),'Audit state':a['evidence']['audit'],
       'Audit stat MB':mb(a['storage']['present_bytes']['bibtex_audit.json']),'Measured parts MB':a['storage']['measured_parts_bytes']}
      for k,a in R.items()], 'per_range.summary.storage; present core chỉ ba Parquet + coverage.csv. 1 MB=10^6 bytes. Audit chỉ stat, declared sizes không phải before/after hay peak disk.')
    table('M2-C10-gaps','Lineage và bằng chứng chưa có',[
      {'Evidence':'M2 core / downstream member inputs','Status':P['downstream_lineage']['status'],'Scope':'Exact three tables + manifest SHA256; release '+P['downstream_lineage']['release']},
      {'Evidence':'Historical version-key membership','Status':S['evidence']['version_key_membership'],'Scope':'Không có exact observed key set'},
      {'Evidence':'E2/E3 run receipts','Status':P['downstream_lineage']['e2_e3_run_receipts'],'Scope':'Input binding không chứng minh training/evaluation run'},
      {'Evidence':'M2 semantic QC / audit-specific metrics','Status':None,'Scope':'Không dùng E1 matching cases làm parser QC'},
      {'Evidence':'Full end-to-end seconds','Status':S['performance']['complete_end_to_end_seconds'],'Scope':'Invocation sum có thể thiếu lịch sử resume'},
      {'Evidence':'Mean RSS / final full tree / disk peak','Status':None,'Scope':'Không suy từ peak process hay present core bytes'},
      {'Evidence':'M1 cohort recovery attribution','Status':P['m1_cohort_comparison']['status'],'Scope':'Không có paired version evidence'}],
      'summary.evidence/performance/storage và provenance.downstream_lineage/m1_cohort_comparison. Null khác zero; hai audit not_present và hai not_checked đều không có audit metrics.')
    display(HTML('<p>M2_EXECUTION_VERIFIED:'+uuid.uuid4().hex+'</p>'))
