"""Adversarial build in disposable copies; originals and expectations stay unchanged."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys
import tempfile
from validate_m1_inputs import ROOT, require

for mode in ('missing','corrupt'):
    with tempfile.TemporaryDirectory(prefix='m2-negative-') as tmp:
        dest=Path(tmp)
        for name in ('m1','m2','scripts','tests','data','docs'):shutil.copytree(ROOT/name,dest/name,ignore=shutil.ignore_patterns('__pycache__'))
        for name in ('myst.yml','index.md'):shutil.copyfile(ROOT/name,dest/name)
        (dest/'node_modules').symlink_to(ROOT/'node_modules',target_is_directory=True)
        p=dest/'data/m2/summary.json'
        if mode=='missing':p.unlink()
        else:p.write_bytes(p.read_bytes()+b' ')
        gate=subprocess.run([sys.executable,str(dest/'scripts/build_report.py')],capture_output=True,text=True)
        require(gate.returncode!=0,'Prebuild gate accepted broken input')
        # Also bypass only the prebuild wrapper to test kernel-time validation.
        env=dict(os.environ,MPLBACKEND='Agg')
        env['PATH']=str(ROOT/'node_modules/node/bin')+os.pathsep+env['PATH']
        result=subprocess.run([str(ROOT/'node_modules/.bin/jupyter-book'),'build','--html','--execute','--strict'],cwd=dest,env=env,capture_output=True,text=True)
        require(result.returncode!=0,'Direct execution build accepted broken input')
        require('ValueError' in result.stdout+result.stderr,'Kernel failure not evidenced')
        print(f'PASS M2: {mode}: prebuild and direct kernel build both rejected (exit {gate.returncode}/{result.returncode})')
