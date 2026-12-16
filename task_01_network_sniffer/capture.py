"""Exercise the actual local dashboard. Evidence mode saves only reviewed states."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from app import HERE, server, config

SAVE = sys.argv[1:] == ['evidence']
OUT = HERE.parent/'evidence/task_01'


def check(http, pw):
    base = f'http://127.0.0.1:{http.server_port}'
    edge = Path(os.environ.get('ProgramFiles(x86)', '.'))/'Microsoft/Edge/Application/msedge.exe'
    browser = pw.chromium.launch(channel='msedge') if edge.exists() and os.environ.get('CODEALPHA_BROWSER') != 'firefox' else pw.firefox.launch()
    print('Browser', browser.browser_type.name, browser.version)
    page = browser.new_page(viewport=dict(width=1340,height=960))
    errors = []
    page.on('pageerror',lambda err: errors.append(str(err)))
    page.on('console',lambda msg: errors.append(msg.text) if msg.type=='error' else None)
    def local(route):
        if route.request.url.startswith(base+'/'):
            route.continue_()
        else:
            errors.append('Nonlocal asset')
            route.abort()
    page.route('**/*',local)
    page.goto(base)
    get = page.locator

    def shot(name, target=None):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if SAVE:
            path = OUT/(name+'.png')
            if target:
                get(target).screenshot(path=path)
            else:
                page.screenshot(path=path,full_page=True)

    expect(get('#filter')).to_be_disabled()
    shot('01-startup')
    page.keyboard.press('Tab')
    page.keyboard.press('Tab')
    page.keyboard.press('Tab')
    expect(get('#run')).to_be_focused()
    page.keyboard.press('Enter')
    expect(get('tbody tr')).to_have_count(10)
    assert get('#summary b').all_text_contents()==['10','484','48.4 B']
    assert sum(map(int,get('tbody td:last-child').all_text_contents()))==484
    assert get('#mix span').all_text_contents()==['3','2','2','1','2']
    assert get('#time div').count()==10
    shot('02-overview')
    shot('03-packets','#work')
    shot('04-distribution','.charts')
    get('td button').nth(5).press('Enter')
    expect(get('#details')).to_contain_text('GET /status HTTP/1.1')
    shot('05-details','aside')
    get('#filter').select_option('HTTP')
    expect(get('tbody tr')).to_have_count(2)
    assert get('#summary b').all_text_contents()==['2','163','81.5 B']
    shot('06-filter')
    get('#send').click()
    expect(get('#receipt')).to_contain_text('19 payload bytes')
    shot('07-loopback','#udp')
    assert get('#summary b').first.inner_text()=='2'
    for fmt in ('csv','json'):
        with page.expect_download() as download:
            get('#'+fmt).click()
        path = download.value.path()
        data = path.read_text(encoding='utf8')
        rows = json.loads(data) if fmt=='json' else list(csv.DictReader(data.splitlines()))
        assert [r['protocol'] for r in rows]==['HTTP','HTTP']
        assert [int(r['length']) for r in rows]==[83,80]
    shot('09-export','#work')
    get('#clear').click()
    expect(get('#json')).to_be_disabled()
    expect(get('#receipt')).to_be_empty()
    get('#reset').click()
    expect(get('tbody tr')).to_have_count(10)
    shot('08-summary','#summary')
    assert not errors,errors
    page.route('**/records?*',lambda route: route.fulfill(status=200,body='invalid'),times=1)
    get('#run').click()
    expect(get('#status')).to_contain_text('Analysis unavailable')
    shot('10-error')
    get('#reset').click()
    expect(get('tbody tr')).to_have_count(10)
    page.set_viewport_size(dict(width=390,height=844))
    shot('12-mobile')
    assert not errors,errors
    print('PASS dashboard: startup, keyboard, records, charts, details, filtering, UDP, exports, clear, reset, invalid response, mobile')
    browser.close()


if __name__ == '__main__':
    if SAVE:
        OUT.mkdir(parents=True,exist_ok=True)
        result = subprocess.run([sys.executable,'-m','unittest','discover','-v','-s','tests'],
                                cwd=HERE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,check=True)
        (OUT/'11-tests.txt').write_text(result.stdout,encoding='utf8',newline='\n')
    with server(config(HERE/'config/default.json')) as http:
        worker = Thread(target=http.serve_forever)
        worker.start()
        try:
            with sync_playwright() as pw:
                check(http,pw)
        finally:
            http.shutdown()
            worker.join()
