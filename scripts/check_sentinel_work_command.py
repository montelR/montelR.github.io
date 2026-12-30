"""Sentinel Work command deck: actual scroll frames, pointer/touch/keyboard, cards, and static modes."""
from functools import partial
from pathlib import Path
from threading import Thread
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
import argparse

ROOT=Path(__file__).resolve().parents[1]
STEM='/assets/sentinel-work-command/frame-'
POSTER=STEM+'12.webp'
ROUTE='/projects/sentinel-work/'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--base');parser.add_argument('--axe',type=Path);parser.add_argument('--screens',type=Path)
    args=parser.parse_args();server=None
    if args.base:base=args.base.rstrip('/')
    else:
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
        Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
    total=0;list_checks=0
    def path(i):return STEM+f'{i:02}.webp'
    def verify_selected(stage,i):
        for attr in ('data-work-station','data-work-card'):
            expect(stage.locator('['+attr+']').nth(i)).to_have_attribute('aria-pressed','true')
            assert stage.locator('['+attr+'][aria-pressed=true]').count()==1
        detail=stage.locator('[data-work-detail]').nth(i)
        expect(detail).to_have_attribute('data-selected','true')
        assert stage.locator('[data-work-detail][data-selected=true]').count()==1
        expect(stage.locator('[data-work-selection]')).to_contain_text(detail.locator('strong').inner_text())
    try:
        with sync_playwright() as p:
            for engine in (p.chromium,p.webkit):
                b=engine.launch()
                try:
                    for w,h in ((320,740),(390,844),(768,1024),(1440,900)):
                        for theme in ('light','dark'):
                            ctx=b.new_context(viewport={'width':w,'height':h},color_scheme=theme,reduced_motion='no-preference',has_touch=w<500)
                            pg=ctx.new_page();errors=[];req=[]
                            pg.on('pageerror',lambda e:errors.append(str(e)))
                            pg.on('request',lambda r:req.append(r.url) if STEM in r.url else None)
                            pg.goto(base+ROUTE);stage=pg.locator('[data-work-command]');image=stage.locator('[data-work-frame]')
                            assert stage.count()==1 and stage.is_visible()
                            assert pg.locator('[data-relay-constellation],[data-underlay-showcase],[data-architecture]').count()==0
                            assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                            assert stage.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
                            assert stage.locator('.work-cards strong').all_inner_texts()==['Discover opportunities','Prepare applications','Review and approve','Verify submission']
                            assert stage.locator('.work-case').get_attribute('href')=='/case-studies/agent-session-reliability/'
                            def orbit(q,i):
                                y=pg.evaluate("""q=>{const r=document.querySelector('.work-deck').getBoundingClientRect(),t=scrollY+r.top,a=Math.max(0,t-innerHeight*.68),b=Math.max(a+1,t+r.height*.35-innerHeight*.25),y=a+(b-a)*q;window.scrollTo({top:y,behavior:'instant'});return y}""",q)
                                pg.wait_for_function('y=>Math.abs(scrollY-y)<3',arg=y,timeout=5000)
                                expect(image).to_have_attribute('src',path(i),timeout=12000)
                                pg.wait_for_function("()=>{const e=document.querySelector('[data-work-frame]');return e.complete&&e.naturalWidth===960}")
                            orbit(0,0);pg.wait_for_timeout(150);assert len(set(req))<=7,req
                            orbit(1/3,6);expect(stage.locator('[data-work-route]')).to_have_text('02 / PREPARE')
                            orbit(2/3,12);expect(stage.locator('[data-work-route]')).to_have_text('03 / REVIEW')
                            orbit(1,18);expect(stage.locator('[data-work-route]')).to_have_text('04 / VERIFY')
                            orbit(.5,9)
                            for i in range(4):
                                node=stage.locator('[data-work-station]').nth(i)
                                assert node.evaluate("e=>{const r=e.getBoundingClientRect();return r.width>=44&&r.height>=44&&e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}")
                                if i==1:node.focus();pg.keyboard.press('Enter')
                                elif w<500:node.tap()
                                else:node.click()
                                verify_selected(stage,i)
                            orbit(0,0);verify_selected(stage,3);orbit(.5,9);verify_selected(stage,3)
                            for i in (2,0,3,1):
                                card=stage.locator('[data-work-card]').nth(i);card.scroll_into_view_if_needed()
                                assert card.evaluate("e=>{const r=e.getBoundingClientRect();return r.width>=44&&r.height>=44&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===e}")
                                if i==0:card.focus();pg.keyboard.press('Space')
                                elif w<500:card.tap()
                                else:card.click()
                                verify_selected(stage,i)
                            orbit(.5,9);verify_selected(stage,1)
                            assert len(set(req))<=19
                            pg.wait_for_function("()=>Number(getComputedStyle(document.querySelector('[data-work-detail][data-selected=true]'),'::before').opacity)>.95")
                            if args.axe:
                                pg.add_script_tag(path=str(args.axe))
                                violations=pg.evaluate("()=>axe.run(document.querySelector('[data-work-command]'),{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}).then(r=>r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)})))")
                                assert not violations,violations
                            pg.emulate_media(reduced_motion='reduce')
                            expect(image).to_have_attribute('src',POSTER);verify_selected(stage,1)
                            assert not errors,errors
                            if args.screens and engine.name=='webkit' and theme=='light' and w in (390,1440):
                                stage.locator('[data-work-card]').nth(2).click()
                                stage.screenshot(path=str(args.screens/f'work-command-{w}.png'))
                            # Actual listing artwork still opens the original project via the entire card.
                            for listing in ('/','/projects/'):
                                pg.goto(base+listing)
                                card=pg.locator('[data-showcase-id="sentinel-work"]')
                                art=card.locator('[data-art="workflow"]');card.scroll_into_view_if_needed()
                                assert POSTER in art.evaluate('e=>getComputedStyle(e).backgroundImage')
                                assert art.locator('svg').count()==0
                                pg.wait_for_function("url=>performance.getEntriesByType('resource').some(r=>r.name.endsWith(url))",arg=POSTER)
                                box=art.bounding_box();x=box['x']+box['width']/2;y=box['y']+box['height']/2
                                assert pg.evaluate("([x,y])=>document.elementFromPoint(x,y)?.closest('a')?.getAttribute('href')",[x,y])==ROUTE
                                pg.mouse.click(x,y);pg.wait_for_url(base+ROUTE)
                                expect(pg.locator('[data-work-command]')).to_have_count(1);list_checks+=1
                            ctx.close();total+=1;print('PASS',engine.name,w,theme,flush=True)
                    for mode in ('reduce','no-js','save-data'):
                        ctx=b.new_context(viewport={'width':390,'height':844},reduced_motion='reduce' if mode=='reduce' else 'no-preference',java_script_enabled=mode!='no-js')
                        if mode=='save-data':ctx.add_init_script("Object.defineProperty(navigator,'connection',{value:{saveData:true},configurable:true})")
                        pg=ctx.new_page();req=[];pg.on('request',lambda r:req.append(r.url) if STEM in r.url else None);pg.goto(base+ROUTE)
                        stage=pg.locator('[data-work-command]');stage.locator('.work-deck').scroll_into_view_if_needed()
                        expect(stage.locator('[data-work-frame]')).to_have_attribute('src',POSTER)
                        pg.wait_for_function("()=>{const e=document.querySelector('[data-work-frame]');return e.complete&&e.naturalWidth===960}")
                        assert len(set(req))==1,req
                        if mode=='no-js':
                            assert stage.locator('[data-work-station]:visible,[data-work-card]:visible').count()==0
                            assert stage.locator('[data-work-detail]').count()==4
                        else:
                            stage.locator('[data-work-station]').nth(1).click();verify_selected(stage,1)
                            stage.locator('[data-work-card]').nth(2).click();verify_selected(stage,2)
                            assert len(set(req))==1
                        total+=1;ctx.close();print('PASS',engine.name,mode,flush=True)
                finally:b.close()
        print('TOTAL',total,'detail contexts;',list_checks,'listing navigations')
    finally:
        if server:server.shutdown();server.server_close()
if __name__=='__main__':main()

