"""Fresh execution and evidence-state checks for the supplemental page."""
import json
import re
from validate_supplemental_inputs import ROOT,validate,need
candidates=[p for p in (ROOT/'_build/execute').glob('*.ipynb') if re.search(r'supplemental-execution-[0-9a-f]{32}',p.read_text())]
need(len(candidates)==1,'One executed supplemental page required');book=json.loads(candidates[0].read_text())
need(not any(o.get('output_type')=='error' for c in book['cells'] for o in c.get('outputs',[])),'Supplemental execution error')
text=json.dumps(book,ensure_ascii=False);need(len(re.findall(r'supplemental-execution-[0-9a-f]{32}',text))==1,'Fresh supplemental sentinel');need('SUP-STATUS' in text,'Supplemental status')
if validate() is None:need('Chưa nhận hash độc lập' in text and 'SUP-COVERAGE-F' not in text,'Pending promoted to complete')
else:need('SUP-COVERAGE-F' in text and 'SUP-DIRECT' in text,'Supplemental figure/tables')
need((ROOT/'_build/html/supplemental-evidence/index.html').is_file(),'Supplemental route');print('PASS supplemental execution and evidence state')
