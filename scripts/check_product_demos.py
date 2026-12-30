"""Local static product workshop acceptance, synthetic only, no external traffic."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def check_workflows(page, touch=False):
    def activate(selector):
        button = page.locator(selector)
        assert button.is_visible(), selector
        box = button.bounding_box()
        assert box['height'] >= 44, (selector,box)
        if touch:
            if button.get_attribute('aria-disabled')=='true':
                button.scroll_into_view_if_needed()
                box=button.bounding_box()
                page.touchscreen.tap(box['x']+box['width']/2,box['y']+box['height']/2)
            else: button.tap()
        else: button.press('Enter')
    def value(key, expected):
        assert page.locator('[data-ledger-value="%s"]' % key).inner_text() == expected
    def ledger(sold):
        expect(page.locator('[data-ledger-sold]')).to_have_text(str(sold))
        value('remaining',str(4-sold))
        value('netProceeds',f'${32*sold}.00')
        value('realizedProfit',f'${7*sold}.00')
        value('remainingCost',f'${100-25*sold}.00')
        assert page.locator('[data-stock-index][data-sold=true]').count() == sold
    assert page.locator('[data-job-due]').inner_text() == '1'
    activate('[data-job-complete]')
    expect(page.locator('[data-job-due]')).to_have_text('0')
    assert page.locator('[data-job-complete]').get_attribute('aria-disabled') == 'true'
    assert '3 open applications' in page.locator('[data-job-status]').inner_text()
    # aria-disabled retains focus but repeat input is idempotent.
    activate('[data-job-complete]')
    expect(page.locator('[data-job-due]')).to_have_text('0')
    if not touch: assert page.locator('[data-job-complete]').evaluate('(el)=>document.activeElement===el')
    activate('[data-job-reset]')
    assert page.locator('[data-job-due]').inner_text() == '1'
    assert page.locator('[data-job-complete]').get_attribute('aria-disabled') == 'false'
    ledger(0)
    for sold in range(1,5):
        activate('[data-ledger-sale]'); ledger(sold)
    assert page.locator('[data-ledger-sale]').get_attribute('aria-disabled') == 'true'
    activate('[data-ledger-sale]'); ledger(4)
    page.locator('.demo-math summary').click()
    value('revenue','$140.00'); value('fees','$12.00'); value('realizedCost','$100.00')
    for sold in range(3,-1,-1):
        activate('[data-ledger-undo]'); ledger(sold)
    assert page.locator('[data-ledger-undo]').get_attribute('aria-disabled') == 'true'
    activate('[data-ledger-undo]'); ledger(0)
    activate('[data-ledger-sale]'); ledger(1)
    activate('[data-ledger-sale]'); ledger(2)
    activate('[data-ledger-reset]'); ledger(0)
    activate('[data-job-complete]'); activate('[data-ledger-sale]')
    assert page.evaluate('localStorage.length===0 && sessionStorage.length===0 && document.cookie === ""')
    page.reload(wait_until='load')
    assert page.locator('[data-job-due]').inner_text() == '1'
    ledger(0)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')

def run(browser, engine, base, axe_path=None):
    count=0
    for width in (390,1440):
        for dark in (False,True):
            for reduced in ('no-preference','reduce'):
                context=browser.new_context(viewport={'width':width,'height':844},color_scheme='dark' if dark else 'light',reduced_motion=reduced)
                page=context.new_page(); errors=[]; external=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else (external.append(r.request.url),r.abort()))
                page.goto(base+'/evaluation-lab/#product-demos')
                check_workflows(page)
                assert not errors and not external,(errors,external)
                if reduced=='reduce':
                    assert page.locator('.demo-task-icon path').evaluate('(el)=>getComputedStyle(el).transitionDuration')=='0s'
                if axe_path:
                    page.add_script_tag(path=str(axe_path))
                    result=page.evaluate("axe.run(document.querySelector('.demo-section'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}).then(r=>r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)})))")
                    assert not result,result
                context.close(); count+=1
                print(f'PASS {engine} {width}px dark={dark} motion={reduced}',flush=True)
    context=browser.new_context(viewport={'width':390,'height':844},has_touch=True)
    page=context.new_page();page.goto(base+'/evaluation-lab/#product-demos');check_workflows(page,touch=True);context.close(); count+=1
    context=browser.new_context(java_script_enabled=False,viewport={'width':320,'height':740})
    page=context.new_page();page.goto(base+'/evaluation-lab/#product-demos')
    assert not page.locator('.demo-controls').first.is_visible()
    assert not page.locator('.demo-controls').last.is_visible()
    assert page.locator('.demo-noscript').first.is_visible() and page.locator('.demo-noscript').last.is_visible()
    assert page.locator('[data-job-due]').inner_text() == '1'
    assert page.locator('[data-ledger-sold]').inner_text() == '0'
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    # Direct project links lead to distinct anchors, even without JS.
    for route,anchor in [('job-application-tracker','job-tracker-demo'),('reseller-batch-ledger','reseller-ledger-demo')]:
        page.goto(base+'/projects/'+route+'/')
        page.get_by_role('link',name='Try a simplified interactive workflow with fictional data').click()
        assert page.url.endswith('/evaluation-lab/#'+anchor)
        assert page.locator('#'+anchor).is_visible()
    context.close();count+=1
    print(f'PASS {engine}: {count} viewport/theme/motion, touch and JS-off contexts, offline-local interactions')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--engine',choices=('chrome','webkit'),required=True)
    parser.add_argument('--axe',type=Path)
    args=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=False) if args.engine=='chrome' else p.webkit.launch()
            try: run(browser,args.engine,f'http://127.0.0.1:{server.server_port}',args.axe)
            finally:browser.close()
    finally:
        server.shutdown();server.server_close();thread.join()
