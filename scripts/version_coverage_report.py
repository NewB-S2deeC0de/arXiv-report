"""Bounded compile-time presentation and exact-byte static lookup packaging."""
from collections import Counter
import hashlib
import html
import os
from pathlib import Path
import shutil
from IPython.display import HTML,display
from m2_report import table
from validate_version_coverage import validate,PROJECTION_SHA,ROOT


def render():
    data=validate()
    if data is None:
        table('VC-STATUS','Coverage lookup',[{'Trạng thái':'Chưa phát hành projection'}],'Không có public artifact.');return
    release=data['release'];rows=data['rows'];public=release['release_status']=='public_release_authorized';base=os.environ.get('BASE_URL','/arXiv-report').rstrip('/')
    label='Projection tối giản đã được operator cho phép phát hành.' if public else 'Ứng viên local — chưa được phép phát hành/push public.'
    display(HTML('<section id="VC-STATUS"><p>'+label+'</p><p><a id="coverage-lookup-link" href="'+html.escape(base+'/assets/coverage_lookup.html')+'">Mở bảng tra cứu: tìm ID, lọc range và phân trang</a></p><p><a id="coverage-download-link" href="'+html.escape(base+'/assets/coverage_by_publication.csv')+'" download="coverage_by_publication.csv">Tải đầy đủ CSV 20.000 publication</a></p><p>SHA-256: <code>'+PROJECTION_SHA+'</code></p></section>'))
    by_range=Counter(r['range_key'] for r in rows)
    table('VC-RANGES','Phủ đủ bốn range',[
        {'Range':key,'Publications':n,'Observed versions':sum(int(r['versions_total']) for r in rows if r['range_key']==key),'Parsed versions':sum(int(r['versions_parsed']) for r in rows if r['range_key']==key)} for key,n in sorted(by_range.items())
    ],'Count theo exact projection đã pin SHA, không sinh ID/count từ marginal histograms. Lookup chỉ render 50 dòng/trang.')
    table('VC-SEMANTICS','Ý nghĩa counter',[
        {'Counter':'versions_total / versions_parsed','Ý nghĩa':'Observed denominator / finalized parsed tree theo frozen policy, không semantic accuracy'},
        {'Counter':'empty / partial / pending / failed / missing','Ý nghĩa':'Các trạng thái riêng, không gộp missing với empty hoặc thay bằng 0'},
        {'Counter':'gather_failed','Ý nghĩa':'Subset của failed, không cộng thêm vào total'},
        {'Counter':'Parsed fraction','Ý nghĩa':'parsed/total khi total > 0, N/A khi total = 0'},
    ],'Projection chỉ count-level version coverage; không chứa exact historical version keys.')


def package_static_site(destination=None):
    data=validate()
    if data is None:return
    assets=Path(destination or ROOT/'_build/html/assets');assets.mkdir(parents=True,exist_ok=True)
    target=assets/'coverage_by_publication.csv';shutil.copyfile(data['csv_path'],target)
    if hashlib.sha256(target.read_bytes()).hexdigest()!=PROJECTION_SHA:raise ValueError('Packaged coverage download SHA mismatch')
    status='Public release đã được operator cho phép.' if data['release']['release_status']=='public_release_authorized' else 'LOCAL RELEASE CANDIDATE — chưa được phép phát hành.'
    template=(ROOT/'scripts/coverage_lookup_template.html').read_text()
    (assets/'coverage_lookup.html').write_text(template.replace('__CSV_SHA256__',PROJECTION_SHA).replace('__RELEASE_STATUS__',status))


if __name__=='__main__':package_static_site()
