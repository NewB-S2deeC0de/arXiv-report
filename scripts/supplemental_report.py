"""Build-time supplemental presentation; validated aggregate evidence only."""
import uuid
from IPython.display import HTML,display
from m2_report import table,figure,plt
from validate_supplemental_inputs import validate,RANGES


def render():
    docs=validate();display(HTML('<span id="supplemental-execution-'+uuid.uuid4().hex+'"></span>'))
    if docs is None:
        table('SUP-STATUS','Trạng thái supplemental',[
            {'Evidence':'Handoff 14 file','Trạng thái':'Chưa nhận hash độc lập và handoff đã review'},
            {'Evidence':'Projection 20.000 publication','Trạng thái':'Chưa phát hành; cần review artifact riêng'},
            {'Evidence':'Benchmark CPU cohort nhỏ','Trạng thái':'Chưa có kết quả được xác minh'},
            {'Evidence':'Storage đầy đủ / RAM trung bình M2','Trạng thái':'Chưa đủ bằng chứng; không thay bằng 0'},
        ],'Chỉ frozen M1/M2 đang được sử dụng; chưa nhận supplemental production.');return
    c=docs['m2_coverage.json'];st=docs['storage.json'];m1=docs['m1_telemetry.json']
    table('SUP-STATUS','Trạng thái supplemental',[
        {'Evidence':'Coverage','Trạng thái':'Verified frozen; 20.000 publication'},
        {'Evidence':'Storage','Trạng thái':st['state']},
        {'Evidence':'Runtime','Trạng thái':docs['provenance.json']['code']['commit']},
        {'Evidence':'Benchmark CPU / keyed projection','Trạng thái':'Xem nghiệm thu CPU riêng; trạng thái release và download ở trang Version coverage theo publication'},
    ],'data/supplemental-receipt.json; 14 SHA-256 đối chiếu độc lập tại build time.')
    table('SUP-COVERAGE','Coverage theo cặp publication',[{'Metric':k,'Giá trị':v} for k,v in c['categories'].items()]+[
        {'Metric':'Macro parsed fraction (denominator > 0)','Giá trị':c['macro_parsed_fraction']['value'] if c['macro_parsed_fraction'] else None},
        {'Metric':'Micro parsed fraction','Giá trị':c['micro_parsed_fraction']['value'] if c['micro_parsed_fraction'] else None},
    ],'Cặp observed/parsed từ coverage frozen đã verify, không ghép marginal histograms. Parsed không chứng minh semantic accuracy.')
    fig,ax=plt.subplots();points=c['joint_histogram']
    dots=ax.scatter([p[0] for p in points],[p[1] for p in points],s=[12+8*p[2]**.5 for p in points],c=[p[2] for p in points],cmap='viridis')
    ax.set(xlabel='Observed versions / publication',ylabel='Parsed versions / publication');fig.colorbar(dots,ax=ax,label='Publications')
    figure('SUP-COVERAGE-F','Phân phối joint observed/parsed',fig,'Kích thước và màu biểu diễn số publication; không phải semantic quality.')
    table('SUP-STORAGE','Storage canonical theo range',[
        {'Range':key,'State':st['per_range'].get(key,{}).get('canonical',{}).get('state','unavailable'),
         'Complete logical bytes':st['per_range'].get(key,{}).get('canonical',{}).get('complete_logical_bytes'),
         'Observed lower bound bytes':st['per_range'].get(key,{}).get('canonical',{}).get('observed_bytes_lower_bound')} for key in RANGES
    ],'Logical bytes theo regular path tại các khoảng thời gian tuần tự. Recovery và selected export không cộng vào canonical; không phải physical quota/historical peak.')
    table('SUP-STORAGE-CATEGORIES','Canonical categories (không cộng direct stat)',[
        {'Category':k,'Complete logical bytes':v['complete_logical_bytes'],'Observed lower bound bytes':v['observed_bytes_lower_bound']} for k,v in st['current_categories'].items()
    ],'Partial giữ complete bytes = null. Không suy ra phần trăm dung lượng đã scan từ lower bounds.')
    direct=[]
    for key,part in st['per_range'].items():
        for name,status in part['canonical'].get('direct_parsed_status',{}).items():
            valid=name!='_parts' and status.get('state')=='complete' and status.get('evidence')=='verified_current_metadata' and status.get('scope')=='direct_entry_stat_only' and type(status.get('logical_bytes')) is int
            direct.append({'Range':key,'Entry':name,'State':status['state'],'Logical bytes (regular file)':status['logical_bytes'] if valid else None})
    table('SUP-DIRECT','Direct parsed entry stat riêng',direct,'Metadata stat, không verify nội dung; không cộng với lower bound. _parts là directory. Group direct-parsed total vẫn null khi partial.')
    table('SUP-M1','M1 baseline và giới hạn telemetry',[
        {'Metric':k,'Frozen baseline':m1['baseline'].get(k),'Supplemental candidate':(m1.get('candidate_group') or {}).get(k)} for k in ('active_wall_seconds','rss_time_weighted_mean_bytes','rss_peak_bytes','mean_active_seconds_per_assigned_paper')
    ],'Candidates chỉ scope session quan sát được, không sửa conclusion frozen hoặc điền API wait/effective crawler time. Aggregator seconds không phải benchmark crawler/parser.')
