"""Clean, execute, inspect: warnings/errors and stale outputs cannot pass silently."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
from validate_m1_inputs import ROOT, validate
from validate_m2_inputs import validate as validate_m2

validate()
validate_m2()
from validate_supplemental_inputs import validate as validate_supplemental
validate_supplemental()
from validate_final_review import validate as validate_final
validate_final()
from validate_version_coverage import validate as validate_coverage
validate_coverage()
os.chdir(ROOT)
shutil.rmtree(ROOT/'_build',ignore_errors=True)
env=dict(os.environ,MPLBACKEND='Agg',BASE_URL=os.environ.get('BASE_URL','/arXiv-report'))
env['PATH']=str(ROOT/'node_modules/node/bin')+os.pathsep+str(ROOT/'node_modules/.bin')+os.pathsep+env['PATH']
command=[str(ROOT/'node_modules/.bin/jupyter-book'),'build','--html','--execute','--execute-parallel','1','--strict']
result=subprocess.run(command,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
print(re.sub(r'(?i)(token=)[^\s]+',r'\1[redacted]',result.stdout))
if result.returncode or re.search(r'Traceback|Error executing|execution failed',result.stdout,re.I):
    sys.exit(result.returncode or 1)
from version_coverage_report import package_static_site
package_static_site()
subprocess.run([sys.executable,str(ROOT/'scripts/smoke_m1_html.py')],check=True)

subprocess.run([sys.executable,str(ROOT/'scripts/smoke_m2_html.py')],check=True)

subprocess.run([sys.executable,str(ROOT/'scripts/smoke_supplemental_html.py')],check=True)

subprocess.run([sys.executable,str(ROOT/'scripts/smoke_final_review_html.py')],check=True)

subprocess.run([sys.executable,str(ROOT/'scripts/smoke_version_coverage_html.py')],check=True)
