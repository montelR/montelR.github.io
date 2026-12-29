"""Verify presentation toggles, reversals and static alternatives on the built homepage."""
import os,shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'dist'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));thread=Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as p:
 browser_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
 browser=p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':browser_path} if browser_path else {}))
 for reduced in (False,True):
  c=browser.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce' if reduced else 'no-preference');page=c.new_page();page.add_init_script("window.__long=[];new PerformanceObserver(l=>window.__long.push(...l.getEntries().map(e=>e.duration))).observe({type:'longtask',buffered:true})");page.goto(base)
  toggle=page.locator('#layer-toggle')
  for i in range(8):
   toggle.click();assert toggle.get_attribute('aria-pressed')==str(i%2==0).lower()
  for choice in page.locator('.gallery-choice').all():
   choice.click();assert choice.get_attribute('aria-pressed')=='true'
   assert page.locator('.gallery-choice[aria-pressed=true]').count()==1
   assert page.locator('.product-panel').count()==3
  for value in (0,100,25,75,50):
   page.locator('#compare-range').fill(str(value));assert page.locator('#compare-output').inner_text()==f'{value}% after'
  page.set_viewport_size({'width':390,'height':844});assert not page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
  assert page.get_by_role('link',name='Download résumé').is_visible()
  print('PASS motion toggles/reversals/resize', 'reduced' if reduced else 'normal','long tasks',page.evaluate('window.__long'))
  c.close()
 c=browser.new_context(java_script_enabled=False,viewport={'width':390,'height':844});page=c.new_page();page.goto(base)
 assert page.locator('.product-panel img').count()==3 and page.locator('.compare-view').count()==2 and page.locator('.stage-layer').count()==3
 assert not page.locator('#layer-toggle').is_visible() and not page.locator('.gallery-choice').first.is_visible()
 page.locator('summary').click();assert page.get_by_role('navigation',name='Primary mobile').is_visible()
 print('PASS no-JS equivalent visuals and navigation');c.close();browser.close()
server.shutdown();server.server_close();thread.join()
