# Blender product presentation — Audio Underlay

> Current revision: the original 13-angle oscillation documented below was replaced with the full 360-degree turntable. See [current Blender refinement](BLENDER_RELAY_CONSTELLATION_AND_TURNTABLE.md). The earlier verification is historical.

## Purpose

The portfolio itself demonstrates design and engineering craft. This experiment adds an original studio-rendered graphite phone to the Audio Underlay project detail page, using the existing public version 1.1 screenshot (`public/assets/audio-player.webp`) as the screen texture. The model is illustrative, not a specific device CAD model or a physical-device test. The original screenshot and the existing engineering evidence remain unchanged.

## Implementation

- Blender 4.5.17 LTS, Cycles, six CPU threads on the Windows desktop; sculpted rounded enclosure, inset buttons, glass edge, cyan/magenta area lighting, orthographic camera.
- Thirteen 720 × 820 RGBA views across a 36-degree yaw range, encoded as 302,184 bytes of WebP assets (24,714-byte static poster).
- Astro route-specific component. The native viewport scroll position selects a decoded frame; no GPU web viewer, new application dependency, autoplay, sticky takeover, scroll interception or network outside the portfolio.
- A static image is present without JavaScript. Reduced-motion and Save-Data visitors do not need the sequence. Work stops offscreen and on page hide. Existing content, links and evidence retained.

## Source and regeneration

Editable packed Blender file: `design/audio-underlay-device.blend`. Geometry and render source: `scripts/render_underlay_device.py`. From the repository root:

```sh
blender -b -t 6 --python scripts/render_underlay_device.py -- --output /path/to/render
python scripts/encode_underlay_device.py /path/to/render
```

The separate render-time Pillow dependency is not required by the website. Keep the approved screenshot's dimensions and content unchanged.

Reference: [Blender glTF export](https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html) supports interactive web models, but this design chooses pre-rendered images to avoid imposing a 3D runtime on visitors. The original site is still a static Astro site.

## Acceptance

Verify geometry and image legibility at desktop and representative mobile widths, actual frame changes on scroll, static behavior in reduced motion and without JS, no off-route device asset fetches, site link and test integrity, and no layout overflow. Browser emulation is not a physical-device test.

### Verified candidate (2026-12-29 ET)

- 43 existing unit/example tests, 20 static page routes and 434 internal links passed.
- 22 browser contexts passed across Chromium and WebKit at 320/390/768/1440 px, including 16 light/dark geometry, scroll reversal and axe scans, and six reduced-motion, JS-off and Save-Data checks.
- 13 unique frame requests in active motion contexts, one static poster request in each fallback context. Phone artwork moves from left to right angle with actual viewport progress; screen text and layout remain visible.
- Initial audit found Astro injected scoped component CSS into five other detail pages despite conditional rendering. Moved uniquely named CSS to the rendered component using `style is:inline` and reran the browser checks. All 35 unaffected live output files match byte-for-byte, including five other project details, shared CSS and the homepage. Only Audio Underlay detail HTML and 13 new frame assets are changed.
- Local browser captures checked at 390 and 1440 widths. No paid services, code-generation usage, physical-device assertion or production publication. The owner can authorize publication of this candidate after reviewing the design.
