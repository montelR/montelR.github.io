"""Capture local candidate pages for review; never opens a public preview."""
import os,shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import argparse
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'dist'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
ap=argparse.ArgumentParser();ap.add_argument('output',type=Path);args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));thread=Thread(target=server.serve_forever,daemon=True);thread.start();base=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
 browser_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
 browser=p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':browser_path} if browser_path else {}))
 for route,name,width,dark in [('/','home-desktop-light',1440,False),('/','home-desktop-dark',1440,True),('/','home-mobile-light',390,False),('/','home-mobile-dark',390,True),('/case-studies/stale-cross-tab-write/','ledger-case-mobile',390,False),('/resume/','resume-mobile',390,False),('/contact/','contact-mobile',390,True)]:
  c=browser.new_context(viewport={'width':width,'height':844},color_scheme='dark' if dark else 'light');page=c.new_page();page.goto(base+route)
  for img in page.locator('img').all():img.scroll_into_view_if_needed();img.evaluate('(x)=>x.decode().catch(()=>{})')
  page.evaluate('scrollTo(0,0)');page.screenshot(path=str(args.output/f'{name}.png'),full_page=True)
  if route=='/':
   page.locator('#compare-range').fill('0');page.screenshot(path=str(args.output/f'{name}-before.png'),full_page=True)
   page.locator('#compare-range').fill('100');page.screenshot(path=str(args.output/f'{name}-after.png'),full_page=True)
  c.close()
 browser.close()
server.shutdown();server.server_close();thread.join()
print('Saved local visual captures to',args.output)
