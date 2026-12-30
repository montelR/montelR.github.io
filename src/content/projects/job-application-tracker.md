---
title: "Job Application Tracker"
summary: "Released local-first software for applications, interviews, follow-ups and saved postings."
category: "Released web application & recovery QA"
status: "Released product · local-first"
order: 2
stack: ["Web application","Offline-first","Backup & restore","Browser QA"]
---

## What it does

Job Application Tracker organizes applications, interview packets, follow-ups and saved postings in a local-first web app. It does not submit job applications automatically or guarantee an employment result. [Explore the public product overview](https://indigo-software-labs.5vc7gnjnk8.workers.dev/job-application-tracker/).

[Try a simplified interactive workflow with fictional data](/evaluation-lab/#job-tracker-demo).

<figure class="product-screen"><img src="/assets/jobs-today.webp" width="1280" height="877" loading="lazy" alt="Today dashboard with fictional follow-up tasks and application counts"/><figcaption>Published Today screen with fictional job-search data.</figcaption></figure>

<figure class="product-screen"><img src="/assets/jobs-packet.webp" width="1280" height="877" loading="lazy" alt="Fictional application packet with saved posting, next steps and document section"/><figcaption>Published application packet screen with fictional job and document details.</figcaption></figure>

<figure class="product-screen phone"><img src="/assets/jobs-mobile.webp" width="591" height="1280" loading="lazy" alt="Portrait Job Application Tracker screen with fictional application information"/><figcaption>Published standard portrait mobile screen, not a stretched Duo capture.</figcaption></figure>

## Recovery path

Local save → explicit backup export → restore into a separate device workspace. In the documented December 26 physical iPhone acceptance, a divergent restore moved from two jobs and one document to one job and none, then restored two jobs and one document. The owner performed the disconnected cold launch, edit and backup/restore steps; Sentinel Dot independently observed restored counts after reconnection. [Read the recovery case study](/case-studies/offline-recovery-across-devices/).

Mac and Windows isolated actual-hardware browser checks covered applicable installed and recovery flows. Browser network isolation is not the same as an actual desktop OS disconnection; ordinary Windows install-menu and desktop OS-disconnect checks were waived for the historical release.

## Scope and contribution

I direct project goals, architecture and release decisions and use AI coding assistants for implementation, debugging, testing and documentation. This product uses manual backup transfer rather than cloud synchronization.
