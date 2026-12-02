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
- An independent AI-assisted review reproduced the operation-count result and 100 passing targeted native tests, but identified additional failure paths requiring correction.

[Read the playback optimization case study](/case-studies/concurrent-audio-optimization/).

## Scope and contribution

I direct the project goals, architecture and release decisions, and work with AI coding assistants on implementation, debugging, testing and documentation. The optimization evidence concerns later development source, not the already distributed 1.1 binary. Physical-device acceptance of the playback changes remains pending.
