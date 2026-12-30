# Montel Rice | Engineering portfolio

Static Astro portfolio for IT support, software QA and automation work. It separates six years of paid enterprise healthcare IT support from independent engineering projects. Historical results, fictional demonstrations and published product interfaces are labeled by scope.

[Portfolio design rationale](docs/PORTFOLIO_DESIGN_RATIONALE.md) records the owner’s design goals, source-backed hiring guidance, visual system and verification criteria.

[Blender product showcase](docs/BLENDER_PRODUCT_SHOWCASE.md) documents the Audio Underlay device render, source model, web-optimized frame sequence and browser acceptance. [Blender architecture showcases](docs/BLENDER_ARCHITECTURE_SHOWCASES.md) documents the original exploded diagrams and their historical verification. [Current Relay constellation and phone entrance](docs/BLENDER_RELAY_CONSTELLATION_AND_TURNTABLE.md) records the owner-directed revisions, current sources and acceptance. [Sentinel Work command deck](docs/BLENDER_SENTINEL_WORK_COMMAND.md) documents the latest distinct workflow presentation and verification.

## Build and verify

Use Node 24 and Python 3. The existing examples need no paid API or service credentials.

```sh
npm ci
npm test
npm run build
python3 scripts/check_site.py
python3 scripts/check_resume.py
```

The browser QA fixture in [`examples/web_qa_regression`](examples/web_qa_regression/README.md) uses an isolated local Chromium session and pinned Python Playwright. With `pip install -r examples/web_qa_regression/requirements.txt` and system Chromium installed, run `python3 -B -m unittest discover -s examples/web_qa_regression -v`. `scripts/browser_acceptance.py` performs the local viewport, touch and optional axe sweep; see its `--help` output. It never submits the real contact form. The local verification helpers `scripts/check_contact_lab.py`, `scripts/check_motion.py`, and `scripts/check_firefox_zoom.py` exercise mocked contact, motion/static fallback and Firefox/reflow behavior. Install matching Playwright browser binaries first; `FIREFOX_PATH` can select an existing Firefox binary. `scripts/compare_home_performance.py` accepts an independently built baseline checkout path and reports local cold-run medians, not field performance.

Navigation uses native same-origin CSS View Transitions where supported. The header stays anchored, the desktop active indicator moves between links, and the page content fades and slides for up to 250 ms; reduced-motion and unsupported browsers retain ordinary document navigation. The underlying navigation has no client router or additional runtime dependency. A small progressive enhancement assigns native snapshot names to visible text runs only during a real document transition; the outgoing text wipes away and incoming text replaces it in staggered groups. No character scrambling, DOM text rewriting or hidden text is used. Header and form entry state stay independent. Names are removed on completion or interruption and the ordinary slide/fade remains when text snapshots are unsupported. Selecting a project card on the collection or home page adds one matched card-to-detail snapshot, expanding or contracting its geometry over 320 ms with the same project identity. Browser Back restores the originating card when visible; absent/off-screen counterparts and unrelated navigation keep the ordinary page motion. Text inside the shared card travels as one visual unit, while other visible copy retains its existing stagger.

Run `python3 scripts/check_navigation_motion.py --engine chrome` (installed Chrome in a disposable headed browser) and `python3 scripts/check_navigation_motion.py --engine webkit` for real link, keyboard, history, reduced-motion and no-JavaScript checks. The suite verifies coverage of visible main-text characters, actual snapshot animations and cleanup. Use `python3 scripts/check_project_motion.py --engine chrome` and `--engine webkit` for all six project cards, the three home gallery panels, history, direct and keyboard navigation and fallbacks. A minimal two-page native-transition control reproduced a headless Chromium rendering stall on the Intel Mac test environment; headed Chrome and WebKit completed normally. This is a test-environment limitation, not a demonstrated failure of ordinary Chrome navigation.

The seven case-study detail pages progressively accent the chapter in view with a visual reading rail and a one-time, restrained entry effect as new evidence enters the viewport. The text, links, and heading anchors remain fully available; there is no scroll interception, automatic scrolling, or hidden initial content. Reduced Motion disables the reveal and rail transitions. Run `python3 scripts/check_case_story_motion.py --engine chrome` and `--engine webkit` for the chapter rail, real evidence reveal, deep links, keyboard, viewport, light/dark and static fallback checks.

The HTML résumé and existing `Montel_Rice_Resume.pdf` use [`src/data-resume.json`](src/data-resume.json). Regenerate the PDF with `python3 scripts/build_resume.py` using ReportLab 4.4.9 and DejaVu Sans. The PDF is one page and extractable; it is not tagged. `scripts/check_resume.py` requires Poppler's `pdfinfo` and `pdftotext`.

Product images under `public/assets` are approved published screenshots with fictional data for the web apps; the Audio Underlay screen is public App Store 1.1. The sample QA PDF is a sanitized historical internal example with invented inventory data. No private product implementation or buyer records are included.

The Evaluation Lab also links to two interactive product workflows (fictional Job Tracker follow-up and simplified Ledger lot sales). Both operate entirely in page memory and provide static explanatory examples when JavaScript is unavailable; neither is the actual released product. Run `python3 scripts/check_product_demos.py --engine chrome` and `python3 scripts/check_product_demos.py --engine webkit` against the built site for keyboard/touch, motion, reset, no-JavaScript, and network-isolation checks.

Run `python3 scripts/check_portfolio_interactions.py --engine chrome` and `--engine webkit` for a combined project-to-demo-to-case-study journey, ordinary tab navigation, native transition cleanup, local demo state and chapter rail reduced-motion behavior.

The editorial project and evidence collections use the existing published screenshots and original conceptual SVG artwork. Run `python3 scripts/check_editorial.py --engine chrome` and `--engine webkit` to verify actual responsive card geometry, image dimensions, whole-card mouse/touch links, keyboard/no-JavaScript behavior, spotlight cleanup and one-time art entry.
