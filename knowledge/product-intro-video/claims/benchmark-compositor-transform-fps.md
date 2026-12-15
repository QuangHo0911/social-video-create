---
id: "benchmark-compositor-transform-fps"
title: "Animating compositor-only transform properties avoids layout/paint rendering bottlenecks a"
object_type: "claim"
status: "active"
statement: "Animating compositor-only transform properties avoids layout/paint rendering bottlenecks and keeps dropped frames to around 1% during motion capture."
claim_type: "BENCHMARK"
confidence: "HIGH"
atom_ids: ["a36"]
evidence:
  - atom: "a36"
    run: "product-intro-video-261213"
    source: "web-dev-articles-animations-guide"
    evidence_uri: "_evidence/product-intro-video-261213/sources/webdev-animations-guide.txt"
    quote: "The animation-with-transform example causes only 1% of frames to be dropped."
link_types:
  - link_type: "supported-by"
    target_id: "web-dev-articles-animations-guide"
  - link_type: "about"
    target_id: "motion-choreography"
---

## Statement

Animating compositor-only transform properties avoids layout/paint rendering bottlenecks and keeps dropped frames to around 1% during motion capture.

## Evidence

Quotes and captures are recorded in the evidence list of the frontmatter, one entry per ledger atom.
