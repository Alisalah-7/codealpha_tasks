from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
import os
import sys

class Quiet(SimpleHTTPRequestHandler):
    def do_GET(self):
        resolved=Path(self.translate_path(self.path)).resolve()
        if not any(resolved.is_relative_to(Path(folder).resolve()) for folder in ('task_02_phishing_awareness','build/demo/web')):
            self.send_error(404)
            return
        super().do_GET()

    def log_message(self,*args):
        pass

server=ThreadingHTTPServer(('127.0.0.1',0),Quiet)
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
errors=[]

with sync_playwright() as pw:
    edge=Path(os.environ.get('ProgramFiles(x86)', '.'))/'Microsoft/Edge/Application/msedge.exe'
    browser=pw.chromium.launch(channel='msedge') if edge.exists() and os.environ.get('CODEALPHA_BROWSER') != 'firefox' else pw.firefox.launch()
    print(browser.browser_type.name,browser.version)
    page=browser.new_page(viewport=dict(width=1200,height=900))
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
    def restrict(route):
        if route.request.url.startswith(url):
            route.continue_()
        else:
            errors.append('External request')
            route.abort()
    page.route('**/*',restrict)
    page.goto(url+'task_02_phishing_awareness/')
    def shot(name,task='02'):
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if '--capture' in sys.argv:
            path=Path('evidence/task_'+task)/(name+'.png')
            path.parent.mkdir(parents=True,exist_ok=True)
            page.screenshot(path=str(path),full_page=True)
    shot('01-lesson')
    page.set_viewport_size(dict(width=375,height=812))
    shot('05-mobile')
    page.keyboard.press('Tab')
    page.keyboard.press('Enter')
    assert 'pushing' in page.locator('h1').inner_text()
    page.locator('nav button').last.click()
    page.locator('article > button').nth(2).click()
    assert 'review.test' in page.locator('aside').inner_text()
    shot('02-signs')
    page.set_viewport_size(dict(width=1200,height=900))
    key=[1,0,2,0,1,2,0,1,2,1]
    for target in [8,7,0,10]:
        while page.locator('nav button').last.inner_text()!='Check answer':
            page.locator('nav button').last.click(timeout=3000)
        for i,correct in enumerate(key):
            check=page.locator('nav button')
            assert check.is_disabled() and not page.locator('aside').count()
            choice=page.locator('article > button').nth(correct if i<target else (correct+1)%3)
            choice.evaluate('b=>{b.click(); b.click()}')
            check.evaluate('b=>{b.click(); b.click()}')
            assert ('Correct' in page.locator('aside').inner_text())==(i<target)
            if target==8 and i==8:
                shot('03-review')
            check.click()
        assert page.locator('h1').inner_text()==f'{target}/10 · {target*10}% · '+('Passed' if target>=8 else 'Keep practicing')
        assert page.locator('article p').count()==10-target
        if target==8:
            shot('04-results')
        page.locator('nav button').click()
        print('PASS score, review, duplicate click, reset',target)
    page.goto(url+'build/demo/web/')
    page.wait_for_selector('section b')
    assert page.locator('section b').all_inner_texts()[:2]==['3','2']
    assert page.locator('li').count()==3
    shot('01-dashboard','04')
    page.evaluate('show({events:[], label:"Synthetic",invalid:1,status:"Ready"})')
    assert 'No alerts' in page.locator('ol').inner_text()
    page.evaluate('show(null)')
    assert 'Invalid' in page.locator('p').inner_text()
    page.evaluate('show({events:[{rule:1,severity:2,category:"<img>"}]})')
    assert not page.locator('img').count()
    assert not errors,errors
    print('PASS keyboard, exercise, mobile, desktop, local assets, dashboard and console')
    browser.close()
server.shutdown()
