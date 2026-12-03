"""Check chapter-specific execution outputs, sentinels and all stable routes."""
import json
import re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from validate_m2_inputs import ROOT,need
from m2_output_contract import PAGES, verify_page

OUT=ROOT/'_build/html'
ROUTES=('overview','methodology','results','performance','limitations','reproducibility','overview-1',
        'm2-methodology','m2-standardization','m2-results','m2-performance','m2-limitations','m2-reproducibility')
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('src','href') and v:self.links.append(v)
for route in ('',*ROUTES):
    page=OUT/route/'index.html';need(page.is_file(),'Missing route '+route)
    parser=Links();parser.feed(page.read_text())
    for link in parser.links:
        url=urlsplit(link)
        if url.scheme or url.netloc or not url.path:continue
        path=unquote(url.path)
        if path.startswith('/arXiv-report/'):path=path[len('/arXiv-report/'):]
        else:need(not path.startswith('/'),'M2 base path escape')
        target=OUT/path
        need(target.exists() or (target/'index.html').exists(),'M2 route/asset missing')
books=[json.loads(p.read_text()) for p in (ROOT/'_build/execute').glob('*.ipynb')]
for book in books:
    entries=[o for c in book['cells'] if c['cell_type']=='code' for o in c['outputs']]
    rendered=' '.join(o.get('data',{}).get('text/html','') for o in entries)
    if 'id="M2-C1"' in rendered or 'id="M2-C9"' in rendered:
        route='m2-results' if 'id="M2-C1"' in rendered else 'm2-performance'
        tables=re.findall(r'<section id="(M2-C[^"]+)"',rendered)
        images=[{'alt':o.get('metadata',{}).get('image/png',{}).get('alt',''),'ok':bool(o['data']['image/png'])} for o in entries if 'image/png' in o.get('data',{})]
        verify_page(route,tables,images)
        page=(OUT/(route+'.json')).read_text()
        for identifier in (*PAGES[route]['tables'],*PAGES[route]['figures']):need(identifier in page,'M2 specific output absent from target page')
outputs={}
for chapter in ('m1','m2'):
    selected=[]
    for b in books:
        rendered=' '.join(o.get('data',{}).get('text/html','') for c in b['cells'] if c['cell_type']=='code' for o in c['outputs'])
        pattern=r'id="M2-C[0-9]+' if chapter=='m2' else r'id="C[0-9]+'
        if re.search(pattern,rendered):selected.append(b)
    need(len(selected)==2,'Missing executable chapter pages '+chapter)
    rich=[o['data'] for b in selected for c in b['cells'] if c['cell_type']=='code' for o in c['outputs'] if 'data' in o]
    errors=[o for b in selected for c in b['cells'] if c['cell_type']=='code' for o in c['outputs'] if o['output_type']=='error']
    need(not errors,'Kernel errors '+chapter)
    html=' '.join(o['text/html'] for o in rich if 'text/html' in o)
    figures=sum('image/png' in o for o in rich)
    need(html.count('<table')==(8 if chapter=='m1' else 16),'Chapter table count '+chapter)
    need(figures==(6 if chapter=='m1' else 9),'Chapter figure count '+chapter)
    outputs[chapter]=html
for i in range(1,11):need(f'id="M2-C{i}"' in outputs['m2'],'Missing generated M2 table ID')
sentinels=re.findall(r'M2_EXECUTION_VERIFIED:[a-f0-9]{32}',outputs['m2'])
need(len(sentinels)==1,'Missing fresh M2 execution sentinel')
need(sentinels[0] in (OUT/'m2-performance.json').read_text(),'M2 executed output absent from page')
for route in ('m2-results','m2-performance'):
    need('Traceback' not in (OUT/(route+'.json')).read_text(),'Traceback in M2 page')
print('PASS: M1 exactly 8 tables/6 figures; M2 exactly 16 tables/9 figures, M2-C1–C10, fresh sentinel and 14 routes')
