"""Exercise responsive editorial cards and optional motion on the built website."""
import argparse
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'dist'
PROJECTS=['reseller-batch-ledger','job-application-tracker','audio-underlay','sentinel-work','indigo-relay','sentinel']
CASES=['stale-cross-tab-write','agent-session-reliability','evaluation-release-gates','offline-recovery-across-devices','bounded-retrieval','observable-infrastructure','concurrent-audio-optimization']
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass

def run(engine):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}'
    count=0
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True) if engine=='chrome' else p.webkit.launch()
            try:
                for width,height in [(320,740),(390,844),(768,900),(1440,900)]:
                    for theme in ('light','dark'):
                        context=browser.new_context(viewport={'width':width,'height':height},color_scheme=theme,reduced_motion='reduce')
                        page=context.new_page()
                        errors=[];external=[]
                        page.on('pageerror',lambda e:errors.append(str(e)))
                        page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else (external.append(r.request.url),r.abort()))
                        for route,ids in [('/projects/',PROJECTS),('/case-studies/',CASES)]:
                            page.goto(base+route)
                            cards=page.locator('.showcase-card')
                            assert cards.count()==len(ids)
                            # Verify intended layout, not merely lack of overflow.
                            first=cards.nth(0).bounding_box()
                            second=cards.nth(1).bounding_box()
                            if route=='/case-studies/':
                                first=cards.nth(1).bounding_box()
                                second=cards.nth(2).bounding_box()
                            if width>=768:
                                assert second['x']>first['x']+first['width']-2 and abs(second['y']-first['y'])<4,(route,width,first,second)
                                assert cards.nth(0).locator('.card-title').evaluate("el=>parseFloat(getComputedStyle(el).fontSize)")>=(20 if width>=900 else 18)
                            else:
                                assert second['y']>=first['y']+first['height']-2,(route,width,first,second)
                            wide=page.locator('.wide-card,.lead-case').first
                            if width>=900:
                                a=wide.locator('.showcase-title').bounding_box()
                                b=wide.locator('.showcase-visual').bounding_box()
                                assert b['x']>a['x']+a['width']-2

                            for id in ids:
                                card=page.locator(f'[data-showcase-id="{id}"]')
                                assert card.count()==1
                                assert card.locator('.card-title a').get_attribute('href')==route+id+'/'
                                assert card.locator('.showcase-visual').count()==1
                                assert card.locator('.status-label').is_visible()
                                assert card.locator('.showcase-info p').is_visible()
                                # Content has a genuine accessible title link, one focus stop and a 44px hit target.
                                assert card.locator('a').count()==1
                                assert card.locator('.card-title a').bounding_box()['height']>=44
                                assert card.evaluate("el=>el.scrollWidth<=el.clientWidth+1")
                            page.locator('img').evaluate_all("imgs=>imgs.forEach(i=>i.loading='eager')")
                            page.wait_for_function("[...document.querySelectorAll('.showcase-card img')].every(i=>i.complete&&i.naturalWidth>0&&i.naturalWidth===Number(i.getAttribute('width'))&&i.naturalHeight===Number(i.getAttribute('height')))")
                            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                            assert page.locator('[data-editorial-enter]').count()==0
                            if route=='/projects/': assert page.locator('a[href="https://github.com/montelR/montelR.github.io"]').count()==1
                            assert not errors and not external,(errors,external)
                            count+=1
                        context.close()
                # Pointer and scroll art on a normal-motion page. Native navigation
                # is tested in the dedicated headed-browser motion suite.
                context=browser.new_context(viewport={'width':1440,'height':900})
                context.add_init_script("""window.__artEntries=[];addEventListener('animationstart',e=>{if(e.animationName==='editorial-art-entry')window.__artEntries.push(e.target.closest('[data-art]')?.dataset.art)},true)""")
                page=context.new_page()
                page.goto(base+'/projects/',wait_until='load')
                card=page.locator('[data-showcase-id="reseller-batch-ledger"]')
                stage=card.locator('[data-spotlight]')
                stage.scroll_into_view_if_needed()
                box=stage.bounding_box()
                page.mouse.move(box['x']+box['width']*.24,box['y']+box['height']*.4)
                page.wait_for_function("!!document.querySelector('[data-showcase-id=reseller-batch-ledger] [data-spotlight]').style.getPropertyValue('--spot-x')")
                x=float(stage.evaluate("el=>el.style.getPropertyValue('--spot-x').replace('%','')"))
                assert 15<=x<=35,x
                page.mouse.move(5,5)
                page.wait_for_function("!document.querySelector('[data-showcase-id=reseller-batch-ledger] [data-spotlight]').style.getPropertyValue('--spot-x')")
                target=page.locator('[data-showcase-id="sentinel"] [data-spotlight]')
                target.scroll_into_view_if_needed()
                page.wait_for_function("window.__artEntries.includes('infra')",timeout=5000)
                page.wait_for_function("document.querySelectorAll('[data-editorial-enter]').length===0",timeout=5000)
                # Re-entry should not replay, and reduced motion immediately cancels effects.
                page.keyboard.press('Home');page.wait_for_timeout(250)
                target.scroll_into_view_if_needed();page.wait_for_timeout(400)
                assert page.evaluate("window.__artEntries.filter(x=>x==='infra').length")==1
                page.emulate_media(reduced_motion='reduce')
                assert page.locator('[data-editorial-enter]').count()==0
                context.close()
                # Actual mouse click on the visual surface and keyboard target; use
                # reduced motion here to isolate link geometry from compositor.
                context=browser.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce')
                page=context.new_page();page.goto(base+'/projects/')
                stage=page.locator('[data-showcase-id="reseller-batch-ledger"] .showcase-visual')
                stage.scroll_into_view_if_needed();box=stage.bounding_box()
                page.mouse.click(box['x']+box['width']*.5,box['y']+box['height']*.5)
                page.wait_for_url(base+'/projects/reseller-batch-ledger/')
                page.goto(base+'/case-studies/')
                link=page.locator('[data-showcase-id="stale-cross-tab-write"] .card-title a')
                link.focus();assert link.evaluate("el=>document.activeElement===el")
                link.press('Enter');page.wait_for_url(base+'/case-studies/stale-cross-tab-write/')
                context.close()
                # Touch and no-JS hit area on a representative narrow viewport.
                context=browser.new_context(viewport={'width':390,'height':844},has_touch=True,reduced_motion='reduce',java_script_enabled=False)
                page=context.new_page();page.goto(base+'/projects/')
                stage=page.locator('[data-showcase-id="job-application-tracker"] .showcase-visual')
                stage.scroll_into_view_if_needed();box=stage.bounding_box()
                page.touchscreen.tap(box['x']+box['width']*.5,box['y']+box['height']*.5)
                page.wait_for_url(base+'/projects/job-application-tracker/')
                context.close()
                print(f'PASS {engine}: {count} responsive page/theme checks, pointer tracking and cleanup, one-time art entry, keyboard, mouse, touch and no-JS links')
            finally:browser.close()
    finally:server.shutdown();server.server_close();thread.join()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine',choices=['chrome','webkit'],required=True)
    run(parser.parse_args().engine)
