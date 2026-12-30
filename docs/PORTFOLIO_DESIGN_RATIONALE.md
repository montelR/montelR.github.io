# Portfolio Design Rationale

Updated: 2026-12-29 ET | Status: review candidate; live release separately authorized

## Purpose

The portfolio itself is an engineering and design project. It should communicate technical skill through the experience of using it, as well as through the projects and evidence it contains. The owner wants a distinctive, modern, visually compelling website with simple navigation and evidence-first storytelling. It serves recruiters, hiring managers and technical reviewers for IT support, software QA, software development and automation roles, not only visual-design hiring.

**Design principle:** impress through craft, clarity, accessibility and verified function. A stylish layout is valuable when it improves comprehension rather than obscuring work. Do not infer that polished visual design guarantees an interview or a hire.

## Research and implications

Reviewed 2026-12-29:

| Source | Relevant finding | Implication here |
| --- | --- | --- |
| [GitHub Docs: Using your GitHub profile to enhance your resume](https://docs.github.com/en/account-and-profile/tutorials/using-your-github-profile-to-enhance-your-resume) | GitHub recommends a selective showcase of relevant work, concise documentation, examples/demos and tests; hiring managers have limited review time. | Keep the primary role, contact, résumé and project titles clear; present direct links, artifacts, scoped evidence and demos. Link the portfolio's own source and tests. |
| [Nielsen Norman Group: 5 Steps to Creating a UX-Design Portfolio](https://www.nngroup.com/articles/ux-design-portfolios/) | In research involving 204 UX professionals responsible for hiring, portfolios need evidence of the process, role, constraints, decisions and outcomes alongside visual artifacts. This concerns UX hiring, not all engineering roles. | Pair screens with accessible problem/decision/evidence; never replace technical case studies with decorative images. |
| [Software engineering hiring manager: Portfolios & GitHubs](https://hackernoon.com/faqs-for-a-software-engineering-hiring-manager-part-3-of-5-portfolios-and-githubs) | One experienced hiring manager favors quick visual and interactive demonstrations that do not introduce friction. This is a practitioner perspective, not population-level evidence. | Make demonstrations real, immediately usable, clearly scoped, and optional. No extra click merely to read a project summary. |
| [Apple Human Interface Guidelines: Motion](https://developer.apple.com/design/human-interface-guidelines/motion) | Purposeful motion can clarify the relationship between elements and provide feedback; accessibility alternatives matter. | Keep shared-element transitions short, focus stable and Reduce Motion respected. |
| [W3C: Understanding Animation from Interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions) | Nonessential motion triggered by interaction should be disableable under the AAA success criterion. | Preserve fully visible content, standard links and functional states with motion disabled. |

Internal design motion reference, dated 2026-12-29 (private workflow guide, not included). The source-derived before/after, image accordion, shared-element, stagger and parallax recommendations are patterns, not a demand to use them all. Use appropriate native mechanisms rather than adding an animation framework.

## Design decisions

### Visual direction — Signal & Proof, editorial exhibits

- Preserve the calm graphite/white-violet brand and strong typography. Add distinct, carefully bounded stage colors: Ledger teal, Job Tracker indigo, Audio Underlay cool blue/violet, technical infrastructure slate/teal and scoped evidence tones. Keep the same surrounding page surfaces and spacing.
- Replace homogeneous text cards with an editorial composition. Shipped products have differentiated screenshot compositions, split rows for audio and infrastructure, and smaller engineering exhibits for related work. Case studies use actual historical evidence values as display typography with custom abstract symbols.
- Real published product screenshots are existing authorized portfolio assets. Keep intrinsic aspect ratios, distinguish fictional web app data and public App Store version 1.1; never imply that a screenshot is an interactive real customer app. Architecture illustrations are explicitly conceptual, not production topology, current telemetry or additional evidence.
- Retain complete titles, descriptions, original status and stack labels; all project links remain ordinary navigation. A generous card hit area is implemented using the semantic title link, not a second focus target or JS router. The project page explains this website as a project and links to its public source and tests.
- Keep the homepage product gallery/QA comparator and the interactive Lab functional. Use restrained depth on data cards; demonstrate real product behavior in labeled, fictional browser-only demos without real data or external submission.

### Motion and responsiveness

- Retain native cross-document text replacement, tab motion and shared project-card transitions. Entering visible cards may reveal the art by a small translation; the title, status, summaries and all links are present in static HTML and never hidden while waiting for animation.
- Pointer lighting and art movement are decorative, limited to fine mouse pointer and normal-motion preferences, and use a bounded requestAnimationFrame update instead of a continuous animation. Touch, keyboard, no JS and reduced motion retain the same access and reading order.
- Support ordinary portrait phone proportions and medium-width layouts, not an assumed iPhone Duo folded viewport. Desktop and mobile browser layout are not physical-device certification.

## Acceptance criteria

1. All six project cards and seven case-study cards show the correct title, purpose, status and destination; no fabricated numbers, labels or live customer data.
2. Light/dark layouts work at 320, 390, 768 and 1440 CSS px; cards never clip essential text, overlap controls, or create horizontal page scrolling. Visual frames contain true screenshot proportions; intentional edge cropping is a preview, not a stretched image.
3. Keyboard, ordinary title links and the complete card target lead to the correct detail pages. Preserve no-JavaScript, pointer/touch and reduced-motion behavior, native transition completion and cleanup, browser history, and existing Lab/QA functions.
4. Keep the static site and existing dependency lockfile. Verify 20 routes, internal anchors, allowed external links, real browser regressions, automated accessibility scans and relevant performance evidence. No new paid services.
5. Preview and review on the draft branch; a local build, clean automated scan, or draft pull request is not a production deployment.

## Verification and handoff

During visual review, moving editorial styles to route-level imports changed stylesheet loading order and flattened the intended desktop grid despite passing overflow checks. Explicit component selector specificity corrected the layout; the focused browser verifier now checks horizontal pairing above the mobile breakpoint, vertical stacking below it, wide-card art placement and title sizing. Use actual route geometry and real captures in addition to static/overflow checks.

The exact tested commit, tree, browser runs and limitations are recorded in the review pull request. Preserve the existing main branch and verified release until the owner explicitly approves publication. Retain the review screenshots/recording and source history; remove disposable test output after the final check.
