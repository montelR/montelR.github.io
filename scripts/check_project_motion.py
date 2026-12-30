"""Actual card-to-detail and history transitions with browser-native snapshots.

Build first: npm run build. Then run --engine chrome (headed) and webkit.
No network navigation, user profile, external actions or dependencies beyond existing QA tooling.
"""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright
from check_navigation_motion import INIT as NAV_INIT

ROOT = Path(__file__).resolve().parents[1] / "dist"
PROJECTS = ("reseller-batch-ledger", "job-application-tracker", "audio-underlay",
            "indigo-relay", "sentinel-work", "sentinel")
HOME_PROJECTS = ("reseller-batch-ledger", "job-application-tracker", "audio-underlay")

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def report(page, project, expected_tag):
    page.wait_for_function("window.__navMotion.finished || window.__navMotion.error", timeout=6000)
    data = page.evaluate("window.__navMotion")
    assert data.get("ready") and data.get("finished"), data
    name = f"portfolio-project-{project}"
    group = f"::view-transition-group({name})"
    old = f"::view-transition-old({name})"
    new = f"::view-transition-new({name})"
    assert data["sharedNames"] == [name], data
    assert any(a["pseudo"] == group and a["duration"] == 320 for a in data["animations"]), data
    assert any(a["pseudo"] == old and a["name"] == "portfolio-project-out" for a in data["animations"]), data
    assert any(a["pseudo"] == new and a["name"] == "portfolio-project-in" for a in data["animations"]), data
    assert any(a["name"] == "portfolio-copy-in" for a in data["animations"]), data
    assert data["capturedCharacters"] == data["visibleCharacters"], data['uncovered']
    assert page.locator(f'{expected_tag}[data-project-transition="{project}"]').count() == 1
    assert page.locator('[style*="portfolio-copy-"], [style*="portfolio-project-"]').count() == 0
    assert page.locator("h1").count() == 1
    assert not page.evaluate("document.documentElement.scrollWidth > innerWidth+1")

def verify_cards(page, base, start, projects, reduced=False):
    for project in projects:
        page.goto(base + start)
        page.wait_for_function("Object.hasOwn(window.__navMotion,'active')")
        assert not page.evaluate("window.__navMotion.active")
        link = page.locator(f'article[data-project-transition="{project}"] .card-title a, article[data-project-transition="{project}"] h3 a')
        link.scroll_into_view_if_needed()
        if project == "reseller-batch-ledger":
            link.focus()
            link.press("Enter")
        else:
            link.click()
        dest = f"/projects/{project}/"
        page.wait_for_url(base + dest)
        if reduced:
            page.wait_for_function("Object.hasOwn(window.__navMotion,'active')")
            assert not page.evaluate("window.__navMotion.active")
        else:
            report(page, project, "header")
        # Browser Back restores saved collection scroll position, preserving the
        # selected card's visible rectangle on mobile as well as desktop.
        page.go_back()
        page.wait_for_url(base + start)
        if reduced:
            page.wait_for_function("Object.hasOwn(window.__navMotion,'active')")
            assert not page.evaluate("window.__navMotion.active")
        else:
            report(page, project, "article")

def run(engine):
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever,daemon=True); thread.start()
    base = f"http://127.0.0.1:{server.server_port}"; total = 0
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome",headless=False) if engine == "chrome" else p.webkit.launch()
            try:
                for width, height in ((1440,900),(390,844)):
                    for theme in ("light","dark"):
                        context = browser.new_context(viewport={"width":width,"height":height},color_scheme=theme)
                        context.add_init_script(NAV_INIT)
                        page = context.new_page(); errors = []
                        page.on("pageerror", lambda error: errors.append(str(error)))
                        verify_cards(page,base,"/projects/",PROJECTS)
                        verify_cards(page,base,"/",HOME_PROJECTS)
                        total += 2*(len(PROJECTS)+len(HOME_PROJECTS))
                        assert not errors, errors
                        context.close()
                    reduced=browser.new_context(viewport={"width":width,"height":height},reduced_motion="reduce")
                    reduced.add_init_script(NAV_INIT)
                    page=reduced.new_page()
                    verify_cards(page,base,"/projects/",PROJECTS[:1],reduced=True)
                    reduced.close()
                    total+=2
                nojs=browser.new_context(java_script_enabled=False,reduced_motion="reduce",viewport={"width":390,"height":844})
                page=nojs.new_page();page.goto(base+"/projects/")
                page.locator('article[data-project-transition="reseller-batch-ledger"] a').click()
                page.wait_for_url(base+"/projects/reseller-batch-ledger/")
                page.locator('.breadcrumbs a').click()
                page.wait_for_url(base+"/projects/")
                nojs.close()
                total+=2
            finally:
                browser.close()
    finally:
        server.shutdown();server.server_close();thread.join()
    print(f"PASS {engine}: {total} actual project/card routes including history, no-JS, reduced motion, direct and keyboard navigation; shared geometry pairing and remaining visible copy verified.")

if __name__ == "__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--engine",choices=("chrome","webkit"),required=True)
    run(parser.parse_args().engine)
