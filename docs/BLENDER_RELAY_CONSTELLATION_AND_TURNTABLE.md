# Blender refinement — Relay constellation and Audio Underlay phone presentation

Owner direction: the Indigo Relay and Sentinel Work artwork was too similar; Relay should evoke an interconnected holographic galaxy navigation map rather than the exploded stack. The original Audio Underlay motion read as rocking side-to-side instead of rotation.

## Indigo Relay constellation

Original 3D orbital constellation designed and rendered in Blender, inspired by the general holographic navigation aesthetic of the Normandy galaxy map in Mass Effect. Reference for visual vocabulary only: [Mass Effect Legendary Edition review](https://www.qualbert.com/reviews/mass-effect-1-legendary-edition-pc-review/) and [Normandy bridge projection reference](https://www.senscritique.com/jeuvideo/Mass_Effect/134618). No game screenshots, meshes, textures, logo, UI, music, or proprietary assets are embedded in the website or scene.

The four visible destinations implement the same public-safe conceptual workflow already described by the existing project/case study: authorized scope → bounded request through gateway → fresh revision-verified snapshot → targeted evidence. Orbital rings, stars and moving pulses are explanatory visual art, not telemetry, infrastructure topology or physical network links. The accessible HTML route index provides the actual meaning. Sentinel Work retains its distinctive vertical stack.

Blender source: design/indigo-relay-constellation.blend. Script: scripts/render_relay_constellation.py. Thirteen 900×760 still views pivot the camera over 30 degrees and illustrate a traveling pulse along each logical route. The standalone dark route console uses only its own asset sequence, including a static centered view for reduced motion, Save-Data or no-JavaScript. Old Relay stacked renders remain in the historical release; the public stack assets are superseded by this scene.

## Audio Underlay full turntable (prior presentation)

The phone now rotates around the vertical axis through a full revolution rather than oscillating from side to side. The original public 1.1 screenshot remains unchanged. A generic illustrative graphite rear enclosure, camera island, two lenses and original audio-wave inlay complete the 3D model. The front view returns at the end of each full rotation. This is a conceptual product presentation, not a particular commercial handset CAD model.

Blender source: design/audio-underlay-device.blend. Script: scripts/render_underlay_device.py. Thirty-six 720×820 transparent views are separated by ten degrees. Frame zero is both front and final orientation; no duplicate 360° frame.

For mobile performance, the sequence requests the current view and nearest neighbors, with at most eight retained decoded image references and at most three in-flight decodes. No continuous offscreen render loop or import of an interactive 3D engine. Scroll direction is reversible, with the full turn completed while the device is still partly visible. Motion-disabled and no-JS visitors see the front screen.

## Reproduction

Use Blender 4.5 LTS and the asset preparation encoders from repository root:

    blender -b -t 6 --python scripts/render_relay_constellation.py -- --output /path/to/relay-frames
    python scripts/encode_relay_constellation.py /path/to/relay-frames
    blender -b -t 6 --python scripts/render_underlay_device.py -- --output /path/to/phone-frames
    python scripts/encode_underlay_device.py /path/to/phone-frames

The Pillow asset encoders do not run in the website. Existing static Astro architecture and unrelated page behavior remain intact.

## Acceptance

Inspect front, profile, rear and return-to-front renders; compare orbital art across camera views. Verify actual scroll positions including 90°, 180°, 270°, 360° and reverse, and test the static fallback, route isolation, layout, accessibility and live-file preservation. Browser viewports do not constitute physical-device testing. Publication remains subject to owner approval.

### Verified revision (2026-12-29 ET)

- Relay: 13 compressed views, 943,578 bytes total, 73,036-byte centered poster. Phone: 36 transparent views, 535,020 bytes total, 23,648-byte front poster. Both use on-demand neighboring frames instead of requiring a full upfront transfer; Relay retains up to seven decoded references, phone eight, both up to three concurrent image decodes.
- The phone source renders show the front, both physical side profiles and complete rear. Browser scroll at 0%, 25%, 50%, 75%, and 100% verified frame 00, 09, 18, 27, and 00 respectively, then reverse to 18 and 00. No automatic loop; no extra button or scroll hijacking.
- All 44 revised Chromium/WebKit contexts passed: 32 viewport/theme/geometry/actual scroll/fallback-transition/scoped axe checks and 12 static-mode contexts. The unchanged Sentinel Work animation passed 22 additional browser contexts. Full baseline suite 43 tests, 20 routes and 436 links passed.
- Compared with the prior 67-file live build, 43 outputs remain byte-identical, 9 obsolete Relay stack frames were removed, 13 phone frames replaced, two project HTML outputs changed, and 36 new files added. The previous Relay artwork remains preserved in the prior Git revision and editable scene. Sentinel Work is unchanged.
- Visual review: corrected overly bright starfield and displaced labels; inspected map extrema and all phone-quarter render orientations, and 390/1440 browser screenshots. No production change, no paid services, no Codex usage; no physical device acceptance.

### Interactive node refinement (2026-12-29 ET)

Owner requested that the Relay artwork move with scrolling, that each node select the corresponding side explanation when clicked, and that the highlight phase in like cosmic light behind the card. The original 13 views are retained. Scroll progress now traverses the full 30-degree orbit while the artwork remains visible, and reverses with scrolling; it never alters the selected route. Each native button tracks its corresponding Blender world-space center projected through the actual per-frame orthographic camera. The node and matching card illuminate in the same color; a restrained radial light phases in over 520 ms with a 650 ms expansion, then fades when another node is selected. Tap, pointer and keyboard selection are equivalent. Each target provides at least 44 CSS pixels, has a descriptive accessible name and pressed state, and references the existing explanation. A selection status below the artwork also identifies the current route on smaller screens. Reduced motion disables the transition but preserves selection; Save-Data uses only the poster and preserves selection; no-JavaScript keeps the original explanatory list with no inactive controls.

Verification: all 52 coordinate projections coincide with luminous Blender cores (run `python scripts/check_relay_node_alignment.py` after building, with Pillow installed). The existing revised 44-context Chromium/WebKit suite passed again, including all four map nodes, keyboard selection, reversal with selection preserved, all 32 viewport/theme/scoped axe checks, and static fallback selection. All 43 example/unit checks and 20 routes/436 links passed. Actual browser screenshots and a silent GIF were inspected. Compared with the preceding candidate, 93/94 generated outputs are byte-identical; only the Relay page HTML changed. No new website dependency, no re-rendering required, no production publication or physical-device testing.

### Portfolio project-list artwork (2026-12-29 ET)

The owner requested the same constellation render on the Indigo Relay project listing. The shared Relay project card on both the Projects index and the home engineering list now uses the existing frame-06 WebP as the image background, with responsive framing, a restrained dark gradient and the original route caption. The earlier generic Relay diagram is removed from this card only. The semantic title link retains the existing full-card hit area; both the card art and title navigate to the same project page. No extra frame sequence, dependency or asset is introduced.

Verified 32 Chromium/WebKit contexts across home and Projects pages, four viewport widths, light/dark, scoped axe, actual click at the image center, single poster request, and successful destination navigation. All 43 existing tests, 20 routes/436 links and 52 projected node checks passed. Only home and Projects index HTML changed; 92/94 output files remain byte-identical, including the Relay detail and phone pages. No production deployment in this candidate.

### Reciprocal route selection (2026-12-29 ET)

The owner clarified that the route information cards inside the Relay project must also be clickable. Each existing route card now has a native button covering the entire card, with an accessible label, description, visible keyboard focus, and pressed state. Card clicks select the corresponding glowing map node; map node clicks select the corresponding card. The same single selection state controls both sets of buttons and the existing cosmic-light fade. Clicking a card does not trigger a scroll jump or restart the orbital motion. No-JavaScript retains all text and hides inactive buttons; reduced-motion and Save-Data still support the reciprocal selection.

All 44 revised Chromium/WebKit contexts passed with the additional card pointer/keyboard and node-to-card/card-to-node assertions, scoped axe scans, reversals, and static fallbacks. Actual WebKit screenshot confirmed purple 01 glow at both the card and node after clicking the information card. The earlier 32 project-list contexts and 43 unit/example tests passed; 20 routes/436 links and 52 projected centers reverified. The combined candidate changes only three HTML pages (home, Projects list and Relay detail); 91 of 94 outputs remain byte-identical. No new asset, dependency, production change or expense.


### Rear-to-front Audio Underlay entrance (2026-12-29 ET)

The owner requested that the phone start backwards and turn to face the visitor by the time they scroll to it, rather than continuing a full revolution. The preserved Blender source still contains all 36 original ten-degree views. The new presentation traverses frames 18 (rear) → 09 (actual side) → 00 (front) in decreasing order. Movement starts as the artwork enters the lower viewport; it ends when the device center reaches about 55% of the viewport height, then holds the official app screen in view for the rest of the downward scroll. Reverse scrolling reverses the entrance. Normal motion initializes the correct frame for the current scroll position; no-JavaScript, Save-Data and reduced motion retain the front poster. Only frames 00–18 are requested, with the existing bounded decode and near-viewport scheduling retained. No new rendering or dependency is required.

The actual mobile browser scroll was captured in a silent preview. All 44 detailed browser contexts passed, including rear, side, front, two later downward scroll positions that remain front-facing, reverse, and static modes; all 32 card contexts, 43 existing tests, 20 routes/436 links, and 52 node projections passed. Against the preceding unpublished candidate 93/94 outputs are byte-identical, with only the Audio Underlay detail changing. Combined with the Relay refinements, only four HTML pages differ from live main. No production change, physical-device verification or expense.
