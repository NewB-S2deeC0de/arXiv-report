"""Hydrated DOM + production base path in headless Chromium, desktop and mobile."""
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import os
import shutil
import tempfile
import threading
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from validate_m1_inputs import ROOT, require

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

with tempfile.TemporaryDirectory(prefix='m1-browser-') as directory:
    (Path(directory)/'arXiv-report').symlink_to(ROOT/'_build/html',target_is_directory=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=directory))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    options=webdriver.ChromeOptions()
    options.binary_location=os.environ.get('CHROME_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
    for arg in ['--headless','--no-sandbox','--disable-dev-shm-usage']: options.add_argument(arg)
    options.set_capability('goog:loggingPrefs',{'browser':'ALL','performance':'ALL'})
    driver=webdriver.Chrome(service=Service(os.environ.get('CHROMEDRIVER_PATH') or shutil.which('chromedriver')),options=options)
    try:
        base=f'http://127.0.0.1:{server.server_port}/arXiv-report/'
        for width in [1440,390]:
            driver.set_window_size(width,1000)
            for route,ntables,nimages in [('results/',4,3),('performance/',4,3)]:
                driver.get(base+route)
                WebDriverWait(driver,30).until(lambda d:len(d.find_elements('css selector','table'))>=ntables)
                WebDriverWait(driver,30).until(lambda d:len(d.find_elements('css selector','img'))>=nimages)
                images=driver.execute_script('return [...document.querySelectorAll("img")].map(x=>({ok:x.complete&&x.naturalWidth>0,alt:x.alt}))')
                require(all(x['ok'] and x['alt'] for x in images),'Broken image or missing alt')
                require(driver.execute_script('return document.documentElement.scrollWidth<=window.innerWidth+1'),'Page-level horizontal overflow')
                require('Traceback' not in driver.find_element('tag name','body').text,'Traceback in DOM')
                driver.save_screenshot(f'/tmp/m1-{route.strip("/")}-{width}.png')
                print(f'PASS DOM: {route} width={width}, tables/images present, no page overflow')
        for route in ['','overview/','methodology/','limitations/','reproducibility/','overview-1/']:
            driver.get(base+route);WebDriverWait(driver,15).until(lambda d:len(d.find_elements('tag name','h1'))>0)
        errors=[e for e in driver.get_log('browser') if e['level']=='SEVERE']
        require(not errors,'Browser console errors: '+str(errors)[:500])
        print('PASS browser: index, M1/M2 navigation and base-path assets; no severe console errors')
    finally:driver.quit();server.shutdown()
