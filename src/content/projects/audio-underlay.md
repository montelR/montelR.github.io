---
title: "Audio Underlay"
summary: "A published native iOS audio application with an ongoing, evidence-driven performance and reliability optimization program."
category: "iOS development & software reliability"
status: "Published application · active optimization"
order: 4
stack: ["Swift","SwiftUI","AVFoundation","XCTest","Concurrency"]
---

## Purpose

Audio Underlay plays imported audio and eligible on-device Music Library tracks alongside other application audio, subject to iOS audio-session and route behavior. The app includes playback, queues, playlists, saved preferences and system media controls. Version 1.1 was published on November 18, 2026.

## Engineering approach

A structured 19-finding audit covers unnecessary work, state consistency, cancellation and reliability. Development uses controlled reproductions, narrowly scoped changes, regression tests, paired operation-count measurements and separate AI-assisted reviews before release decisions.

## Selected evidence

- Four high-priority audit findings were owner-closed at a November checkpoint, with deferred device checks documented.
- A December 2 playback optimization checkpoint reduced polling iterations from 38 to zero across six controlled workloads.
- The final corrective checkpoint (`728a555`) passed 112 native test methods (108 repository methods and four external boundary methods), retained the 38-to-zero polling result and passed generic iOS arm64 compilation. The subsequent independent AI-assisted review accepted the correction.

- Finding #12 (`1b4991b`) reduced photo preparation calls from 3 to 1, stale photo publications from 2 to 0 and library ordering stages from 4 to 2 in controlled workloads. The final native run passed 154/154 methods; the generic iOS build passed. The owner accepted all 11 physical checklist items, including one accepted without observing an in-flight removal. The subsequent independent AI-assisted review was accepted with follow-up, and the finding was owner-closed.

- Finding #13 (`c716065`, closure `bff4e7d`) serialized entitlement refreshes, preventing obsolete snapshots from overwriting newer access state and reducing nine controlled requests from nine scans to two (78% fewer). The native aggregate passed 165/165 tests across 20 suites; 13 independent tests/probes passed. The finding was owner-closed with StoreKit runtime and listener follow-ups retained.

[View public App Store version 1.1](https://apps.apple.com/us/app/audio-underlay/id6831832229).

<figure class="product-screen phone"><img src="/assets/audio-player.webp" width="637" height="1380" loading="lazy" alt="Published Audio Underlay version 1.1 player screen"/><figcaption>Official public version 1.1 player screen. The later optimization results below concern development source.</figcaption></figure>

[Read the optimization case study](/case-studies/concurrent-audio-optimization/).

## Scope and contribution

I direct the project goals, architecture and release decisions, and work with AI coding assistants on implementation, debugging, testing and documentation. The optimization evidence concerns later development source, not the already distributed 1.1 binary. The owner subsequently reported completing physical iPhone acceptance and authorized closure of finding #11. The engineering records document owner closure of findings #11–#13; device test logs were not independently inspected for this portfolio. At the December 2 closure checkpoint, 13 of 19 audit findings were implemented, including all four high-priority findings.
