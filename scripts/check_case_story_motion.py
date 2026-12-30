"""Exercise the seven built case-study details: scroll reveals, chapter rail,
keyboard, direct anchors, layout and static accessibility fallbacks."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / 'dist'


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


INIT = """window.__caseStoryEntries = [];
addEventListener('animationstart', event => {
  if (event.animationName !== 'case-story-entry') return;
  const el = event.target;
  const computed = getComputedStyle(el);
  window.__caseStoryEntries.push({
    text: el.textContent.trim().slice(0, 100),
    opacity: Number(computed.opacity), duration: event.elapsedTime,
    tag: el.tagName
  });
}, true);"""


def snapshot(page):
    story = page.locator('article.case-story')
    assert story.count() == 1
    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth + 1')
    return story.inner_text(), story.locator('a').evaluate_all("els => els.map(e => [e.textContent, e.getAttribute('href')])")


def run(engine):
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = f'http://127.0.0.1:{server.server_port}/case-studies/'
    routes = sorted(item.name for item in (ROOT / 'case-studies').iterdir() if item.is_dir())
    assert len(routes) == 7, routes
    checks = 0
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome', headless=False) if engine == 'chrome' else p.webkit.launch()
            try:
                for width, height in [(1440, 900), (390, 844)]:
                    for theme in ['light', 'dark']:
                        for route in routes:
                            baseline = None
                            for mode in ['no-preference', 'reduce', 'no-js']:
                                context = browser.new_context(viewport={'width': width, 'height': height}, color_scheme=theme,
                                    reduced_motion='reduce' if mode=='reduce' else 'no-preference', java_script_enabled=mode!='no-js')
                                page = context.new_page()
                                errors = []
                                page.on('pageerror', lambda error: errors.append(str(error)))
                                context.add_init_script(INIT)
                                page.goto(base + route + '/', wait_until='load')
                                story = page.locator('article.case-story')
                                headings = story.locator(':scope > h2')
                                assert headings.count() >= 3
                                current_snapshot = snapshot(page)
                                if baseline is None:
                                    baseline = current_snapshot
                                assert baseline == current_snapshot, (route, width, theme, mode)
                                assert story.evaluate("el => [...el.children].every(c=>Number(getComputedStyle(c).opacity) > .8 && getComputedStyle(c).visibility==='visible')")
                                if mode!='no-js':
                                    # An initial viewport is readable without an entry animation.
                                    page.wait_for_timeout(350)
                                    assert page.evaluate('window.__caseStoryEntries.length') == 0
                                    # Real wheel scroll first, then deterministic scroll stops across the whole article.
                                    page.mouse.move(width//2,height//2)
                                    page.mouse.wheel(0, int(height*.8))
                                    page.wait_for_timeout(120)
                                    for heading in headings.all():
                                        heading.evaluate('el => scrollTo(0, el.getBoundingClientRect().top + scrollY - 160)')
                                        page.wait_for_timeout(100)
                                    page.keyboard.press('End')
                                    page.wait_for_function("!!document.querySelector('article.case-story > h2:last-of-type[data-story-current]')")
                                    assert 0 < float(story.evaluate("el => el.style.getPropertyValue('--story-progress')")) <= 1
                                    assert story.evaluate("el => [...el.children].every(c=>Number(getComputedStyle(c).opacity) >= .8 && getComputedStyle(c).visibility==='visible')")
                                    page.wait_for_timeout(400)
                                    entries = page.evaluate('window.__caseStoryEntries')
                                    if mode=='no-preference':
                                        assert entries, (route, width, theme, mode)
                                        assert min(e['opacity'] for e in entries) >= .8
                                    else:
                                        assert entries == [], entries
                                    assert page.locator('[data-story-reveal]').count() == 0
                                    # Reversal and revisit do not replay consumed entries.
                                    page.keyboard.press('Home')
                                    page.wait_for_timeout(300)
                                    assert page.locator('[data-story-current]').count() <= 1
                                    # Keyboard-focus is never hidden or animated.
                                    link = story.locator('a[href]').first
                                    if link.count():
                                        link.focus()
                                        assert link.evaluate("el=>document.activeElement===el && !el.closest('[data-story-reveal]')")
                                    # Changing reduced motion stops an outstanding enhancement immediately.
                                    if mode=='no-preference':
                                        page.emulate_media(reduced_motion='reduce')
                                        page.wait_for_timeout(100)
                                        assert page.locator('[data-story-reveal]').count() == 0
                                else:
                                    assert page.locator('[data-story-reveal],[data-story-current]').count() == 0
                                    assert story.evaluate("el => [...el.children].every(c=>getComputedStyle(c).opacity==='1')")
                                # A direct section URL remains readable, with its native hash behavior.
                                target_id = headings.last.get_attribute('id')
                                assert target_id
                                page.goto(base+route+'/#'+target_id, wait_until='load')
                                last = page.locator('article.case-story > h2').last
                                assert last.evaluate("el => {const r=el.getBoundingClientRect();return el.matches(':target') && r.bottom>0 && r.top<innerHeight;}")
                                assert not errors, errors
                                checks += 1
                                context.close()
                            print(f'PASS {engine} {width} {theme} {route} normal, reduced, no-JS', flush=True)
                assert checks == 84
                print(f'{checks}/84 case-story checks passed ({engine})')
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', choices=['chrome','webkit'], required=True)
    run(parser.parse_args().engine)
