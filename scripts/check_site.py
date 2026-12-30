from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import re

root = Path(__file__).resolve().parents[1] / "dist"
expected = {"/evaluation-lab/", "/", "/projects/", "/projects/sentinel-work/", "/projects/indigo-relay/", "/projects/sentinel/", "/projects/audio-underlay/", "/case-studies/", "/case-studies/agent-session-reliability/", "/case-studies/evaluation-release-gates/", "/case-studies/bounded-retrieval/", "/case-studies/observable-infrastructure/", "/case-studies/concurrent-audio-optimization/", "/case-studies/stale-cross-tab-write/", "/case-studies/offline-recovery-across-devices/", "/projects/reseller-batch-ledger/", "/projects/job-application-tracker/", "/about/", "/resume/", "/contact/"}
allowed_contact_links = {"https://www.linkedin.com/in/montel-rice-6b89a544b", "https://github.com/montelR"}
contact_links = set()
descriptions = set()
allowed_public_links = {
    "/projects/": {"https://github.com/montelR/montelR.github.io"},
    "/projects/reseller-batch-ledger/": {"https://indigo-software-labs.5vc7gnjnk8.workers.dev/reseller-batch-ledger/"},
    "/projects/job-application-tracker/": {"https://indigo-software-labs.5vc7gnjnk8.workers.dev/job-application-tracker/"},
    "/projects/audio-underlay/": {"https://apps.apple.com/us/app/audio-underlay/id6831832229"},
    "/case-studies/stale-cross-tab-write/": {"https://github.com/montelR/montelR.github.io/tree/abf6249c12f1491a43972222ffd890a79cd7e57c/examples/web_qa_regression"},
}

allowed_example_links = {
    "/case-studies/agent-session-reliability/": "https://github.com/montelR/montelR.github.io/tree/main/examples/session_handoff",
    "/case-studies/evaluation-release-gates/": "https://github.com/montelR/montelR.github.io/tree/main/examples/release_gate",
    "/case-studies/bounded-retrieval/": "https://github.com/montelR/montelR.github.io/tree/main/examples/bounded_retrieval",
    "/case-studies/observable-infrastructure/": "https://github.com/montelR/montelR.github.io/tree/main/examples/monitoring",
}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.downloads = []
        self.ids = set()
        self.h1 = 0
        self.main = 0
        self.robots = False
        self.lang = False
        self.nav = False
        self.in_primary_nav = False
        self.primary_nav_links = []
        self.in_article_contents = False
        self.article_contents_count = 0
        self.article_section_links = []
        self.h2_ids = []
        self.forms = []
        self.fields = {}
        self.canonical = []
        self.meta = {}
        self.images = []
    def handle_starttag(self, tag, attributes):
        a = dict(attributes)
        if 'id' in a: self.ids.add(a['id'])
        if tag == 'h1': self.h1 += 1
        if tag == 'meta': self.meta[a.get('property',a.get('name'))] = a.get('content')
        if tag == 'link' and a.get('rel') == 'canonical': self.canonical.append(a.get('href'))
        if tag == 'img': self.images.append(a)
        if tag == 'h2': self.h2_ids.append(a.get('id'))
        if tag == 'main': self.main += 1
        if tag == 'nav':
            self.nav = True
            self.in_primary_nav = a.get('aria-label') == 'Primary'
            self.in_article_contents = a.get('id') == 'article-contents'
            if self.in_article_contents:
                self.article_contents_count += 1
                assert a.get('aria-labelledby') == 'article-contents-label'
        if tag == 'form': self.forms.append(a)
        if tag in ('input', 'textarea') and a.get('name'): self.fields[a['name']] = a
        if tag == 'html': self.lang = a.get('lang') == 'en'
        if tag == 'meta' and a.get('name') == 'robots': self.robots = a.get('content','') == 'index, follow'
        if tag == 'a' and 'href' in a:
            self.links.append(a['href'])
            if self.in_article_contents: self.article_section_links.append(a['href'])
            if self.in_primary_nav: self.primary_nav_links.append((a['href'], a.get('aria-current')))
            if 'download' in a: self.downloads.append((a['href'], a['download']))
        if tag in ('script','img','link','iframe') and a.get('rel') != 'canonical' and a.get('src',a.get('href','')).startswith(('http:','https:','//')):
            raise AssertionError('external resource')

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_primary_nav = False
            self.in_article_contents = False

