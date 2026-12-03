---
title: "Beyond passing tests: optimizing concurrent audio playback"
summary: "Replaced periodic playback polling with event-driven waits, reproduced race conditions through independent AI-assisted reviews, and maintained release boundaries despite passing automated tests."
category: "Performance optimization & concurrency"
status: "Independent AI-assisted acceptance · owner-reported device completion"
order: 5
stack: ["Swift","AVFoundation","Swift concurrency","XCTest","Regression testing"]
---

## The engineering problem

Audio Underlay is a published native iOS audio application. A structured 19-finding optimization audit identified playback startup and seek paths that checked state every 50 milliseconds, even when the playback adapters could provide completion events. Cancellation could also be swallowed or delay later commands.

## My role

I direct project goals, architecture and release decisions, and work with AI coding assistants on implementation, debugging, testing and documentation. I separated implementation from independent AI-assisted review, required reproducible failures before corrections, and retained explicit verification boundaries.

## Investigation and design

The initial implementation replaced periodic waits with existing playback events, cancellation-aware waiters and bounded deadlines. Playback and seek revisions protect against superseded callbacks; shared work can finish without allowing cancelled callers to publish obsolete results. The design distinguishes session activation from confirmed playback.

Eight paired playback regression tests initially passed four and failed four on the original implementation; all eight passed after the first correction. Separate shared-worker tests also reproduced cancellation problems before correction.

## Measured results

Six equivalent controlled native workloads compared the original and corrected playback paths. The December 2 corrective checkpoint recorded:

| Workload | Polling iterations before → after |
| --- | ---: |
| Playback event at 180 ms | 5 → 0 |
| Startup cancellation at 120 ms | 20 → 0 |
| Startup timeout at 200 ms | 4 → 0 |
| Seek completion at 180 ms | 5 → 0 |
| Seek cancellation at 120 ms | 4 → 0 |
| Pre-cancelled while already playing | 0 → 0 |
| Total | 38 → 0 |

This is a 100% reduction in polling iterations for the measured workloads, not a measured reduction in CPU usage, energy consumption or physical-device latency.

At the reviewed checkpoint (`4118027`), 83 targeted native tests and 17 audio-session tests passed. Generic iOS arm64 build-for-testing also passed in the implementation verification. A separate AI-assisted review reproduced the 100 passing native tests and 38-to-zero polling result.

## Why passing tests initially were not enough

Passing the automated suite did not establish complete concurrency correctness. Additional controlled tests identified three remaining paths:

- A Previous-track restart could report failure before delayed session activation subsequently started audio.
- A timed-out warm resume could deactivate the session needed for a subsequent retry, a regression introduced by the first correction.
- An in-app selection could supersede a suspended widget lookup without promptly releasing the shared command gate.

The independent review returned CHANGES REQUIRED. The subsequent corrective pass added revision-guarded retirement for navigation timeouts, preserved warm sessions for retry and released superseded provider waits without discarding useful shared work.

A further review exposed an error-ownership defect: temporary adapter pauses could clear the playing and waiting indicators while a valid Play request still existed. A failed Previous command could then publish an obsolete error against that request. The final correction used the existing playback-request ownership flag rather than transient playback indicators to decide whether shared errors could be published. This preserved genuine engine diagnostics and avoided clearing errors after recovery merely to hide the defect.

## Final corrective checkpoint

The December 2 implementation record at `728a555` documents:

- 108 passing repository native test methods and four passing external boundary methods (112/112 total).
- 38 → 0 polling iterations retained across the six controlled workloads.
- Successful generic iOS arm64 build-for-testing.
- Subsequent independent AI-assisted code acceptance, as reported by the owner.

The owner subsequently reported completing the physical iPhone acceptance step and authorized closure of finding #11. The subsequent canonical project record documents eight owner-reported iPhone checks and closure. The exact installed artifact was not independently captured for that finding; the portfolio did not inspect physical-device logs or establish a later App Store release.

The work distinguishes pre-existing defects from introduced regressions and preserves the original measurement denominator.

## Follow-on optimization: superseded image and library work

