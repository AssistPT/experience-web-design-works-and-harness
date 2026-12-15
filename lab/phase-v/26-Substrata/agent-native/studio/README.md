# SUBSTRATA Studio — Helix Observatory (ANI-09–16)

Experimental extension of ANI-01–08; does not replace the flagship, runtime, original assets or stable harness. Active Theory is a direction, not an artistic equivalence claim.

## Run
Requirements: Windows development workstation, Node 22+, pinned dependency lock, Blender 5.3.0, FFmpeg/FFprobe 9.0.2, Python 3.13, and Playwright 1.66 in Toolchain/AgentCLI (existing CreativeProduction workstation structure). Use native paths; no global installs.
From this directory:
- npm ci --prefix deps --ignore-scripts --no-audit --no-fund
- node control.mjs list
- node control.mjs doctor CREATIVE_PRODUCTION_ROOT
- node --test studio.test.mjs
- node control.mjs validate-glb generated/observatory.glb
- node control.mjs verify evidence/manifest.json
- node server.mjs 8765 ABSOLUTE_NEW_WORKSPACE
Open http://127.0.0.1:8765/ on the workstation. Close with Ctrl+C. The server binds loopback only and rejects cross-origin state changes. State is saved as scene.json in the supplied workspace, never inside generated master assets. For a separate workspace choose another directory. Do not expose this experimental server to the LAN or internet.
Browser and agent share the scene-contract.mjs schema: use GET /api/scene; POST /api/scene with {rev,scene}, JSON and exact loopback origin; stale revisions return 409. The CLI can create default scenes and apply validated patches to new files (node control.mjs scene-default OUT; node control.mjs scene-patch INPUT PATCH OUT). A patch is not automatically saved by the server; submit validated state via the API. Scene currently selects one authored model, not arbitrary assets or scripts. Camera editor supports key insertion and orbit, lens parameters, materials, lighting, shader strength, timeline, physics and quality. No arbitrary code or shell execution through HTTP.
- node queue.mjs plan CREATIVE_PRODUCTION_ROOT
- node queue.mjs run CREATIVE_PRODUCTION_ROOT NEW_OUT contracts glb browser capture cinematic
Registered local serial jobs with minimum disk/RAM guards. Browser uses explicit Edge executable; can invoke browser-test.mjs, capture-test.mjs or render-movie.mjs directly with ROOT NEW_OUT [BROWSER_EXE]. Software rendering tested. The movie is 6fps sampled preview, silent; not real-time or final cinematics. Runtime GPU query (?gpu=1) reports actual backend; adapter absence does not count as WebGPU success.
Blender master: generated/observatory.blend includes an editable 18-rib Geometry Nodes lattice and two-bone weighted rig. generate.py uses Blender in headless mode with --disable-autoexec and --python-exit-code 31; pass a fresh output directory after --. It explicitly bakes evaluated geometry for export only (native master remains editable). hdr-proxy.py takes source EXR and fresh HDR output. Source file provenance in ASSETS.md. Rapier physics cache: node physics.mjs NEW_JSON. The generated catalog records actual bytes and hashes; node control.mjs catalog NEW_JSON. Asset acquisition: acquire.py uses bounded ambientCG metadata/download with explicit ids and allowed maps; HTTP 403 was returned by the provider, no bypass attempted.
 
## Scope
A vertical experimental slice of all eight initiatives: tool diagnostics, asset index, procedural modeling/rig, TSL shader, camera timeline, WebGL capture and UI regression, resource-aware local job queue, browser editor. Not a full creative platform, generic graph editor, WebGPU qualification, distributed compute, arbitrary DCC/rigging, KTX2 integration, MaterialX/USD or professional artistic approval. Existing assets and stable runtime untouched. See RESULTS.md and ASSETS.md.
