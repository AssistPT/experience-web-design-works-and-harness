# World Composer — Thresholds

Experimental extension of SUBSTRATA Studio at 3efe73a. Does not replace the flagship or ANI-09–16. The editor and standalone player share a strict JSON project contract and rendering runtime. Validated on DEV-EQUIP-MAIN.

## Run

From this directory (existing Studio dependencies installed):
- node --test worlds.test.mjs
- node server.mjs 8770 ABSOLUTE_WORKSPACE
- Open http://127.0.0.1:8770/ locally; Ctrl+C stops the server.
- node browser-test.mjs CREATIVE_PRODUCTION_ROOT NEW_EVIDENCE_DIR [EDGE_EXE]
- node export.mjs export PROJECT_JSON NEW_OUTPUT_DIR
- node export.mjs verify OUTPUT_DIR

The server saves {rev,project} in workspace/project.json. The editor Export JSON button writes the raw project object accepted by the export CLI. Do not pass the revision envelope. The server binds loopback, validates Origin and optimistic revisions. It is an experimental local authoring server, not a public service. Use the separate static package for distribution. The standalone ZIP contains a manifest, exact local runtime dependencies and assets, including the Three.js license and Poly Haven attribution. Extract and run node serve.mjs 8780, open http://127.0.0.1:8780/. No npm install or network access is required for the exported player.

## Capability and boundaries

1–5 worlds, 1–16 independent objects per world, four allowlisted model IDs. Object transforms/materials/spin, world colors/exposure/duration, ordered camera tracks, world reordering, timeline playback, navigation and fade-to-black transitions. Immutable asset source; cloned instance materials; no arbitrary code execution or remote asset URLs. Existing procedural stage/lighting template is shared across worlds. This is not an arbitrary graph editor, general model importer, live physics editor or shader graph. Uses WebGL2, software rendering tested; no native WebGPU, audio, mobile validation, advanced simulation or performance acceptance in this iteration. Geometry budget warnings are not a frame-rate benchmark.

## Evidence

evidence/report.json: 20/20 browser assertions and four unit tests. Actual independent export test stopped the authoring server before playback; zero external requests and no page exceptions. The standalone manifest verifies 22 files (5,131,045 bytes excluding manifest). Two worlds, 14 objects. First scene 53,548 reported triangles / 13 draw calls; second 121,304 / 19. Internal viewport 960x540. Browser test 36.05s, not real-time FPS. Visual inspection found an occluding pillar in the first pass; rearranged pillars behind the core and reran tests. Final screenshot demonstrates improved composition, not artistic approval. The test export includes one intentional camera-key edit. No merge or production authorization.
