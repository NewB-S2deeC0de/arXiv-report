"""Fresh CPU page output contract; old frozen output contracts stay unchanged."""
import json
import re
from validate_final_review import ROOT,validate,need
candidates=[p for p in (ROOT/'_build/execute').glob('*.ipynb') if re.search(r'cpu-review-execution-[0-9a-f]{32}',p.read_text())]
need(len(candidates)==1,'One executed CPU review page required');book=json.loads(candidates[0].read_text());text=json.dumps(book,ensure_ascii=False)
need(not any(o.get('output_type')=='error' for c in book['cells'] for o in c.get('outputs',[])),'CPU page execution error')
need(len(re.findall(r'cpu-review-execution-[0-9a-f]{32}',text))==1,'Fresh CPU sentinel')
if validate():
    for label in ['CPU-C1','CPU-C2','CPU-C3','CPU-C4','FINAL-PROJECTION','CPU-WALL-F','CPU-RSS-F']:need(label in text,'Missing final output '+label)
for route in ('cpu-microbenchmark','requirements-audit'):need((ROOT/'_build/html'/route/'index.html').is_file(),'Missing final route '+route)
print('PASS final review executed page, aggregate outputs, fresh sentinel and requirement-audit route')
