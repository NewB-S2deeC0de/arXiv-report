"""Static route and exact downloadable artifact contract."""
import hashlib
from validate_version_coverage import ROOT,PROJECTION_SHA,validate
from validate_m1_inputs import require

def check():
    if validate() is None:return
    root=ROOT/'_build/html';page=root/'m2-version-coverage/index.html'
    require(page.is_file(),'Missing coverage book route')
    text=page.read_text()
    for identifier in ('VC-STATUS','VC-RANGES','VC-SEMANTICS','coverage-lookup-link','coverage-download-link'):
        require(identifier in text,'Missing coverage output '+identifier)
    lookup=root/'assets/coverage_lookup.html';download=root/'assets/coverage_by_publication.csv'
    require(lookup.is_file() and download.is_file(),'Missing coverage lookup/download')
    require(hashlib.sha256(download.read_bytes()).hexdigest()==PROJECTION_SHA,'Broken coverage download SHA')
    require('__CSV_SHA256__' not in lookup.read_text(),'Unresolved coverage template')
    print('PASS coverage book route, lookup and exact download SHA')
if __name__=='__main__':check()
