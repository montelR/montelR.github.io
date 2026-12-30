"""Exercise cross-feature navigation, demos and case-story motion together."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import argparse

ROOT=Path(__file__).resolve().parents[1]/'dist'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
INIT="""window.__portfolioTransition={};
addEventListener('pagereveal',e=>{
 const t=e.viewTransition;
 window.__portfolioTransition.active=!!t;
 if(t)t.finished.then(()=>window.__portfolioTransition.finished=true);
});"""
def run(engine):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome',headless=False) if engine=='chrome' else p.webkit.launch()
            try:
                for width,height in [(1440,900),(390,844)]:
                    for mode in ['no-preference','reduce']:
                        context=browser.new_context(viewport={'width':width,'height':height},reduced_motion=mode)
                        context.add_init_script(INIT)
                        page=context.new_page();errors=[];external=[]
                        page.on('pageerror',lambda e:errors.append(str(e)))
                        page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else (external.append(r.request.url),r.abort()))
                        def settled():
                            page.wait_for_function("Object.hasOwn(window.__portfolioTransition,'active') && (!window.__portfolioTransition.active || window.__portfolioTransition.finished)")
                            assert page.locator('[style*="portfolio-copy-"], [style*="portfolio-project-"]').count()==0
                        def navigate(label,path):
                            if width<=760:
                                page.locator('#mobile-navigation summary').click()
                                nav=page.locator('.mobile-navigation nav')
                            else: nav=page.locator('.desktop-navigation')
                            nav.get_by_role('link',name=label,exact=True).click()
                            page.wait_for_url(base+path);settled()
                        page.goto(base+'/projects/');settled()
                        page.locator('article[data-project-transition="job-application-tracker"] .card-title a').click()
                        page.wait_for_url(base+'/projects/job-application-tracker/');settled()
                        page.get_by_role('link',name='Try a simplified interactive workflow with fictional data').click()
                        page.wait_for_url(base+'/evaluation-lab/#job-tracker-demo');settled()
                        page.locator('[data-job-complete]').click()
                        assert page.locator('[data-job-due]').inner_text()=='0'
                        page.locator('[data-ledger-sale]').click()
                        assert page.locator('[data-ledger-value="realizedProfit"]').inner_text()=='$7.00'
                        page.locator('[data-ledger-undo]').click()
                        assert page.locator('[data-ledger-sold]').inner_text()=='0'
                        navigate('Case studies','/case-studies/')
                        page.locator('main a[href="/case-studies/stale-cross-tab-write/"]').first.click()
                        page.wait_for_url(base+'/case-studies/stale-cross-tab-write/');settled()
                        page.locator('#evidence').evaluate("el=>scrollTo(0,el.getBoundingClientRect().top+scrollY-Math.min(innerHeight*.38,300)+10)")
                        page.wait_for_function("document.querySelector('#evidence').hasAttribute('data-story-current')",timeout=7000)
                        page.keyboard.press('End')
                        page.wait_for_function("document.querySelector('article.case-story > h2:last-of-type').hasAttribute('data-story-current')",timeout=7000)
                        durations=page.locator('article.case-story').evaluate("el=>[getComputedStyle(el,'::before').transitionDuration,getComputedStyle(el.querySelector('h2'),'::before').transitionDuration]")
                        assert [part.strip() for part in durations[0].split(',')]==['0s' if mode=='reduce' else '0.24s'],durations
                        assert all(part.strip()==('0s' if mode=='reduce' else '0.18s') for part in durations[1].split(',')),durations
                        navigate('Contact','/contact/')
                        navigate('Projects','/projects/')
                        assert not errors and not external,(errors,external)
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
                        context.close()
                        print('PASS',engine,width,mode,flush=True)
            finally:browser.close()
    finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine',choices=['chrome','webkit'],required=True)
    run(parser.parse_args().engine)
