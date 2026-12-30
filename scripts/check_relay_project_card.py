"""Verify the Relay card background, responsive size and real navigation."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright, expect
import argparse

ROOT=Path(__file__).resolve().parents[1]
POSTER='/assets/relay-constellation/frame-06.webp'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',help='Optional deployed site URL')
    parser.add_argument('--axe',type=Path); args=parser.parse_args()
    server=None
    if not args.base:
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
        Thread(target=server.serve_forever,daemon=True).start()
    base=args.base.rstrip('/') if args.base else f'http://127.0.0.1:{server.server_port}'
    count=0
    try:
        with sync_playwright() as p:
            for engine in (p.chromium,p.webkit):
                browser=engine.launch()
                try:
                    for path in ('/','/projects/'):
                        for w,h in ((320,740),(390,844),(768,1024),(1440,900)):
                            for theme in ('light','dark'):
                                ctx=browser.new_context(viewport={'width':w,'height':h},color_scheme=theme,reduced_motion='reduce')
                                pg=ctx.new_page(); images=[]; errors=[]
                                pg.on('response',lambda r:images.append((r.url,r.status)))
                                pg.on('pageerror',lambda e:errors.append(str(e)))
                                pg.goto(base+path)
                                card=pg.locator('[data-showcase-id="indigo-relay"]')
                                visual=card.locator('[data-art="relay"]')
                                expect(card).to_have_count(1)
                                card.scroll_into_view_if_needed()
                                expect(visual).to_be_visible()
                                assert POSTER in visual.evaluate('e=>getComputedStyle(e).backgroundImage')
                                assert visual.locator('svg').count()==0
                                assert visual.evaluate('e=>e.clientWidth>=200 && e.clientHeight>=195')
                                assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                                assert card.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                                expect(visual.locator('.concept-caption strong')).to_have_text('Bounded retrieval')
                                pg.wait_for_function("(url)=>performance.getEntriesByType('resource').some(r=>r.name.endsWith(url))",arg=POSTER)
                                assert any(url.endswith(POSTER) and status==200 for url,status in images),images
                                assert {url.split('/')[-1] for url,status in images if '/assets/relay-constellation/' in url}=={'frame-06.webp'}
                                if args.axe:
                                    pg.add_script_tag(path=str(args.axe))
                                    violations=pg.evaluate("()=>axe.run(document.querySelector('[data-showcase-id=indigo-relay]'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}).then(r=>r.violations.map(v=>v.id))")
                                    assert not violations,violations
                                # The card uses a stretched native link overlay; click the actual
                                # center of the rendered image, rather than bypassing the overlay.
                                box=visual.bounding_box()
                                x,y=box['x']+box['width']/2,box['y']+box['height']/2
                                assert pg.evaluate("([x,y])=>document.elementFromPoint(x,y)?.closest('a')?.getAttribute('href')",[x,y])=='/projects/indigo-relay/'
                                pg.mouse.click(x,y)
                                pg.wait_for_url(base+'/projects/indigo-relay/')
                                expect(pg.locator('[data-relay-constellation]')).to_have_count(1)
                                assert not errors,errors
                                ctx.close();count+=1
                                print('PASS',engine.name,path,w,theme,flush=True)
                finally:browser.close()
        print('TOTAL',count,'contexts')
    finally:
        if server:server.shutdown();server.server_close()
if __name__=='__main__':main()
