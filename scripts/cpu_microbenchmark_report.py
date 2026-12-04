"""Compile-time aggregate presentation, separate from frozen historical metrics."""
import uuid
from IPython.display import HTML,display
from m2_report import table,figure,plt
from validate_final_review import validate


def render():
    docs=validate();display(HTML('<span id="cpu-review-execution-'+uuid.uuid4().hex+'"></span>'))
    if docs is None:
        table('CPU-C1','Trạng thái nghiệm thu',[{'Evidence':'CPU microbenchmark','Trạng thái':'Chưa tiếp nhận aggregate đã review'}],'Không chạy pipeline tại build.');return
    data=docs['cpu-microbenchmark/summary.json'];failed,ok=data['attempts'];proof=docs['cpu-microbenchmark/provenance.json']
    table('CPU-C1','Hai lần thử, không gộp mẫu số',[
        {'Lần thử':'20 publications','Selected':failed['selected_publications'],'Observed versions (frozen)':failed['selected_observed_versions'],'Kết quả':'Staging timeout; parser chưa có coverage','Wall (s)':failed['wall_seconds'],'Coverage rows':failed['coverage_rows']},
        {'Lần thử':'4 publications','Selected':ok['selected_publications'],'Observed versions (frozen)':ok['selected_observed_versions'],'Kết quả':'Hoàn thành cohort; returncode=0','Wall (s)':ok['wall_seconds'],'Coverage rows':ok['coverage_rows']},
    ],'Aggregate từ archive private đã đối chiếu độc lập; 20 bài không phải một benchmark parser thành công. Không dùng hai lần thử để suy scaling.')
    table('CPU-C2','Thời gian của riêng cohort bốn bài',[
        {'Metric':'Wrapper wall, staging + parser + monitor','Giá trị':ok['wall_seconds'],'Đơn vị':'s'},
        {'Metric':'Drive → local SSD staging','Giá trị':ok['staging_seconds'],'Đơn vị':'s'},
        {'Metric':'Staging / wrapper wall','Giá trị':100*ok['staging_wall_fraction'],'Đơn vị':'%'},
        {'Metric':'Parser invocation elapsed (manifest)','Giá trị':ok['parser_invocation_seconds'],'Đơn vị':'s'},
        {'Metric':'Mean invocation elapsed / 4 publications','Giá trị':ok['parser_invocation_seconds']/4,'Đơn vị':'s/publication'},
        {'Metric':'Tổng per-paper coverage seconds','Giá trị':ok['paper_seconds_sum'],'Đơn vị':'s'},
        {'Metric':'Mean per-paper processing seconds, n=4','Giá trị':ok['paper_seconds_mean'],'Đơn vị':'s/publication'},
        {'Metric':'Sampler overhead (nằm trong wrapper wall)','Giá trị':ok['sampler_overhead_seconds'],'Đơn vị':'s'},
    ],'Chỉ bốn bài một version. Manifest invocation và coverage seconds có scope khác wrapper; không cộng chúng với phần còn lại của wall lần nữa. Không chia runtime lịch sử để thay số đo này.')
    fig,ax=plt.subplots(figsize=(8,3))
    ax.barh(['4-publication wrapper'],[ok['staging_seconds']],label='Drive staging')
    ax.barh(['4-publication wrapper'],[ok['wall_seconds']-ok['staging_seconds']],left=[ok['staging_seconds']],label='Remaining wrapper wall')
    ax.set_xlabel('Seconds');ax.legend(loc='upper center',bbox_to_anchor=(.5,-.22),ncol=2)
    figure('CPU-WALL-F','Wall time của cohort bốn bài',fig,'Staging chiếm khoảng 92,38%; remaining wall gồm parser/startup/monitor/teardown, không phải một phép đo parser-only mới.')
    table('CPU-C3','RAM và storage có scope riêng',[
        {'Metric':'Sampled concurrent process-tree RSS peak','Bytes':ok['rss_sampled_peak_bytes']},
        {'Metric':'Time-weighted RSS mean trên live sampled intervals','Bytes':ok['rss_time_weighted_mean_bytes']},
        {'Metric':'Manifest parent-process peak RSS (scope khác)','Bytes':ok['parser_parent_peak_rss_bytes']},
        {'Metric':'Sampled local scratch peak','Bytes':ok['scratch_sampled_peak_bytes']},
        {'Metric':'Final owned output tree, gồm parts/audit/metadata','Bytes':ok['final_output_logical_bytes']},
        {'Metric':'Ba standardized Parquet files của sample','Bytes':ok['core_parquet_bytes']},
        {'Metric':'Staged input của sample','Bytes':ok['staged_input_bytes']},
    ],'RSS cadence 0,5 s; có thể bỏ lỡ spike và double-count shared pages. Parent peak khác sampled tree peak; không cộng hai giá trị. Disk là logical bytes của sample, không full corpus/physical quota.')
    fig,ax=plt.subplots(figsize=(8,4));ax.bar(['Sampled tree peak','Sampled tree mean','Manifest parent peak'],[ok[k]/2**20 for k in ('rss_sampled_peak_bytes','rss_time_weighted_mean_bytes','parser_parent_peak_rss_bytes')],color=['#0072B2','#56B4E9','#E69F00'])
    ax.set_ylabel('MiB');figure('CPU-RSS-F','Các số đo RSS của cohort',fig,'Ba scope quan sát khác nhau; sampling không bảo đảm bắt đúng peak, không phải RAM toàn máy.')
    table('CPU-C4','Nghiệm thu và giới hạn',[
        {'Kiểm tra':'Staged file hashes / manifest output hashes','Kết quả':str(proof['verification']['staged_files_rehashed'])+' / '+str(proof['verification']['manifest_outputs_rehashed'])},
        {'Kiểm tra':'Coverage / parsed versions','Kết quả':'4/4 publications; 4/4 versions'},
        {'Kiểm tra':'Resource samples / unstable disk samples','Kết quả':str(ok['sample_count'])+' / '+str(ok['unstable_disk_samples'])},
        {'Kiểm tra':'Parquet rows elements / hierarchy / bibtex','Kết quả':' / '.join(str(ok['parquet_rows'][k]) for k in ('elements','hierarchy','bibtex'))},
        {'Kiểm tra':'Manifest validation errors / diagnostic warnings','Kết quả':'0 / '+str(ok['manifest_validation_warnings'])},
        {'Kiểm tra':'CPU testbed','Kết quả':'Operator-confirmed Colab CPU-only; '+str(data['environment']['logical_cpus'])+' logical CPUs; '+data['environment']['cpu']},
        {'Kiểm tra':'Tính đại diện / cross-version dedup','Kết quả':'Không chứng minh: chỉ bốn bài một version'},
    ],'Warnings là các diagnostic occurrences, không phải số bài lỗi. Validation cấu trúc không chứng minh semantic accuracy. Full archive chỉ được kiểm tra trong workspace private; public CI xác minh aggregate receipt và consistency.')
    pr=docs['projection-review.json']
    from validate_version_coverage import validate as validate_release
    release=validate_release()
    released=release is not None and release['release']['release_status']=='public_release_authorized'
    release_text='Được phép phát hành; xem trang Version coverage theo publication và CSV download' if released else 'Chưa phát hành theo yêu cầu; không có public download'
    table('FINAL-PROJECTION','Projection theo ID: đã nghiệm thu private',[
        {'Metric':'Publication IDs duy nhất / đủ assigned cohort','Giá trị':pr['rows']},
        {'Metric':'So sánh counter theo đúng ID với source CSV và sealed audit','Giá trị':pr['per_id_counter_comparisons']},
        {'Metric':'Công bố CSV theo ID','Giá trị':release_text},
    ],'SHA projection '+pr['projection_sha256']+'. Row-level verification bổ sung cho aggregate checks; không coi việc khớp aggregate tự nó phát hiện được hoán vị ID.')
