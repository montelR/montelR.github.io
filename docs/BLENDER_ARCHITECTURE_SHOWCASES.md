# Blender architecture showcases — Indigo Relay and Sentinel Work

> Current presentation: both original exploded stacks are historical. See the [Sentinel Work command deck](BLENDER_SENTINEL_WORK_COMMAND.md) and [Relay constellation](BLENDER_RELAY_CONSTELLATION_AND_TURNTABLE.md). The original sources are retained for reproducibility, not used on the site.

> Current revision: the Indigo Relay stack documented below was superseded by the [holographic constellation map](BLENDER_RELAY_CONSTELLATION_AND_TURNTABLE.md). Sentinel Work retains its original stack. The original two-project evidence remains historical; the current architecture encoder outputs Sentinel Work only.

Updated: 2026-12-29 ET | Status: local design and verification candidate

## Purpose

Create a distinctive, understandable visual explanation of the engineering project. The diagrams are original conceptual models, not diagrams of private implementation, live topology, actual service endpoints, or a production security guarantee.

## Information model

| Layer | Indigo Relay | Sentinel Work |
|---|---|---|
| 01 | Authorized scope | Browser state |
| 02 | Bounded request | Verified inputs |
| 03 | Verified snapshot | Human review |
| 04 | Targeted evidence | Evidence and outcome |

The Indigo Relay model is based on the existing project description and [documented bounded retrieval case study](../src/content/case-studies/bounded-retrieval.md): bounded requests grouped through provider adapters, fresh revision-verified snapshots and exact returned bytes. Sentinel Work is based on its project description and [authorization-boundary case study](../src/content/case-studies/agent-session-reliability.md): browser state, required evidence, separate continuation authority and observed outcomes. The models simplify the relationship between layers for teaching; they do not imply a real stack of hardware.

## Design and implementation

Blender 4.5.17 LTS, Cycles CPU. Four original beveled graphite plates per model; individual numbered edges, colored index bands, rounded alignment contacts, icon geometry and visual alignment guides. Studio lighting, orthographic view; 9 frames per project. The progressive enhancement changes the vertical separation of the plates based on ordinary viewport scrolling; reverse scrolling returns toward the compact state. The fully expanded static view and accessible ordered list remain available without JavaScript, with reduced motion, or when Save-Data is indicated. Existing project content and evidence are retained. No runtime 3D engine, external network dependency, scroll capture or controls required to access the content.

## Reproduction

Editable source scenes: design/indigo-relay-architecture.blend and design/sentinel-work-architecture.blend. Source scripts: scripts/render_architecture_showcase.py and scripts/encode_architecture_showcase.py.

From the repository root:

    blender -b -t 6 --python scripts/render_architecture_showcase.py -- --output /path/to/render
    python scripts/encode_architecture_showcase.py /path/to/render

Pillow is required only for asset preparation, not site runtime. Asset output is stored inside public/assets/architecture. Each project requests only its own sequence when near the viewport. The animation is deliberately decorative; the ordered descriptions are never dependent on the animation.

## Acceptance

Inspect compact and exploded geometry, responsive layouts, frame movement and reversal, route isolation, accessibility and fallbacks. Distinguish browser viewport testing from physical-device acceptance. No production deployment until separately authorized.

### Verified candidate (2026-12-29 ET)

- Indigo Relay: 9 WebP RGBA views, 306,376 bytes total; static expanded poster 44,350 bytes. Sentinel Work: 9 views, 316,184 bytes total; static poster 44,672 bytes. No asset request from the other project.
- Full existing suite: 43 unit/example tests; 20 routes, 436 internal links and existing privacy/link/metadata checks passed. Of 49 prior draft files, 47 are byte-identical, only the two project detail HTML outputs differ, and 18 new frames were added. The Audio Underlay showcase is preserved exactly.
- All 44 local browser contexts passed: 32 combinations of two engines (Chromium/WebKit), two projects, four viewport widths (320/390/768/1440) and two color schemes. Geometry, actual settled scroll expansion/reversal, exact frame requests, content, no overflow and scoped axe scans passed. 12 additional static fallback contexts (reduced motion, no JS, Save-Data) passed with one poster request each.
- Initial browser check sampled a transient frame and tried an unreachable scroll coordinate in taller viewports; the test was corrected to clamp against actual document scroll bounds, wait for real settled coordinates and independently compute the expected frame. No application change required.
- Visually inspected final 390 and 1440 browser captures, and compact/expanded Blender renders. No physical-device acceptance, live implementation inspection, production change, paid services or Codex usage.
