"""Controlled local cold-load comparison; pass baseline build path as argument."""
import os,shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import median
from threading import Thread
from playwright.sync_api import sync_playwright
import argparse,gzip,json
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass

def host(path):
 s=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(path)));t=Thread(target=s.serve_forever,daemon=True);t.start();return s,t,f'http://127.0.0.1:{s.server_port}/'

def measure(browser,url):
 values=[]
 for _ in range(5):
  c=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=3,is_mobile=True,has_touch=True)
  page=c.new_page();page.add_init_script("window.__lcp=0;window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lcp=e.startTime}).observe({type:'largest-contentful-paint',buffered:true});new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true})")
  cd=c.new_cdp_session(page);cd.send('Network.enable');cd.send('Network.emulateNetworkConditions',{'offline':False,'latency':50,'downloadThroughput':187500,'uploadThroughput':187500});cd.send('Emulation.setCPUThrottlingRate',{'rate':4})
  page.goto(url,wait_until='load');page.wait_for_timeout(1800)
  values.append(page.evaluate("({lcp:window.__lcp,cls:window.__cls,resources:performance.getEntriesByType('resource').map(x=>({name:x.name,transfer:x.transferSize}))})"))
  c.close()
 return values

def gz_initial(path):
 html=(path/'index.html').read_bytes();assets=[]
 for p in (path/'_astro').rglob('*'):
  if p.suffix in ('.css','.js'):assets.append((p.name,len(gzip.compress(p.read_bytes()))))
 return {'html_gzip':len(gzip.compress(html)),'scripts_styles_gzip':assets}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('baseline',type=Path);args=ap.parse_args()
 candidate=Path(__file__).resolve().parents[1]/'dist';bpath=args.baseline/'dist'
 servers=[host(bpath),host(candidate)]
 with sync_playwright() as p:
  browser_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
  browser=p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':browser_path} if browser_path else {}))
  b=measure(browser,servers[0][2]);c=measure(browser,servers[1][2]);version=browser.version;browser.close()
 for s,t,url in servers:s.shutdown();s.server_close();t.join()
 print(json.dumps({'browser':version,'emulation':'390x844 DPR3, 4x CPU, 50ms latency, 1.5 Mbps, cold context each run','baseline_lcp_ms':[round(x['lcp']) for x in b],'candidate_lcp_ms':[round(x['lcp']) for x in c],'baseline_lcp_median_ms':median(x['lcp'] for x in b),'candidate_lcp_median_ms':median(x['lcp'] for x in c),'baseline_cls':[x['cls'] for x in b],'candidate_cls':[x['cls'] for x in c],'baseline_gzip':gz_initial(bpath),'candidate_gzip':gz_initial(candidate)},indent=2))
