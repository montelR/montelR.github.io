"""Exercise native cross-document motion and actual link navigation.

Run with --engine chrome (installed headed Chrome) or --engine webkit.
Headed Chrome is deliberate: a minimal cross-document fixture reproducibly
stalled headless Chromium rendering on the Intel Mac audit environment.
No real submissions, downloads, external navigation or persistent profile.
"""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / "dist"
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

INIT = """window.__navMotion = {};
addEventListener('pagereveal', e => {
  const report = window.__navMotion;
  report.active = !!e.viewTransition;
  if (!e.viewTransition) return;
  e.viewTransition.ready.then(() => {
    report.ready = true;
    report.animations = document.getAnimations().map(a => ({
      name: a.animationName, pseudo: a.effect?.pseudoElement,
      duration: a.effect?.getTiming().duration
    }));
  }, e => report.error = String(e));
  e.viewTransition.finished.then(() => report.finished = true);
});"""

def inspect(page, route, width, reduced, expect_transition=True):
    assert page.url.endswith(route), page.url
    assert page.locator("h1").count() == 1
    assert not page.evaluate("document.documentElement.scrollWidth > innerWidth+1")
    selector = ".desktop-navigation" if width > 760 else ".mobile-navigation nav"
    current = page.locator(selector + " a[aria-current]")
    assert current.count() == 1 and current.get_attribute("href") == route
    indicator = page.locator(".desktop-navigation .nav-active-indicator")
    assert indicator.count() == 1 and indicator.is_visible() == (width > 760)
    if expect_transition:
        page.wait_for_function("Object.hasOwn(window.__navMotion,'active')", timeout=4000)
        result = page.evaluate("window.__navMotion")
        if reduced == "reduce":
            assert not result["active"], result
        else:
            assert result["active"], result
            page.wait_for_function("window.__navMotion.finished || window.__navMotion.error", timeout=4000)
            result = page.evaluate("window.__navMotion")
            assert result.get("ready") and result.get("finished"), result
            names = {x["name"]: x["duration"] for x in result["animations"]}
            assert names.get("portfolio-page-in") == 250 and names.get("portfolio-page-out") == 180, names
            if width > 760:
                assert any(x["pseudo"] == "::view-transition-group(portfolio-indicator)" and x["duration"] == 250 for x in result["animations"]), result
            assert not any(x.get("pseudo") == "::view-transition-group(portfolio-header)" for x in result["animations"]), result
    else:
        # Browser-direct navigation should have no transition.
        result = page.evaluate("window.__navMotion")
        assert not result.get("active"), result

def run(engine, video_dir=None):
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{server.server_port}"
    count = 0
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=False) if engine == "chrome" else p.webkit.launch()
            try:
                for width, height in ((1440, 900), (390, 844)):
                    for theme in ("light", "dark"):
                        for reduced in ("no-preference", "reduce"):
                            ctx = browser.new_context(viewport={"width": width, "height": height}, color_scheme=theme, reduced_motion=reduced)
                            ctx.add_init_script(INIT)
                            page = ctx.new_page()
                            errors = []
                            page.on("pageerror", lambda error: errors.append(str(error)))
                            page.goto(base + "/")
                            page.wait_for_function("Object.hasOwn(window.__navMotion,'active')", timeout=4000)
                            inspect(page, "/", width, reduced, expect_transition=False)
                            destinations = [("Projects", "/projects/"), ("Case studies", "/case-studies/"), ("Résumé", "/resume/"), ("Contact", "/contact/")]
                            if width > 760:
                                destinations = [("About", "/about/")] + destinations[:2] + [("Lab", "/evaluation-lab/")] + destinations[2:]
                            for label, route in destinations:
                                if width <= 760:
                                    page.locator("#mobile-navigation summary").click()
                                    link = page.locator(".mobile-navigation nav").get_by_role("link", name=label, exact=True)
                                else:
                                    link = page.locator(".desktop-navigation").get_by_role("link", name=label, exact=True)
                                if label == "Résumé" and width > 760:
                                    link.focus()
                                    link.press("Enter")
                                else:
                                    link.click()
                                page.wait_for_url(base + route)
                                inspect(page, route, width, reduced)
                                assert not errors, errors
                                count += 1
                            # Browser history traversals may vary by implementation, but they must
                            # restore the correct route and active state regardless of animation.
                            page.go_back()
                            page.wait_for_url(base + "/resume/")
                            assert page.locator((".desktop-navigation" if width > 760 else ".mobile-navigation nav") + " a[aria-current]").get_attribute("href") == "/resume/"
                            ctx.close()
                nojs = browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844}, reduced_motion="reduce")
                page = nojs.new_page()
                page.goto(base + "/")
                page.locator("#mobile-navigation summary").click()
                page.locator(".mobile-navigation nav").get_by_role("link", name="Projects", exact=True).click()
                page.wait_for_url(base + "/projects/")
                assert page.locator(".mobile-navigation nav a[aria-current]").get_attribute("href") == "/projects/"
                nojs.close()
                if video_dir:
                    # Record a genuine browser interaction, not a mocked animation.
                    context = browser.new_context(viewport={"width": 1280, "height": 800}, record_video_dir=str(video_dir), record_video_size={"width": 1280, "height": 800}, reduced_motion="no-preference")
                    page = context.new_page()
                    page.goto(base + "/")
                    page.wait_for_timeout(1200)
                    for label in ("Projects", "Case studies", "Résumé", "Home"):
                        page.locator(".desktop-navigation").get_by_role("link", name=label, exact=True).click()
                        page.wait_for_timeout(1350)
                    context.close()
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
    print(f"PASS {engine}: {count} actual navigation transitions or reduced-motion fallbacks; history, keyboard, touch-sized layout and no-JS navigation")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=("chrome", "webkit"), required=True)
    parser.add_argument("--video-dir", type=Path)
    args = parser.parse_args()
    run(args.engine, args.video_dir)
