# Medium-first calibration — experimental adjunct to v1.6

Status: research only. Does not replace aesthetic-gate, delivery-gate, explicit user approval, DCC evidence for 3D candidates, or production authorization. No new stable harness version. A full *research demonstration* can test a medium across the whole journey; it is not a production candidate or a waiver for a brand application.

## Decision sequence
1. Define story, user purpose, art grammar and constraints before selecting a renderer. Freeze the brief and predeclare measures: craft at opening/middle/closing, meaningful user consequence, deterministic reverse, keyboard and no-script fallback, resource budget, p95 frame interval while active. Reject any medium that cannot represent the intended story without compromising craft.
2. Compare two implementations of the **same** art/content and input sequence, not two different products. Preserve the baseline commit and capture exact same viewport, scroll path, device, settings and sample positions. Three cold contexts minimum. Record resource decoded bytes separately from transfer bytes; frame callback intervals are not GPU or display FPS.
3. For a 2D medium: author layers as separate resources in common coordinates before animation, retain editable sources, record rights and compare at equivalent start/mid/end. Static fallback must remain readable if script is unavailable. For a video/hybrid medium: independently authored plates, focal/pose/color consistency, alpha/depth where appropriate, frame seek and reverse tests, non-video access. For 3D: retain the DCC-FIRST and v1.6 constraints. Medium choice is not an excuse to bypass quality.
4. Bind motion to meaning. Each chapter has a purpose, physical/graphic state and a fallback; no animation quotas. Verify user-controlled consequences visually and semantically, not just event listeners. Use native scrolling and events when sufficient; add libraries only for a measured or demonstrated need.
5. Apply progressive enhancement and rights boundaries. Keep original user and third-party reference captures private. No fake awards, human scores, production claims or unverified identity. Do not hide regressions by averaging.
6. Review actual stills and motion, compare with professional work. Record scope: same-author critique, no independent acceptance. Require named human approval of candidate + revision before applying any alternative production route; the existing gates remain authoritative.

## Executable adjunct
Run `node harness/experimental/medium-review.mjs <experiment>/medium-receipt.json --self-test`. It verifies contained paths, bytes, hashes, provenance, distinct chapter start/intermediate frames, comparison and QA records, interaction and no-release status. The self-test rejects tampering, duplicated frames, missing evidence, traversal and invented approval. It cannot judge beauty, prove screenshots were honestly produced, establish causality or certify WCAG.

## First calibration
Entre Horas, lab/phase-iv/25-Entre-Horas. Flat vector story versus separately authored vector layers and match-circle transitions. Original illustration intentionally non-photoreal; no brand or commercial candidate. Results can justify trying this medium again, not universal adoption. Historical source, branch and approval gates preserved.
