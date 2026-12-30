"""Local acceptance for the two conceptual exploded Blender diagrams."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright,expect
import argparse,re
ROOT=Path(__file__).resolve().parents[1]
PAGES={
 'indigo-relay':(['Authorized scope','Bounded request','Verified snapshot','Targeted evidence'],'/case-studies/bounded-retrieval/'),
 'sentinel-work':(['Browser state','Verified inputs','Human review','Evidence and outcome'],'/case-studies/agent-session-reliability/')
}
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--axe',type=Path);parser.add_argument('--screens',type=Path);a=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
    thread=Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}'
    results=0
    try:
        with sync_playwright() as p:
            for name,engine in [('chromium',p.chromium),('webkit',p.webkit)]:
                browser=engine.launch()
                try:
                    for slug,(labels,case) in PAGES.items():
                        stem='/assets/architecture/'+slug+'/frame-'
                        for w,h in [(320,740),(390,844),(768,1024),(1440,900)]:
                            for theme in ['light','dark']:
                                ctx=browser.new_context(viewport={'width':w,'height':h},color_scheme=theme,reduced_motion='no-preference')
                                page=ctx.new_page();errors=[];requests=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url))
                                page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
                                page.goto(base+'/projects/'+slug+'/')
                                stage=page.locator('[data-architecture]');image=stage.locator('[data-architecture-frame]');visual=stage.locator('.arch-render')
                                assert stage.count()==1 and stage.is_visible()
                                assert stage.locator('.arch-layer-copy strong').all_inner_texts()==labels
                                assert stage.locator('.arch-case').get_attribute('href')==case
                                assert 'Not live topology' in stage.locator('figcaption').inner_text()
                                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                                for loc in [stage,stage.locator('.arch-head'),stage.locator('.arch-notes'),visual]:
                                    assert loc.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
                                art=stage.locator('.arch-figure').bounding_box();notes=stage.locator('.arch-notes').bounding_box()
                                if w<=760:assert notes['y']>=art['y']+art['height']-1
                                else:assert notes['x']>=art['x']+art['width']-1
                                def position(rel):
                                    target=page.evaluate("(r)=>{const e=document.querySelector('.arch-render');const y=Math.max(0,Math.min(document.documentElement.scrollHeight-innerHeight,scrollY+e.getBoundingClientRect().top-innerHeight*r));window.scrollTo({top:y,behavior:'instant'});return y}",rel)
                                    page.wait_for_function("y=>Math.abs(scrollY-y)<3",arg=target,timeout=5000)
                                    return page.evaluate("()=>{const r=document.querySelector('.arch-render').getBoundingClientRect();return Math.round(8*Math.max(0,Math.min(1,1.45*(innerHeight-r.top)/(innerHeight+r.height))))}")
                                start=position(.85);assert start<8,(name,slug,w,theme,start)
                                initial=stem+f'{start:02d}.webp';expect(image).to_have_attribute('src',initial)
                                page.wait_for_function("document.querySelector('[data-architecture-frame]').complete && document.querySelector('[data-architecture-frame]').naturalWidth===760")
                                end=position(-.45);assert end==8,end;expect(image).to_have_attribute('src',stem+'08.webp')
                                returned=position(.85);assert returned==start;expect(image).to_have_attribute('src',initial)
                                assert len(set(r for r in requests if stem in r))==9
                                assert not [r for r in requests if '/assets/architecture/' in r and stem not in r]
                                assert not errors,errors
                                if a.axe:
                                    page.add_script_tag(path=str(a.axe))
                                    violations=page.evaluate("axe.run(document.querySelector('[data-architecture]'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}).then(r=>r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)})))")
                                    assert not violations,violations
                                page.emulate_media(reduced_motion='reduce');expect(image).to_have_attribute('src',stem+'08.webp')
                                if a.screens and name=='webkit' and theme=='light' and w in (390,1440):
                                    stage.scroll_into_view_if_needed();page.wait_for_timeout(200)
                                    stage.screenshot(path=str(a.screens/f'{slug}-{w}.png'))
                                page.goto(base+'/projects/audio-underlay/');assert page.locator('[data-architecture]').count()==0
                                ctx.close();results+=1;print('PASS',name,slug,w,theme,initial,flush=True)
                        for mode in ['reduce','no-js','save-data']:
                            ctx=browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce' if mode=='reduce' else 'no-preference',java_script_enabled=mode!='no-js')
                            if mode=='save-data':ctx.add_init_script("Object.defineProperty(navigator,'connection',{value:{saveData:true},configurable:true})")
                            page=ctx.new_page();frames=[];page.on('request',lambda r:frames.append(r.url) if '/assets/architecture/' in r.url else None)
                            page.goto(base+'/projects/'+slug+'/')
                            stage=page.locator('[data-architecture]');stage.locator('.arch-render').scroll_into_view_if_needed()
                            image=stage.locator('[data-architecture-frame]')
                            expect(image).to_have_attribute('src',stem+'08.webp')
                            page.wait_for_function("document.querySelector('[data-architecture-frame]').complete && document.querySelector('[data-architecture-frame]').naturalWidth===760")
                            assert len(set(frames))==1,frames
                            assert stage.locator('.arch-layer-copy strong').all_inner_texts()==labels
                            ctx.close();results+=1;print('PASS',name,slug,mode,flush=True)
                finally:browser.close()
        print('TOTAL',results,'contexts')
    finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':main()

