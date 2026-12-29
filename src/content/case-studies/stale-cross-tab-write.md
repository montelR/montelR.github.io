---
title: "Preventing a stale cross-tab write"
summary: "A historical Ledger regression reproduced silent two-tab data loss; revision-aware invalidation protected newer metadata and stock."
category: "Data integrity & browser QA"
status: "Historical rc.6 correction · released product"
order: 1
stack: ["Regression testing","Revision guards","Browser automation"]
---

## Problem

At the historical rc.5 checkpoint, two tabs could edit the same synthetic inventory item. A refresh in one tab adopted the newer committed revision but kept older draft values. Saving that draft silently replaced a newer item name. Stock movement and reviewed notes were also part of the preservation regression. This is a historical observed defect, not a current-release defect report.

## My contribution

I directed reproduction of the interleaving and acceptance criteria for stale-draft invalidation, out-of-order read handling and exact preservation of the newer data. AI coding assistants supported implementation, debugging and verification.

## Evidence

The rc.6 correction invalidated a draft when the committed revision changed and ignored out-of-order completed reads. The same regression checked that the newer item name, reviewed notes and stock movement remained intact. At that checkpoint, 70/70 unit tests and 91/91 hosted browser cases across four OS configurations passed. These separate historical suites are not additive or claims about the later release.

The <a href="/assets/sample-qa-report.pdf" download="sample-qa-report.pdf">downloadable one-page sample QA report</a> is a sanitized historical internal finding using fictional inventory data. QA-001 records high severity, a two-tab reproduction, expected and observed behavior, historical resolution and retest. It is not a paid-client report or certification. The [public fictional browser regression example](https://github.com/montelR/montelR.github.io/tree/abf6249c12f1491a43972222ffd890a79cd7e57c/examples/web_qa_regression) demonstrates the principle with invented code and data; it is not product source or captured production evidence.

## Result

The historical corrected regression refused obsolete drafts and kept the newer metadata and stock. The published Ledger product provides the current public interface; this case does not claim the rc.6 suite was rerun against every later release.

## Scope

This account uses synthetic records and historical internal verification. The illustration on the homepage reconstructs the states conceptually. No buyer data or private application source is included.

[View Reseller Batch Ledger](/projects/reseller-batch-ledger/) · [Contact me](/contact/)
