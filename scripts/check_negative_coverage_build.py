"""A corrupted aggregate must fail prebuild and direct notebook execution."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
from validate_m1_inputs import ROOT,require

with tempfile.TemporaryDirectory(prefix='final-negative-') as tmp:
    dest=Path(tmp)
    for name in ('m1','m2','scripts','tests','data','docs'):shutil.copytree(ROOT/name,dest/name,ignore=shutil.ignore_patterns('__pycache__'))
    for name in ('myst.yml','index.md'):shutil.copyfile(ROOT/name,dest/name)
    (dest/'node_modules').symlink_to(ROOT/'node_modules',target_is_directory=True)
    p=dest/'data/m2-version-coverage/coverage_by_publication.csv';p.write_bytes(p.read_bytes()+b' ')
    gate=subprocess.run([sys.executable,str(dest/'scripts/build_report.py')],capture_output=True,text=True)
    require(gate.returncode!=0 and 'Independent projection hash mismatch' in gate.stdout+gate.stderr,'Prebuild accepted corrupt coverage projection or failed for another reason')
    env=dict(os.environ,MPLBACKEND='Agg')
    env['PATH']=str(ROOT/'node_modules/node/bin')+os.pathsep+env['PATH']
    result=subprocess.run([str(ROOT/'node_modules/.bin/jupyter-book'),'build','--html','--execute','--strict'],cwd=dest,env=env,capture_output=True,text=True)
    require(result.returncode!=0 and 'Independent projection hash mismatch' in result.stdout+result.stderr,'Direct kernel build accepted corrupt coverage projection')
    print('PASS coverage projection: corrupted bytes rejected by prebuild and direct kernel build')