Finding #12 extended the same concurrency principles to widget photos, selected artwork and library ordering. The baseline (`736f2b7`) reproduced eight failed assertions in three controlled tests. Older photo requests could overwrite newer selections or restore removed pictures, while cancelled workers could continue unnecessary derivation.

The correction (`1b4991b`) introduced editor-local task and generation ownership, cancellation forwarding and cooperative checkpoints between expensive stages. It retained the latest-result guard and useful shared work, and avoided redundant derivation when input returned to the published snapshot.

| Controlled operation | Before → after |
| --- | ---: |
| Photo preparation calls | 3 → 1 |
| Stale photo publications | 2 → 0 |
| Library ordering stages | 4 → 2 |
| Redundant derivation on reverted input | 1 → 0 |

Nine new repository test methods covered 11 parameterized cases. The final native run passed 154/154 methods (150 repository methods plus four retained external boundary methods), and the generic iOS arm64 test build succeeded. An earlier aggregate run encountered an intermittent warm-resume failure; the isolated rerun and final aggregate passed. The intermittent result remains a follow-up, not proof of a fully resolved defect.

A subsequent owner-reported physical acceptance session used the development build on an iPhone 16 Pro Max. Before installation, app data was backed up; 63/63 backed-up files were reported present with matching sizes afterward. The owner accepted 11/11 checklist items, including Home Screen widget appearance and playback, artwork switching, Music Library permission revocation and restoration, and warm-resume playback. One item, removal during photo processing, was accepted by the owner without observing the actual overlap because processing completed too quickly. No device defects were reported. The subsequent canonical project record documents Codex ACCEPT WITH FOLLOW-UP and owner closure of this finding.

These results are scoped operation counts and acceptance observations, not measurements of device CPU, memory, battery or latency. The later development changes are not established as distributed App Store updates.

## Follow-on optimization: concurrent entitlement refreshes

Finding #13 investigated overlapping StoreKit entitlement refreshes triggered by application startup, foregrounding and transaction reconciliation. In a controlled baseline reproduction, a newer scan granted Lifetime access, then an older scan completed and incorrectly replaced that result with Monthly access.

The correction centralized refresh ownership in a shared worker with a monotonically increasing request generation. The worker discards superseded snapshots and performs a follow-up scan for requests arriving during an active scan. It preserves fail-closed startup, verified-current-entitlement checks, revocation exclusion, recognized product identifiers and Lifetime precedence.

| Controlled workload | Before → after |
| --- | ---: |
| Entitlement scans for nine refresh requests | 9 → 2 |

The matched burst therefore required approximately **78% fewer scans**. This is an operation-count result, not measured device latency, battery consumption or CPU usage.

The final implementation checkpoint (`c716065`) recorded 165 passing native tests across 20 suites and a successful generic iOS arm64 build-for-testing. An independent AI-assisted review of the exact snapshot passed 13 tests/probes, reproduced the nine-to-two scan count, verified rejection of successive obsolete snapshots and confirmed a subsequent request starts a fresh worker. The reviewer inspected the aggregate and compilation logs rather than rerunning those entire suites; these counts must not be added together.

**Disposition:** ACCEPT WITH FOLLOW-UP; no blocking implementation defect identified. The owner closed the finding in documentation commit `bff4e7d`. The bundled StoreKit lifecycle test compiled but did not complete in the native harness. Actual monthly expiry, Lifetime refunds, transaction-update delivery and finishing, direct purchase/Restore entry-point coverage and teardown during an active refresh remain follow-ups. Cancelled callers still await the shared worker; continuous requests can defer publication, although production starvation was not established. Closure does not imply end-to-end StoreKit acceptance.

At this historical checkpoint, 13 of 19 original audit findings were implemented, including all four high-priority findings. The test suites at successive checkpoints overlap and must not be summed.

## Engineering lesson

Performance optimization requires more than removing repeated operations. Event ownership, cancellation, retries, timeouts and asynchronous state transitions must remain correct under competing commands. A passing suite is evidence of tested conditions, not permission to promote a build.

The reported native harness used controlled platform shims; generic iOS compilation is not physical-device acceptance. These are documented historical development results, not a new portfolio test run, independent human audit, or claim that the changes shipped in version 1.1.

[Audio Underlay project](/projects/audio-underlay/).
