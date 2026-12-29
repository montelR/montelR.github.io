"""Local browser acceptance sweep of the built static site; no live sends."""
import os,shutil
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass

def routes():
 return sorted('/'+p.parent.relative_to(ROOT/'dist').as_posix().strip('.')+('' if p.parent==ROOT/'dist' else '/') for p in (ROOT/'dist').rglob('index.html'))

def run(axe=None,output=None,selected=None,engine="chromium"):
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(ROOT/'dist')));thread=Thread(target=server.serve_forever,daemon=True);thread.start()
 origin=f'http://127.0.0.1:{server.server_port}'
 results={'routes':0,'layout':0,'touch':0,'axe':0,'errors':[],'violations':[]}
 with sync_playwright() as p:
  browser_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
  browser=(p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':browser_path} if browser_path else {}))
           if engine=='chromium' else p.webkit.launch(executable_path=os.environ.get('WEBKIT_PATH')))
  targets=selected or routes()
  results['routes']=len(targets)
  for width in (320,390,768,1440):
   for dark in (False,True):
    context=browser.new_context(viewport={'width':width,'height':844},color_scheme='dark' if dark else 'light',reduced_motion='reduce' if width==320 else 'no-preference')
    page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    for route in targets:
     errors.clear()
     response=page.goto(origin+route,wait_until='domcontentloaded');page.wait_for_timeout(30)
     if response.status!=200 or page.evaluate('document.documentElement.scrollWidth > innerWidth+1') or errors:results['errors'].append([route,width,dark,response.status,errors])
     else:results['layout']+=1
     if route=='/' and width==390 and not dark:
      box1=page.get_by_role('link',name='Download résumé').bounding_box();box2=page.get_by_role('link',name='Contact me').first.bounding_box()
      if not box1 or not box2 or box1['y']+box1['height']>844 or box2['y']+box2['height']>844:results['errors'].append(['hero CTA below fold',box1,box2])
      if output:page.screenshot(path=str(output/'home-390-light.png'),full_page=True)
     if route=='/' and width==1440 and not dark and output:page.screenshot(path=str(output/'home-1440-light.png'),full_page=True)
     if route=='/' and width==390 and dark and output:page.screenshot(path=str(output/'home-390-dark.png'),full_page=True)
     if axe and width in (390,1440):
      page.add_script_tag(path=str(axe));v=page.evaluate("axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}}).then(r=>r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)})))")
      results['axe']+=1
      if v:results['violations'].append([route,width,dark,v])
    context.close()
  for width,height in ((390,844),(844,390)):
   context=browser.new_context(viewport={'width':width,'height':height},device_scale_factor=3,is_mobile=True,has_touch=True)
   page=context.new_page()
   for route in targets:
    page.goto(origin+route)
    if page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'):results['touch']+=1
    else:results['errors'].append(['touch overflow',route,width])
   context.close()
  # Functional states on the actual homepage, including keyboard and JS-off fallback.
  c=browser.new_context(viewport={'width':390,'height':844});page=c.new_page();page.goto(origin+'/')
  page.locator('summary').click();assert page.get_by_role('navigation',name='Primary mobile').is_visible()
  page.locator('summary').press('Escape');assert not page.locator('#mobile-navigation').evaluate('(x)=>x.open')
  assert not page.locator('#layer-toggle').is_visible()
  page.locator('#compare-range').focus();page.keyboard.press('Home');assert page.locator('#compare-output').inner_text()=='0% after'
  page.get_by_role('button',name='After',exact=True).click();assert page.locator('#compare-output').inner_text()=='100% after'
  c.close()
  c=browser.new_context(java_script_enabled=False,viewport={'width':390,'height':844});page=c.new_page();page.goto(origin+'/');assert page.locator('.compare-view').count()==2;page.locator('summary').click();assert page.get_by_role('navigation',name='Primary mobile').is_visible();c.close()
  browser.close()
 server.shutdown();server.server_close();thread.join()
 return results

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--axe',type=Path);ap.add_argument('--output-dir',type=Path);ap.add_argument('--route',action='append');ap.add_argument('--engine',choices=('chromium','webkit'),default='chromium');args=ap.parse_args()
 if args.output_dir:args.output_dir.mkdir(parents=True,exist_ok=True)
 result=run(args.axe,args.output_dir,args.route,args.engine);print(result)
 if result['errors'] or result['violations']:raise SystemExit(1)
