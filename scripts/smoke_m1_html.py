"""Check generated routes, execution receipts, tables, figures and local assets."""
from pathlib import Path
import json
import re
from urllib.parse import unquote, urlsplit
from html.parser import HTMLParser
from validate_m1_inputs import ROOT, require

out=ROOT/'_build/html'
require(out.is_dir(),'HTML output missing')
# Check actual HTML, not source strings in embedded page data.
class Page(HTMLParser):
    def __init__(self):super().__init__();self.tags=[];self.links=[];self.text=[]
    def handle_starttag(self,tag,attrs):
        self.tags.append(tag)
        for k,v in attrs:
            if k in ('href','src') and v:self.links.append(v)
    def handle_data(self,data):self.text.append(data)

pages={}
for name in ['index','overview','methodology','results','performance','limitations','reproducibility']:
    p=out/'index.html' if name=='index' else out/name/'index.html';require(p.exists(),'Missing route '+name);parser=Page();parser.feed(p.read_text());pages[name]=parser
for name,ids,nfig in [('results',range(1,6),3),('performance',range(6,10),3)]:
    raw=(out/(name+'.json')).read_text()
    require('Traceback' not in raw,'Traceback in page data')
    for i in ids:require('C'+str(i) in raw,'Missing chart ID')
    require('M1_EXECUTION_VERIFIED' in raw if name=='performance' else True,'Missing receipt')
# Verify executed notebook outputs, not merely source code labels.
notebooks=[json.loads(p.read_text()) for p in (ROOT/'_build/execute').glob('*.ipynb')]
outputs=[o for book in notebooks for c in book['cells'] if c['cell_type']=='code' for o in c['outputs']]
require(not any(o['output_type']=='error' for o in outputs),'Kernel error')
rich=[o['data'] for o in outputs if 'data' in o]
require(sum('image/png' in d for d in rich)>=6,'Missing generated figures')
html=' '.join(d['text/html'] for d in rich if 'text/html' in d)
require(html.count('<table')>=8,'Missing generated tables')
for i in range(1,10):require('C'+str(i) in html,'Missing output ID')
for parser in pages.values():
    for link in parser.links:
        u=urlsplit(link)
        if u.scheme or u.netloc or not u.path:continue
        path=unquote(u.path)
        if path.startswith('/arXiv-report/'):path=path[len('/arXiv-report/'):]
        elif path.startswith('/'):raise ValueError('Asset escaped base path: '+path)
        target=out/path
        require(target.exists() or target.with_suffix('.html').exists() or (target/'index.html').exists(),'Missing local asset '+path)
require((out/'overview-1/index.html').exists(),'M2 route missing')
print('PASS: HTML execution, C1–C9, figures/tables, navigation and base-path assets')
