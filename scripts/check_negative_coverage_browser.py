"""The client must reject missing or tampered downloads without showing any row."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import os
import shutil
import tempfile
import threading
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from validate_version_coverage import ROOT,PROJECTION_SHA
from validate_m1_inputs import require

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

with tempfile.TemporaryDirectory(prefix='coverage-browser-negative-') as directory:
    root=Path(directory)
    template=(ROOT/'scripts/coverage_lookup_template.html').read_text().replace('__CSV_SHA256__',PROJECTION_SHA).replace('__RELEASE_STATUS__','Synthetic negative test')
    for case in ('missing','tampered'):
        folder=root/case;folder.mkdir();(folder/'index.html').write_text(template)
        if case=='tampered':(folder/'coverage_by_publication.csv').write_text('wrong,bytes\n')
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=directory))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    options=webdriver.ChromeOptions();options.binary_location=os.environ.get('CHROME_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
    for arg in ('--headless','--no-sandbox','--disable-dev-shm-usage'):options.add_argument(arg)
    driver=webdriver.Chrome(service=Service(os.environ.get('CHROMEDRIVER_PATH') or shutil.which('chromedriver')),options=options)
    try:
        for case in ('missing','tampered'):
            driver.get(f'http://127.0.0.1:{server.server_port}/{case}/')
            WebDriverWait(driver,15).until(lambda d:d.execute_script("return document.documentElement.dataset.error==='true'"))
            require(not driver.find_elements('css selector','#coverage-body tr'),'Client showed unverified data')
            expected='HTTP 404' if case=='missing' else 'SHA-256 mismatch'
            require(expected in driver.find_element('id','lookup-status').text,'Wrong client download error')
            print('PASS fail-closed lookup: '+case+' CSV download')
    finally:driver.quit();server.shutdown()
