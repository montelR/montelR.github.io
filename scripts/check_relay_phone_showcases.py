"""Acceptance for the original Relay constellation and rear-to-front Audio Underlay reveal."""
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright,expect
import argparse
ROOT=Path(__file__).resolve().parents[1]
CASES={
 'audio-underlay':{'stage':'[data-underlay-showcase]','visual':'.underlay-device','image':'[data-underlay-frame]','stem':'/assets/underlay-device/frame-','poster':0,'size':720,'count':36},
 'indigo-relay':{'stage':'[data-relay-constellation]','visual':'.relay-map-image','image':'[data-relay-frame]','stem':'/assets/relay-constellation/frame-','poster':6,'size':900,'count':13}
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
                    for slug,c in CASES.items():
                        def path(i):return c['stem']+f'{i:02d}.webp'
                        for w,h in [(320,740),(390,844),(768,1024),(1440,900)]:
                            for theme in ['light','dark']:
                                ctx=browser.new_context(viewport={'width':w,'height':h},color_scheme=theme,reduced_motion='no-preference')
                                pg=ctx.new_page();errors=[];requests=[]
                                pg.on('pageerror',lambda e:errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base+'/') else r.abort())
                                pg.goto(base+'/projects/'+slug+'/')
                                stage=pg.locator(c['stage']);visual=pg.locator(c['visual']);image=pg.locator(c['image'])
                                assert stage.count()==1 and stage.is_visible();assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                                assert stage.evaluate('el=>el.scrollWidth<=el.clientWidth+1')
                                if slug=='indigo-relay':
                                    assert stage.locator('.relay-nodes strong').all_inner_texts()==['Authorized scope','Bounded request · gateway','Verified snapshot','Targeted evidence']
                                    assert stage.locator('.relay-map-link').get_attribute('href')=='/case-studies/bounded-retrieval/'
                                    art=stage.locator('.relay-map').bounding_box();notes=stage.locator('.relay-console-notes').bounding_box()
                                    if w<=760:assert notes['y']>=art['y']+art['height']-1
                                    else:assert notes['x']>=art['x']+art['width']-1
                                def pos(amount):
                                    y=pg.evaluate("""([sel,q,phone])=>{const r=document.querySelector(sel).getBoundingClientRect();const t=scrollY+r.top;const start=Math.max(0,t-innerHeight*.85);const end=Math.max(start+1,t+r.height/2-innerHeight*.55);const y=phone?start+(end-start)*q:Math.max(0,Math.min(document.documentElement.scrollHeight-innerHeight,t-innerHeight*q));window.scrollTo({top:y,behavior:'instant'});return y}""",[c['visual'],amount,slug=='audio-underlay'])
                                    pg.wait_for_function('y=>Math.abs(scrollY-y)<3',arg=y,timeout=5000)
                                def decoded(i):
                                    expect(image).to_have_attribute('src',path(i),timeout=12000)
                                    pg.wait_for_function('([s,w])=>{const e=document.querySelector(s);return e.complete&&e.naturalWidth===w}',arg=[c['image'],c['size']],timeout=12000)
                                if slug=='audio-underlay':
                                    pos(0);decoded(18);pg.wait_for_timeout(250)
                                    assert len(set(r for r in requests if c['stem'] in r))<=6,requests
                                    for q,i in [(1/3,12),(.5,9),(2/3,6),(1,0),(1.3,0),(1.75,0),(1,0),(.5,9),(0,18)]:
                                        pos(q);decoded(i)
                                    # The real rear, side and front frames are visible; the
                                    # screen stays forward after reaching the viewport center.
                                    assert all(int(r.split('frame-')[-1].split('.')[0])<=18 for r in requests if c['stem'] in r)
                                    assert len(set(r for r in requests if c['stem'] in r))<=19
                                else:
                                    # Follow the same visible scroll range as the device but retain independent selection.
                                    def orbit(q):
                                        y=pg.evaluate("""q=>{const r=document.querySelector('.relay-map-image').getBoundingClientRect(),t=scrollY+r.top,a=Math.max(0,t-innerHeight*.85),b=Math.max(a+1,t+r.height-innerHeight*.16),y=a+(b-a)*q;window.scrollTo({top:y,behavior:'instant'});return y}""",q)
                                        pg.wait_for_function('y=>Math.abs(scrollY-y)<3',arg=y)
                                        decoded(round(q*12))
                                    def check_node(i):
                                        hot=stage.locator('[data-relay-node]').nth(i)
                                        detail=stage.locator('[data-relay-detail]').nth(i)
                                        expect(hot).to_have_attribute('aria-pressed','true')
                                        expect(detail).to_have_attribute('data-selected','true')
                                        expect(stage.locator('[data-relay-detail-button]').nth(i)).to_have_attribute('aria-pressed','true')
                                        assert stage.locator('[data-relay-detail-button][aria-pressed=true]').count()==1
                                        assert stage.locator('[data-relay-node][aria-pressed=true]').count()==1
                                        assert stage.locator('[data-relay-detail][data-selected=true]').count()==1
                                        expect(stage.locator('[data-relay-selection]')).to_contain_text(detail.locator('strong').inner_text())
                                        pg.wait_for_function("""i=>Number(getComputedStyle(document.querySelectorAll('[data-relay-detail]')[i],'::before').opacity)>.95""",arg=i)
                                    orbit(0);pg.wait_for_timeout(250);assert len(set(r for r in requests if c['stem'] in r))<=8
                                    orbit(.5)
                                    for i in range(4):
                                        hot=stage.locator('[data-relay-node]').nth(i)
                                        box=hot.bounding_box();assert box['width']>=44 and box['height']>=44
                                        # Actual coordinates track the rendered frame and remain hit-testable.
                                        assert hot.evaluate("""e=>{const r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}""")
                                        if i==2:hot.focus();pg.keyboard.press('Enter')
                                        else:hot.click()
                                        check_node(i)
                                    orbit(1);check_node(3);orbit(.5);check_node(3);orbit(0);check_node(3)
                                    for i in [0,2,1,3]:
                                        control=stage.locator('[data-relay-detail-button]').nth(i)
                                        control.scroll_into_view_if_needed()
                                        assert control.evaluate('e=>{const r=e.getBoundingClientRect();return r.width>=44&&r.height>=44&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===e}')
                                        if i==1:control.focus();pg.keyboard.press('Space')
                                        else:control.click()
                                        check_node(i)
                                    orbit(.5);check_node(3)
                                    assert len(set(r for r in requests if c['stem'] in r))<=13
                                if a.axe:
                                    pg.add_script_tag(path=str(a.axe));violations=pg.evaluate("s=>axe.run(document.querySelector(s),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}).then(r=>r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)})))",c['stage']);assert not violations,violations
                                pg.emulate_media(reduced_motion='reduce');pg.wait_for_function("matchMedia('(prefers-reduced-motion: reduce)').matches");decoded(c['poster'])
                                assert not errors,errors
                                if a.screens and name=='webkit' and theme=='light' and w in (390,1440):
                                    stage.scroll_into_view_if_needed();stage.screenshot(path=str(a.screens/f'{slug}-{w}.png'))
                                ctx.close();results+=1;print('PASS',name,slug,w,theme,flush=True)
                        for mode in ['reduce','no-js','save-data']:
                            ctx=browser.new_context(viewport={'width':390,'height':844},reduced_motion='reduce' if mode=='reduce' else 'no-preference',java_script_enabled=mode!='no-js')
                            if mode=='save-data':ctx.add_init_script("Object.defineProperty(navigator,'connection',{value:{saveData:true},configurable:true})")
                            pg=ctx.new_page();req=[];pg.on('request',lambda r:req.append(r.url) if c['stem'] in r.url else None);pg.goto(base+'/projects/'+slug+'/')
                            stage=pg.locator(c['stage']);pg.locator(c['visual']).scroll_into_view_if_needed();image=pg.locator(c['image']);expect(image).to_have_attribute('src',path(c['poster']));pg.wait_for_function('([s,w])=>{const e=document.querySelector(s);return e.complete&&e.naturalWidth===w}',arg=[c['image'],c['size']]);assert len(set(req))==1,req
                            if slug=='indigo-relay':
                                if mode=='no-js':
                                    assert stage.locator('.relay-hotspots').is_hidden()
                                    assert stage.locator('[data-relay-detail-button]:visible').count()==0
                                    assert stage.locator('.relay-nodes li').count()==4
                                else:
                                    stage.locator('[data-relay-node]').nth(2).click()
                                    expect(stage.locator('[data-relay-detail]').nth(2)).to_have_attribute('data-selected','true')
                                    stage.locator('[data-relay-detail-button]').nth(1).click()
                                    expect(stage.locator('[data-relay-node]').nth(1)).to_have_attribute('aria-pressed','true')
                                    assert len(set(req))==1
                            ctx.close();results+=1;print('PASS',name,slug,mode,flush=True)
                finally:browser.close()
        print('TOTAL',results,'contexts')
    finally:server.shutdown();server.server_close();thread.join()
if __name__=='__main__':main()
