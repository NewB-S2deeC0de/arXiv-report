"""Hydrated DOM + production base path in headless Chromium, desktop and mobile."""
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import json
import os
import shutil
import tempfile
import threading
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from validate_m1_inputs import ROOT, require
from m2_output_contract import PAGES, HEADINGS, matches_figures, verify_page
from validate_supplemental_inputs import validate as validate_supplemental

def images_state(driver):
    return driver.execute_script('return [...document.querySelectorAll("img")].map(x=>({ok:x.complete&&x.naturalWidth>0,alt:x.alt}))')


def route_errors(driver):
    errors=[e for e in driver.get_log('browser') if e['level']=='SEVERE']
    for entry in driver.get_log('performance'):
        message=json.loads(entry['message'])['message']
        if message['method']=='Network.responseReceived' and message['params']['response']['status']>=400:
            errors.append({'network_status':message['params']['response']['status'],'url':message['params']['response']['url']})
    require(not errors,'Browser/network errors: '+str(errors)[:500])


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
            for route,ntables,nimages in [('results/',4,3),('performance/',4,3),('m2-results/',12,7),('m2-performance/',4,2)]:
                driver.get(base+route)
                WebDriverWait(driver,30).until(lambda d:len(d.find_elements('css selector','table'))>=ntables)
                WebDriverWait(driver,30).until(lambda d:len(d.find_elements('css selector','img'))>=nimages)
                if route.startswith('m2-'):
                    name=route.strip('/')
                    WebDriverWait(driver,30).until(lambda d:matches_figures(name,images_state(d)))
                    tables=driver.execute_script("""return [...document.querySelectorAll('section[id^="M2-C"]')].filter(s=>s.querySelector('table')).map(s=>s.id)""")
                    verify_page(name,tables,images_state(driver))
                    require(driver.find_element('tag name','h1').text==HEADINGS[name],'Wrong M2 heading/route')
                    require(driver.execute_script('return [...document.querySelectorAll("table")].every(t=>{const p=t.parentElement;return p.scrollWidth<=p.clientWidth+1||getComputedStyle(p).overflowX==="auto"})'),'Missing horizontal table scroll container')
                WebDriverWait(driver,30).until(lambda d:all(x['ok'] for x in images_state(d)))
                images=images_state(driver)
                require(all(x['ok'] and x['alt'] for x in images),'Broken image or missing alt')
                require(driver.execute_script('return document.documentElement.scrollWidth<=window.innerWidth+1'),'Page-level horizontal overflow')
                require('Traceback' not in driver.find_element('tag name','body').text,'Traceback in DOM')
                route_errors(driver)
                driver.save_screenshot(f'/tmp/book-{route.strip("/")}-{width}.png')
                print(f'PASS DOM: {route} width={width}, tables/images present, no page overflow')
            driver.get(base+'supplemental-evidence/')
            WebDriverWait(driver,30).until(lambda d:d.find_elements('css selector','section[id="SUP-STATUS"] table'))
            require(driver.find_element('tag name','h1').text=='Supplemental evidence và trạng thái tiếp nhận','Supplemental heading')
            if validate_supplemental() is not None:
                expected={'SUP-STATUS','SUP-COVERAGE','SUP-STORAGE','SUP-STORAGE-CATEGORIES','SUP-DIRECT','SUP-M1'}
                tables=set(driver.execute_script("return [...document.querySelectorAll('section[id^=SUP-]')].filter(s=>s.querySelector('table')).map(s=>s.id)"))
                require(tables==expected,'Supplemental table contract')
                WebDriverWait(driver,30).until(lambda d:any(x['ok'] and x['alt'].startswith('SUP-COVERAGE-F — ') for x in images_state(d)))
                require('Chưa nhận hash độc lập' not in driver.find_element('tag name','body').text,'Accepted handoff shown as pending')
            require('Traceback' not in driver.find_element('tag name','body').text,'Supplemental traceback')
            require(driver.execute_script('return document.documentElement.scrollWidth<=window.innerWidth+1'),'Supplemental overflow')
            route_errors(driver)
            driver.save_screenshot(f'/tmp/book-supplemental-{width}.png')
            print(f'PASS DOM: supplemental-evidence width={width}')
            driver.get(base+'cpu-microbenchmark/')
            expected={'CPU-C1','CPU-C2','CPU-C3','CPU-C4','FINAL-PROJECTION'}
            WebDriverWait(driver,30).until(lambda d:len(d.find_elements('css selector','section[id^="CPU-C"] table'))==4)
            tables=set(driver.execute_script("return [...document.querySelectorAll('section')].filter(s=>s.querySelector('table')&&(s.id.startsWith('CPU-C')||s.id==='FINAL-PROJECTION')).map(s=>s.id)"))
            require(tables==expected,'CPU aggregate table contract')
            WebDriverWait(driver,30).until(lambda d:all(any(x['ok'] and x['alt'].startswith(k+' — ') for x in images_state(d)) for k in ('CPU-WALL-F','CPU-RSS-F')))
            require(driver.execute_script('return document.documentElement.scrollWidth<=window.innerWidth+1'),'CPU page overflow')
            require('92,38%' in driver.find_element('tag name','body').text,'Missing staging-dominated scope')
            route_errors(driver);driver.save_screenshot(f'/tmp/book-cpu-microbenchmark-{width}.png')
            from validate_version_coverage import validate as validate_coverage,PROJECTION_SHA
            import hashlib
            from urllib.request import urlopen
            from selenium.webdriver.support.ui import Select
            coverage=validate_coverage()
            if coverage is not None:
                driver.get(base+'m2-version-coverage/')
                WebDriverWait(driver,30).until(lambda d:d.find_elements('id','coverage-download-link'))
                href=driver.find_element('id','coverage-download-link').get_attribute('href')
                require(href==base+'assets/coverage_by_publication.csv','Coverage project-base download URL')
                with urlopen(href) as response:download=response.read()
                require(hashlib.sha256(download).hexdigest()==PROJECTION_SHA,'Browser download exact hash')
                driver.get(driver.find_element('id','coverage-lookup-link').get_attribute('href'))
                WebDriverWait(driver,30).until(lambda d:d.execute_script("return document.documentElement.dataset.verified==='true'"))
                require(len(driver.find_elements('css selector','#coverage-body tr'))==50,'Lookup bounded DOM')
                first=driver.find_element('css selector','#coverage-body tr td').text
                driver.find_element('id','next').click()
                require(driver.find_element('css selector','#coverage-body tr td').text!=first,'Next page does not advance')
                driver.find_element('id','previous').click()
                require(driver.find_element('css selector','#coverage-body tr td').text==first,'Previous page mismatch')
                search=driver.find_element('id','publication-search');ranges=Select(driver.find_element('id','range-filter'))
                for key in sorted({row['range_key'] for row in coverage['rows']}):
                    ranges.select_by_value(key)
                    require(driver.find_element('id','lookup-status').get_attribute('data-matches')=='5000','Range population')
                    group=[row for row in coverage['rows'] if row['range_key']==key]
                    for row in (group[0],group[-1]):
                        search.clear();search.send_keys(row['arxiv_id'])
                        require(driver.find_element('id','lookup-status').get_attribute('data-matches')=='1','Representative ID lookup')
                        cells=[cell.text for cell in driver.find_elements('css selector','#coverage-body tr td')]
                        require(cells[:10]==[row[field] for field in coverage['release']['fields']],'Lookup ID/counter correspondence')
                    search.clear()
                ranges.select_by_value('');search.send_keys('0000.00000')
                require(not driver.find_elements('css selector','#coverage-body tr'),'Absent ID not empty')
                require(driver.execute_script('return coverageFraction(0,0)')=='N/A','Zero denominator fraction')
                search.send_keys(Keys.CONTROL,'a');search.send_keys(Keys.BACKSPACE)
                require(driver.find_element('id','lookup-status').get_attribute('data-matches')=='20000','Clearing search did not restore cohort')
                require(len(driver.find_elements('css selector','#coverage-body tr'))==50,'Restored lookup bounded page')
                driver.execute_script('window.scrollTo(0,0)')
                require(driver.execute_script('return document.documentElement.scrollWidth<=window.innerWidth+1'),'Lookup page overflow')
                require(len(driver.find_elements('css selector','#coverage-body tr'))<=50,'Lookup rendered entire cohort')
                route_errors(driver);driver.save_screenshot(f'/tmp/book-coverage-lookup-{width}.png')
                print(f'PASS coverage lookup width={width}: first/last per range, absent ID, range/page controls, exact download')
            driver.get(base+'requirements-audit/')
            WebDriverWait(driver,30).until(lambda d:d.find_element('tag name','h1').text=='Đối chiếu yêu cầu M1/M2 và evidence còn thiếu')
            require(driver.execute_script('return document.documentElement.scrollWidth<=window.innerWidth+1'),'Requirement audit overflow')
            route_errors(driver)
            print(f'PASS final review routes width={width}')
            for route in ('overview-1','m2-methodology','m2-standardization','m2-limitations','m2-reproducibility'):
                driver.get(base+route+'/')
                WebDriverWait(driver,30).until(lambda d:d.find_element('tag name','h1').text==HEADINGS[route])
                require(driver.execute_script('return document.documentElement.scrollWidth<=window.innerWidth+1'),'M2 narrative page overflow')
                driver.save_screenshot(f'/tmp/book-{route}-{width}.png')
                route_errors(driver)
                print(f'PASS route: {route} width={width}, expected heading and no overflow')
        for route in ['','overview/' ,'methodology/','limitations/','reproducibility/','overview-1/','m2-methodology/','m2-standardization/','m2-limitations/','m2-reproducibility/']:
            driver.get(base+route);WebDriverWait(driver,15).until(lambda d:len(d.find_elements('tag name','h1'))>0);route_errors(driver)
        errors=[e for e in driver.get_log('browser') if e['level']=='SEVERE']
        require(not errors,'Browser console errors: '+str(errors)[:500])
        print('PASS browser: index, M1/M2 navigation and base-path assets; no severe console errors')
    finally:driver.quit();server.shutdown()
