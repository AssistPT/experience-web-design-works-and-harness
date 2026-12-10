# v1.6.1 — Evidence on every delivery

User requirement (2026-12-10): "si necesitamos garantias, y en cada entrega porfa entegame los avances para ver como vas porfa".

## Contract
Every production milestone must deliver actual viewable evidence, not just a report: prior and current render/capture, side-by-side comparison, native-resolution output when available, editable master location/bytes/SHA256 and availability, source and provenance manifest, metrics with baseline/current/method/tolerance, known defects and an explicit status. Provide the user direct links in the response. For motion milestones provide a playable capture or explicit evidence that continuous motion was not validated. For web milestones provide a preview link and device/render quality evidence. Do not substitute generated concept art for a real DCC render.

Freeze the approved reference and camera/shot definitions before judging fidelity. If the original reference files are not accessible, disclose that and do not invent a similarity percentage or mark the shot approved. Separate aesthetic approval of concept from approval of rendered output. The exact concept may be impossible to reconstruct pixel-for-pixel; the goal is comparable or better visual quality with matching composition, assets, light, color and depth. Human inspection is required. Metrics like triangles, texture size or pixel error alone do not establish quality.

A milestone may be rejected or partial; still deliver its evidence. Compare against the immediately prior version using the same measurement method. A regression must be declared with a tradeoff or rejected; do not hide failures in averages. Do not promote a rejected candidate or publish a new production version. Keep all earlier versions intact. Do not claim binary backup when only code and hashes are committed.

Run: node harness/v1.6/scripts/delivery-gate.mjs progress <delivery.json>
For a release, the stricter release mode additionally requires the locked reference image, native 1080p current image, no declared numeric regressions, at least one measured improvement and an explicit user approval tied to the exact image hashes and revision. This is a structural guard, not a CI enforcement mechanism, authentication of approval or a guarantee of visual identity. The actual artist/user still verifies the reference, measurements, and approvals. Existing aesthetic and DCC gates still apply. For a new milestone, record a new manifest; never rewrite prior evidence.

## Current scope
Genesis II opening V4 remains work-in-progress. User has approved the visual direction, not the resulting 3D shot. No further candidate or web release is authorized by this record.
