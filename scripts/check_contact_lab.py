"""Mocked contact and fictional lab browser checks; no provider message is sent."""
import os,shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import time
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'dist'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));thread=Thread(target=server.serve_forever,daemon=True);thread.start()
base=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
 browser_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
 browser=p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':browser_path} if browser_path else {}))
 for outcome in ('success','http-error','non-json','network','timeout'):
  context=browser.new_context()
  if outcome=='timeout':context.add_init_script("window.setTimeout=(original=>((fn,ms,...args)=>original(fn,ms===20000?100:ms,...args)))(window.setTimeout)")
  page=context.new_page()
  requests=[]
  def respond(route):
   requests.append(route.request.post_data)
   if outcome=='network':route.abort();return
   if outcome=='timeout':time.sleep(.25);route.abort();return
   if outcome=='non-json':route.fulfill(status=200,body='invalid JSON',content_type='text/plain');return
   if outcome=='http-error':route.fulfill(status=400,body='{"success":false}',content_type='application/json');return
   if outcome=='success':time.sleep(.1);route.fulfill(status=200,body='{"success":true}',content_type='application/json')
  page.route('https://api.web3forms.com/submit',respond)
  page.goto(base+'/contact/')
  page.locator('button[type=submit]').click()
  assert not page.locator('#contact-status').inner_text(),outcome
  page.locator('#contact-email').fill('example@example.com');page.locator('#contact-subject').fill('Fictional inquiry');page.locator('#contact-message').fill('This is a local test.')
  page.evaluate("document.querySelector('#contact-form').requestSubmit();document.querySelector('#contact-form').requestSubmit()")
  status=page.locator('#contact-status')
  if outcome=='success':status.get_by_text('Message sent').wait_for();assert page.locator('#contact-email').input_value()==''
  else:status.get_by_text('Unable to confirm delivery' if outcome in ('network','timeout','non-json') else 'could not be confirmed').wait_for()
  assert not page.locator('button[type=submit]').is_disabled(),outcome
  assert len(requests)==1,(outcome,len(requests))
  print('PASS contact',outcome)
  context.close()
 page=browser.new_page();page.goto(base+'/evaluation-lab/')
 assert page.locator('#lab-verdict strong').inner_text()=='HOLD'
 page.locator('input[name=second]').check();page.locator('#lab-run').click();assert page.locator('#lab-verdict strong').inner_text()=='PASS (development only)'
 page.locator('input[name=wrong]').check();page.locator('#lab-run').click();assert page.locator('#lab-verdict strong').inner_text()=='FAIL'
 page.locator('#lab-reset').click();assert page.locator('#lab-verdict strong').inner_text()=='HOLD'
 print('PASS lab HOLD/PASS/FAIL/reset');page.close();browser.close()
server.shutdown();server.server_close();thread.join()
