"""Local Firefox route sweep and representative Chromium zoom/reflow checks."""
import os,shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'dist'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));thread=Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}'
routes=sorted('/'+p.parent.relative_to(root).as_posix().strip('.')+('' if p.parent==root else '/') for p in root.rglob('index.html'))
with sync_playwright() as p:
 firefox=p.firefox.launch(headless=True,**({'executable_path':os.environ['FIREFOX_PATH']} if os.environ.get('FIREFOX_PATH') else {}))
 counts=0;errors=[]
 for route in routes:
  for width in (390,1440):
   for dark in (False,True):
    c=firefox.new_context(viewport={'width':width,'height':844},color_scheme='dark' if dark else 'light');page=c.new_page();js=[];page.on('pageerror',lambda e:js.append(str(e)));response=page.goto(base+route);page.wait_for_timeout(20)
    if response.status!=200 or page.evaluate('document.documentElement.scrollWidth>innerWidth+1') or js:errors.append((route,width,dark,response.status,js))
    else:counts+=1
    c.close()
 firefox.close()
 browser_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
 chromium=p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':browser_path} if browser_path else {}))
 zoom=[]
 for route in ('/','/case-studies/stale-cross-tab-write/','/resume/','/contact/'):
  for original_width,factor in ((390,2),(1280,4)):
   width=original_width//factor
   c=chromium.new_context(viewport={'width':width,'height':844});page=c.new_page();page.goto(base+route);page.wait_for_timeout(30)
   overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth+1');zoom.append((route,original_width,factor,width,overflow));c.close()
 chromium.close()
server.shutdown();server.server_close();thread.join()
print('Firefox',counts,'/',len(routes)*4,'layout and load checks; errors',errors)
print('Chromium zoom checks',zoom)
if errors or any(x[-1] for x in zoom):raise SystemExit(1)
