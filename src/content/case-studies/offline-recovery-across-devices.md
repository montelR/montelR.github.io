---
title: "Offline recovery across devices"
summary: "Job Tracker acceptance checked local persistence, explicit backup and divergent restore using synthetic records."
category: "Local-first recovery & acceptance"
status: "Released product · bounded physical acceptance"
order: 2
stack: ["Recovery testing","iPhone acceptance","Browser QA"]
---

## Problem

A local-first job-search workspace must survive a cold launch and support explicit transfer without silently losing applications, history or attachments. Backup/restore is a user action; it is not automatic cloud sync.

## My contribution

I directed the release and recovery criteria for synthetic records, explicit backup, divergent restore and observed post-restore state. Implementation and testing used AI coding assistants; physical iPhone actions and independent observations remain separately attributed.

## Evidence

In the documented December 26 physical iPhone acceptance, the owner performed a disconnected cold launch/edit and a divergent backup/restore. The synthetic workspace was two jobs and one document, changed to one job and zero documents, then restored to two jobs and one document. A re-export preserved job/history and the document SHA in the observed scope. Sentinel Dot independently inspected restored counts after reconnection; it did not observe the disconnected steps themselves.

Actual Mac and Windows hardware browser acceptance included applicable install/relaunch and backup transfer. Browser-network isolation in those checks does not prove physical desktop OS disconnection. The ordinary Windows install-menu and desktop OS-disconnect checks were waived, not passed.

## Result

The documented synthetic iPhone restore returned the intended two-job, one-document state, and the independently observed counts matched. The evidence supports this bounded workflow, not every device, every interruption or automatic synchronization.

## Scope

The real released interface is shown on the [Job Application Tracker project page](/projects/job-application-tracker/). No private records, activation details or customer data are included here.

[View Job Application Tracker](/projects/job-application-tracker/) · [Contact me](/contact/)
