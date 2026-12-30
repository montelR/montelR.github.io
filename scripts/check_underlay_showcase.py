"""Local browser acceptance for the Blender device presentation."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright,expect
import argparse,re

ROOT=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--axe',type=Path)
    parser.add_argument('--screens',type=Path)
    a=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f'http://127.0.0.1:{server.server_port}'
    results=0
    try:
        with sync_playwright() as p:
            for name,engine in [('chromium',p.chromium),('webkit',p.webkit)]:
                browser=engine.launch()
                try:
                    for w,h in [(320,740),(390,844),(768,1024),(1440,900)]:
                        for theme in ['light','dark']:
                            context=browser.new_context(viewport={'width':w,'height':h},color_scheme=theme,reduced_motion='no-preference')
                            page=context.new_page()
                            errors=[];requests=[]
                            page.on('pageerror',lambda e:errors.append(str(e)))
                            page.on('request',lambda r:requests.append(r.url))
                            page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
                            page.goto(base+'/projects/audio-underlay/')
                            stage=page.locator('[data-underlay-showcase]')
                            image=stage.locator('[data-underlay-frame]')
                            device=stage.locator('.underlay-device')
                            assert stage.count()==1 and stage.is_visible()
                            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                            for locator in [stage.locator('.underlay-copy'),device,stage.locator('h2')]:
                                assert locator.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
                            copy=stage.locator('.underlay-copy').bounding_box()
                            visual=stage.locator('.underlay-visual').bounding_box()
                            if w<=720: assert visual['y']>=copy['y']+copy['height']-1
                            else:assert visual['x']>=copy['x']+copy['width']-1
                            device.scroll_into_view_if_needed()
                            page.wait_for_function("document.querySelector('[data-underlay-frame]').complete")
                            # Move through two opposite positions of the visible image.
                            def scroll_to(relative):
                                page.evaluate("(r)=>{const e=document.querySelector('.underlay-device');window.scrollBy(0,e.getBoundingClientRect().top-innerHeight*r)}",relative)
                            scroll_to(.85)
                            page.wait_for_timeout(500)
                            page.wait_for_function("document.querySelector('[data-underlay-frame]').complete && document.querySelector('[data-underlay-frame]').naturalWidth===720")
                            first=image.get_attribute('src')
                            scroll_to(-.65)
                            page.wait_for_timeout(400)
                            second=image.get_attribute('src')
                            assert first!=second,(name,w,theme,first,second)
                            assert int(re.search(r'frame-(\d+)',second)[1])>int(re.search(r'frame-(\d+)',first)[1]),(first,second)
                            scroll_to(.85)
                            expect(image).to_have_attribute('src',first)
                            assert not errors,errors
                            assert len(set(r for r in requests if '/underlay-device/' in r))==13
                            if a.axe:
                                page.add_script_tag(path=str(a.axe))
                                violations=page.evaluate("axe.run(document.querySelector('[data-underlay-showcase]'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}).then(r=>r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)})))")
                                assert not violations,violations
                            if a.screens and name=='webkit' and theme=='light' and w in (390,1440):
                                stage.scroll_into_view_if_needed();page.wait_for_timeout(300)
                                stage.screenshot(path=str(a.screens/f'underlay-{w}.png'))
                            # Changing preferences while viewing must restore static poster.
                            page.emulate_media(reduced_motion='reduce')
                            expect(image).to_have_attribute('src','/assets/underlay-device/frame-00.webp')
                            page.goto(base+'/projects/job-application-tracker/')
                            assert page.locator('[data-underlay-showcase]').count()==0
                            context.close();results+=1;print('PASS',name,w,theme,first,second,flush=True)
                    for mode in ['reduce','no-js','save-data']:
                        ctx=browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce' if mode=='reduce' else 'no-preference',java_script_enabled=mode!='no-js')
                        if mode=='save-data':ctx.add_init_script("Object.defineProperty(navigator,'connection',{value:{saveData:true},configurable:true})")
                        page=ctx.new_page();frames=[];page.on('request',lambda r:frames.append(r.url) if '/underlay-device/' in r.url else None)
                        page.goto(base+'/projects/audio-underlay/')
                        stage=page.locator('[data-underlay-showcase]');stage.locator('.underlay-device').scroll_into_view_if_needed();page.wait_for_timeout(300)
                        image=stage.locator('[data-underlay-frame]')
                        assert image.get_attribute('src').endswith('frame-00.webp')
                        assert len(set(frames))==1,frames
                        assert image.evaluate('el=>el.complete && el.naturalWidth===720')
                        ctx.close();results+=1;print('PASS',name,mode,flush=True)
                finally:browser.close()
        print('TOTAL',results,'contexts')
    finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':main()

