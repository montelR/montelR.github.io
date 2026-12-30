---
title: "Reseller Batch Ledger"
summary: "Released local-first web software for inventory, batch costs, sales and profit records."
category: "Released web application & software QA"
status: "Released product · local-first"
order: 1
stack: ["Web application","Offline-first","Inventory","Regression testing"]
---

## What it does

Reseller Batch Ledger helps bulk-lot resellers track inventory, allocation of batch costs, stock movements, sales and profit. The screenshots below are approved public product screens with fictional example data. This page describes independent product work; it is not a checkout page.

[Explore the public product overview](https://indigo-software-labs.5vc7gnjnk8.workers.dev/reseller-batch-ledger/).

[Try a simplified interactive workflow with fictional data](/evaluation-lab/#reseller-ledger-demo).

<figure class="product-screen"><img src="/assets/ledger-dashboard.webp" width="1280" height="640" loading="lazy" alt="Ledger dashboard with fictional financial totals, recent activity and inventory navigation"/><figcaption>Published dashboard screen with fictional example data.</figcaption></figure>

<figure class="product-screen"><img src="/assets/ledger-allocation.webp" width="1280" height="640" loading="lazy" alt="Ledger batch-cost allocation screen with fictional item quantities and assigned costs"/><figcaption>Published allocation screen with fictional example data.</figcaption></figure>

## Data integrity investigation

A historical rc.5 regression reproduced a two-tab stale form overwrite: a refresh adopted a newer committed revision while the existing draft kept older values. The rc.6 correction invalidated stale drafts and ignored out-of-order completed reads. The same regression then preserved a newer item name, reviewed notes and stock movement. [Read the case study](/case-studies/stale-cross-tab-write/).

At the historical rc.6 checkpoint, 70/70 unit tests and 91/91 hosted browser cases across four OS configurations passed. These are separate suites and do not establish later-release coverage.

## Scope and contribution

I direct project goals, architecture and release decisions and use AI coding assistants for implementation, debugging, testing and documentation. The linked public product overview is the appropriate place for product details.
