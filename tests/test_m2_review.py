"""Regression gates for review P1-01 and P3-01."""
from pathlib import Path
import sys
import pytest
import yaml
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from m2_output_contract import PAGES, verify_page


def test_workflow_fetches_immutable_baseline_before_tests():
    root=Path(__file__).resolve().parents[1]
    steps=yaml.safe_load((root/'.github/workflows/deploy.yml').read_text())['jobs']['build']['steps']
    checkout=next(s for s in steps if s.get('uses','').startswith('actions/checkout@'))
    assert checkout['with']['fetch-depth']==0
    diagnostic=next(i for i,s in enumerate(steps) if "3b90e039389e043029ea5ea155f585d3b1c481f6^{commit}" in s.get('run',''))
    tests=next(i for i,s in enumerate(steps) if 'pytest' in s.get('run',''))
    assert diagnostic<tests


@pytest.mark.parametrize('route',PAGES)
def test_exact_outputs_pass(route):
    page=PAGES[route]
    verify_page(route,list(page['tables']),[{'alt':f'{name} — measured chart','ok':True} for name in page['figures']])


@pytest.mark.parametrize('failure',['unrelated_image','removed_image','duplicate_image','not_loaded','removed_secondary_table'])
def test_specific_output_loss_is_rejected(failure):
    page=PAGES['m2-results'];tables=list(page['tables'])
    images=[{'alt':f'{name} — measured chart','ok':True} for name in page['figures']]
    if failure=='unrelated_image':images[0]={'alt':'Unrelated site logo','ok':True}
    if failure=='removed_image':images.pop()
    if failure=='duplicate_image':images[-1]=images[0]
    if failure=='not_loaded':images[0]['ok']=False
    if failure=='removed_secondary_table':tables.remove('M2-C1-status')
    with pytest.raises(ValueError):verify_page('m2-results',tables,images)


def test_m2_image_alt_is_in_plain_mime_for_myst(monkeypatch):
    import m2_report as report
    captured=[]
    monkeypatch.setattr(report,'display',lambda value,**kwargs:captured.append((value,kwargs)))
    fig,ax=report.plt.subplots();ax.plot([0,1],[0,1])
    report.figure('M2-test-F','Synthetic chart',fig,'Synthetic cohort only.')
    data,options=captured[0]
    assert data['text/plain'].startswith('M2-test-F — Synthetic chart')
    assert options['raw'] is True and data['image/png']
    assert options['metadata']['image/png']['alt']==data['text/plain']