actual = {"/" + str(f.parent.relative_to(root)).replace(".", "", 1).strip("/") + ("/" if f.parent != root else "") for f in root.rglob("index.html")}
assert actual == expected, (actual, expected)
link_count = 0
for route in sorted(expected):
    f = root / route.strip("/") / "index.html"
    html = f.read_text()
    parser = Page()
    parser.feed(html)
    assert parser.h1 == 1 and parser.main == 1 and parser.nav and parser.lang and parser.robots, route
    canonical='https://montelr.github.io'+route
    assert parser.canonical == [canonical], (route, parser.canonical)
    assert all(parser.meta.get(k) for k in ('description','og:title','og:description','og:url','og:image','og:image:alt','twitter:card')), route
    assert parser.meta['og:url'] == canonical and parser.meta['og:image'] == 'https://montelr.github.io/assets/montel-rice-share.png', route
    assert parser.meta['description'] not in descriptions, (route, parser.meta['description'])
    descriptions.add(parser.meta['description'])
    assert parser.meta['twitter:card'] == 'summary_large_image', route
    for img in parser.images:
        assert img.get('alt') and img.get('width') and img.get('height'), (route,img)
        assert img['src'].startswith('/') and (root/img['src'].lstrip('/')).exists(), (route,img)
    assert "main" in parser.ids, route
    assert parser.primary_nav_links == [(link, "page" if link == route else "location" if link != "/" and route.startswith(link) else None) for link in ("/", "/about/", "/projects/", "/case-studies/", "/evaluation-lab/", "/resume/", "/contact/")], route
    expected_downloads = {"/": [("/Montel_Rice_Resume.pdf", "Montel_Rice_Resume.pdf")],
                          "/resume/": [("/Montel_Rice_Resume.pdf", "Montel_Rice_Resume.pdf")],
                          "/case-studies/stale-cross-tab-write/": [("/assets/sample-qa-report.pdf", "sample-qa-report.pdf")]}
    assert parser.downloads == expected_downloads.get(route, []), route
    if route in ("/case-studies/concurrent-audio-optimization/", "/case-studies/stale-cross-tab-write/", "/case-studies/offline-recovery-across-devices/"):
        assert parser.article_contents_count == 1, route
        assert "article-contents-label" in parser.ids, route
        assert len(parser.h2_ids) >= (9 if route == "/case-studies/concurrent-audio-optimization/" else 5) and all(parser.h2_ids), route
        assert len(set(parser.h2_ids)) == len(parser.h2_ids), route
        assert parser.article_section_links == ["#" + heading for heading in parser.h2_ids], route
        assert parser.links.count("#article-contents") == 1, route
    else:
        assert parser.article_contents_count == 0 and not parser.article_section_links, route
    if route == "/contact/":
        assert len(parser.forms) == 1
        assert parser.forms[0].get("action") == "https://api.web3forms.com/submit"
        assert parser.forms[0].get("method", "").lower() == "post"
        assert re.fullmatch(r"[0-9a-f-]{36}", parser.fields["access_key"]["value"])
        assert parser.fields["access_key"]["type"] == "hidden"
        assert parser.fields["email"]["type"] == "email"
        assert all("required" in parser.fields[k] for k in ("email", "subject", "message"))
        assert "hidden" in parser.fields["botcheck"]
        assert not re.search(r"mailto:|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", html.replace("you@example.com", ""))
    else:
        assert not parser.forms
    assert "Engineering portfolio" in html, route
    if route in ("/projects/indigo-relay/", "/projects/sentinel/", "/projects/sentinel-work/", "/projects/audio-underlay/"):
        assert "I direct the project goals, architecture and release decisions, and work with AI coding assistants on implementation, debugging, testing and documentation." in html, route
    assert not re.search(r'(?i)(https?://docs\.google\.com/|/home/[^/]+/|-----BEGIN [A-Z ]*PRIVATE KEY-----|sk-proj-)', html), route
    expected_example = allowed_example_links.get(route)
    if expected_example:
        assert parser.links.count(expected_example) == 1, (route, expected_example)
    for href in parser.links:
        u = urlsplit(href)
        if u.scheme or u.netloc:
            if expected_example and href == expected_example:
                continue
            if route == "/contact/":
                assert href in allowed_contact_links, (route,href)
                contact_links.add(href)
            else: assert href in allowed_public_links.get(route,set()), (route,href)
            continue
        assert not u.scheme and not u.netloc, (route, href)
        if u.path:
            assert u.path in expected or u.path == "/Montel_Rice_Resume.pdf" or (route == "/case-studies/stale-cross-tab-write/" and u.path == "/assets/sample-qa-report.pdf"), (route, href)
        if u.fragment:
            if not u.path:
                destination = parser
            else:
                assert u.path in expected, (route, href)
                destination = Page()
                destination.feed((root / u.path.strip("/") / "index.html").read_text())
            assert u.fragment in destination.ids, (route, href)
        link_count += 1
assert contact_links == allowed_contact_links, contact_links
assert "Allow: /" in (root / "robots.txt").read_text()
assert (root / "favicon.svg").exists()
assert sorted(p.relative_to(root).as_posix() for p in root.rglob("*.pdf")) == ["Montel_Rice_Resume.pdf","assets/sample-qa-report.pdf"]
assert (root / "assets/sample-qa-report.pdf").read_bytes().startswith(b"%PDF-")
from hashlib import sha256
assert sha256((root / "assets/sample-qa-report.pdf").read_bytes()).hexdigest() == "8d5eae73db82e385a85019752841c0efb4e2ca7a8c7123a0de8d84beb85398bc"
assert (root / "assets/montel-rice-share.png").exists()
sitemap=(root / "sitemap.xml").read_text()
assert sitemap.count("<url>") == len(expected)
assert all(f"<loc>https://montelr.github.io{route}</loc>" in sitemap for route in expected)
assert "404" not in sitemap
not_found=Page();not_found.feed((root / "404.html").read_text())
assert not_found.meta['robots'] == 'noindex, follow' and not_found.h1 == 1 and not_found.main == 1
assert all(link in not_found.links for link in ('/','/projects/','/contact/'))
assert "Sitemap: https://montelr.github.io/sitemap.xml" in (root / "robots.txt").read_text()
assert (root / "Montel_Rice_Resume.pdf").read_bytes().startswith(b"%PDF-")
print(f"PASS: {len(expected)} routes, {link_count} internal links, heading/landmark/metadata checks, privacy and downloads, approved external links, sitemap and section navigation")
