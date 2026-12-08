# Creative quality gates — Pan Trillizos
Date: 2026-12-08. Applies to subsequent creative prototypes. Not an official brand guideline.
## User review and decisions
- Atlas III is accepted as a historical milestone, not as a final production design. Keep its scroll-guided spatial route, visible next destination and optional free exploration. Do not overwrite the snapshot.
- Materia III: navigation and spatial technique are worth preserving; reject brown porous organic tunnel, repetitive tubular walls, intestinal/cave associations. Replace scene art direction, not just palette. Preserve earlier versions.
- No new experimental technique unless it has a brand or user-experience purpose.
## Living reference library
- Lusion v3: https://lusion.co/ ; https://www.commarts.com/project/36283/lusion — narrative pacing, camera choreography, interaction and editorial restraint.
- Igloo Inc / abeto: https://igloo.inc/ ; https://frontenddesignbasics.vercel.app/docs/cases/igloo-inc — coherent procedural world, materials, lighting. Do not imitate ice or its brand.
- Rain Forest Food / Immersive Garden: https://immersive-g.com/projects/rain-forest-food/ — food photography and immersive camera, parallax and storytelling.
- Tabasco / Hilo Studio: https://hilostudiolab.com/en/projects/tabasco — scroll-driven product narrative.
- Kinza / Rasas: https://rasas.co/resources/kinza-build/ — packaged product model fidelity, motion and alternative accessible path.
These sources were consulted for written case studies, not a full instrumented visual audit. Before every major iteration, visit the live examples where available and capture start, midpoint, content, transition, ending, desktop and mobile; record what is observed versus inferred. Do not copy artwork, brand assets or source code.
## Evaluation rubric / 100
Brand fit and semantic associations 25; art direction and composition 20; narrative and content usefulness 20; interaction and wayfinding 15; motion and technical craft 10; accessibility and performance 10. Reject if unintended unpleasant association, dead end, broken motion fallback, misleading product identity or unreadable text regardless of score. User approval distinct from automated tests.
## Technology backlog and hypotheses
- Three.js + Blender authored geometry, PBR and image-based lighting for architectural scenes and real products. GLTFLoader KTX2 and Meshopt: https://threejs.org/docs/pages/GLTFLoader.html
- GPU instancing for grains or decorative particles: https://threejs.org/docs/pages/InstancedMesh.html
- GLSL domain warping, light ribbons and negative-space portals: use stylized open geometry rather than noisy organic walls; compare signed-distance shader against mesh approach.
- Scroll camera spline with explicit navigation, responsive layouts and motion-reduced static alternative; evaluate GSAP/ScrollTrigger or Lenis only if they solve measured issues; avoid stacking competing scroll engines.
- Progressive asset streaming, adaptive pixel ratio, pause offscreen, budget for low-end iGPU; measure frame timing on both devices, not only headless.
- Selective postprocessing bloom, tone mapping, depth-of-field only when legibility and FPS allow. WebGPU as separate feature-detected experiment, not a production requirement.
- Actual product models and photos require documented permission and source provenance. No unverified SKU, process, certification or internal assets in public builds.
## Review gate
1. Choose reference and narrative; sketch full sequence and reject unwanted semantic associations.
2. Prototype distinct visual mechanism; preserve accepted snapshots.
3. Compare screenshots from every chapter with benchmarks, including transitions and reverse travel.
4. Verify full traversal, keyboard, touch, reduced motion, navigation labels, links, JS/asset failures and actual device frame timing.
5. Document limitations and user feedback; preserve versioned milestone paths. Public archive must exclude private media and be clearly marked as experimental.

## Browser evidence, 2026-12-08
Workstation Chrome headless, 1440x900. Tabasco and Kinza case study screenshots were inspected: the depicted designs place identifiable pepper/can products against controlled, uncluttered color fields with explicit narrative and product hierarchy. Tabasco describes pepper, barrel and bottle as three different storytelling beats. Kinza demonstrates reversible product handoff and separate liquid/ice/garnish. These are case-study observations, not full live interaction validation.
Live Lusion, Igloo and Tabasco reached preloaders only within the bounded capture window; Rainforest direct site failed certificate verification. Do not bypass TLS or infer a full visual review. Reference captures remain local at Pan-Trillizos-Materia-Atlas-R3/reference-evidence. Retry on real browser with assets fully loaded, then audit mobile, transitions, reverse and final screens. Avoid making long blocking preloaders a design target.

## Private preview policy — user clarification, 2026-12-08
Private authenticated development previews are for internal visual review, not the official website. Include provisional graphic assets so the hosted experience matches the approved local prototype; do not block experimentation on final brand asset approval. Preserve provenance and provisional labeling. Keep these files out of public Git repositories unless authorized for public distribution; use an authenticated static deployment or a private asset/repository workflow. Replace or clear provisional assets and obtain appropriate company approval before any actual public launch. Validate hosted-vs-local visual parity, resource requests and access restrictions; noindex alone is not access control.

## 3D production gate — Active Theory transfer
Before starting any new 3D candidate, read 3D-PRODUCTION-PIPELINE.md. Freeze Atlas IV as accepted advanced milestone. Require a rendered and browser-validated hero asset/scene before scaling the journey. No claim of artistic approval based on QA alone.
