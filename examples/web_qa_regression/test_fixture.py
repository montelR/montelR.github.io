"""Deterministic two-page browser regression for invented inventory records."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import unittest
import os
import shutil
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

class BrowserRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(HERE)))
        cls.thread=Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
        cls.playwright=sync_playwright().start()
        browser_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
        cls.browser=cls.playwright.chromium.launch(headless=True,**({'executable_path':browser_path} if browser_path else {}))
        cls.origin=f'http://127.0.0.1:{cls.server.server_port}/fixture.html'
    @classmethod
    def tearDownClass(cls):
        cls.browser.close();cls.playwright.stop();cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def setUp(self):
        self.context=self.browser.new_context();self.a=self.context.new_page();self.b=self.context.new_page()
        self.a.goto(self.origin+'?mode=guarded')
        self.a.evaluate("localStorage.setItem('fictional-inventory',JSON.stringify({revision:7,name:'Older item',notes:'Old note',stock:4}))")
    def tearDown(self):self.context.close()
    def open_pair(self,mode):
        self.a.goto(self.origin+'?mode='+mode);self.b.goto(self.origin+'?mode='+mode)
    def make_newer_edit(self):
        self.b.locator('#name').fill('Newer item');self.b.locator('#notes').fill('Reviewed note');self.b.locator('#stock').fill('6');self.b.locator('#save').click()
        self.assertEqual(self.b.evaluate('fixture.get().revision'),8)
    def test_negative_control_unsafe_overwrites_exact_newer_record(self):
        self.open_pair('unsafe');self.make_newer_edit();self.a.locator('#refresh').click();self.a.locator('#save').click()
        self.assertEqual(self.a.evaluate('fixture.get()'),{'revision':9,'name':'Older item','notes':'Old note','stock':4})
    def test_guard_blocks_stale_draft_and_preserves_metadata_and_stock(self):
        self.open_pair('guarded');self.make_newer_edit();self.a.locator('#refresh').click();self.a.locator('#save').click()
        self.assertEqual(self.a.locator('#status').inner_text(),'Stale draft blocked')
        self.assertEqual(self.a.evaluate('fixture.get()'),{'revision':8,'name':'Newer item','notes':'Reviewed note','stock':6})
    def test_current_revision_save_succeeds(self):
        self.open_pair('guarded');self.a.locator('#name').fill('Current edit');self.a.locator('#save').click()
        self.assertEqual(self.a.evaluate('fixture.get()'),{'revision':8,'name':'Current edit','notes':'Old note','stock':4})
    def test_out_of_order_and_interrupted_read_cannot_publish_stale_snapshot(self):
        self.open_pair('guarded')
        self.a.evaluate('window.oldRead=fixture.captureRead()')
        self.make_newer_edit()
        self.a.evaluate('window.newRead=fixture.captureRead();newRead();oldRead()')
        self.assertEqual(self.a.locator('#status').inner_text(),'Obsolete read ignored')
        self.assertEqual(self.a.evaluate('fixture.get()'),{'revision':8,'name':'Newer item','notes':'Reviewed note','stock':6})

if __name__=='__main__':unittest.main()
