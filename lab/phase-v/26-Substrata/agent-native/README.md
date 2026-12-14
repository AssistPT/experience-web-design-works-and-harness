# Agent-native / experimental, ANI-01

Base: da5542f. No modification to the flagship, existing manifests or portable ZIP. This directory is a reversible, narrowly scoped capability: discover, inspect, derive a material variant of an original GLB, and optionally render a comparative review using the existing Three.js library and native Chromium. It is not a generic glTF editor or a replacement for Blender. Only self-contained, untextured canonical assets are accepted. All outputs go to a new directory. No global installation or network required for the recipe.

## Commands
From this directory with Node 22+:
- node creative.mjs list
- node creative.mjs describe lookdev.review
- node creative.mjs inspect turbine
- node creative.mjs review --asset turbine --out NEW_DIRECTORY
- Extract the existing SUBSTRATA-portable.zip into a temporary folder; locate its lib folder. Then node creative.mjs review --asset turbine --out NEW_DIRECTORY --lib ABSOLUTE_LIB_DIR --browser ABSOLUTE_CHROME_EXE
- node --test creative.test.mjs

The JSON manifest records input hash, preserved BIN hash, output hashes, elapsed wall time, render proof and approval flags. A failed capture returns nonzero and leaves its evidence; retry in a different directory. Use the PNG for human review, not automatic artistic approval. The browser runs in a temporary profile with loopback-only server and fixed arguments; this is not an OS sandbox. Browser software rendering is deliberately requested for portability; hardware parity is not implied.

## Test plan
Discovery/schema; read five canonical GLBs; deterministic variant across two runs; unchanged geometry BIN and non-material JSON; no overwrite; rejection of path traversal/invalid flags/missing option; actual native browser proof with nonzero draws/triangles and valid PNG; rerun existing world-evidence gate. Compare native raw browser/manual assembly against this recipe only after defining equivalent tasks and recording repeated measurements. No token estimates.

## Research decision
CLI-Anything snapshot 34f519533bc175d2fe287ab8316b0dd99bb9cc43. Reviewed canonical HARNESS, Codex skill, Blender setup, backend, scene JSON, bpy generator, session, preview and test documentation. Real backend and progressive discovery, structured results, preview bundles and artifact verification are worth transferring. Blender wrapper builds JSON projects and translates them into bpy; it is not demonstrated to preserve arbitrary .blend Geometry Nodes, custom rigs, compositing or simulations. Backend locates blender on PATH; its invocation lacks --python-exit-code; session locking uses fcntl and falls through on Windows. No full upstream dependency audit or execution; do not install yet. Its preview protocol is inspiration, not compatibility claim.
- https://github.com/HKUDS/CLI-Anything/tree/34f519533bc175d2fe287ab8316b0dd99bb9cc43
- https://docs.blender.org/manual/en/latest/advanced/command_line/render.html
- https://learn.chatgpt.com/docs/build-skills
- https://gltf-transform.dev/cli
- https://ffmpeg.org/ffprobe.html
- https://threejs.org/docs/
- https://modelcontextprotocol.io/

Use native bpy/headless for master DCC, procedural geometry, shader nodes, rigging and simulation; native FFmpeg/ffprobe for audiovisual processing; glTF Transform and Khronos Validator for general asset optimization/validation; Three.js and browser automation for actual web rendering and accessibility. MCP for interactive remote/stateful services or shared tool access, not a mandatory bridge around local native CLIs. Investigate OpenColorIO for color, MaterialX/USD for interchange (lossy glTF mappings must be checked), Houdini/SideFX and Unreal only with license/hardware gates; no adoption approved. GUI automation last resort for operations without APIs. Prefer immutable run directories to shared mutable REPL state. Add tools only after real backend tests, dependency review, and artifact contracts. No new stable harness promotion, no artistic approval, no production authorization.

## Continuity
This is an additive experiment on a dedicated branch. Existing historical evidence is untouched; use the existing world-evidence gate separately. Next gate: real Blender side-by-side native vs CLI-Anything with same source, rig/material fidelity, full preview and repeated timings, then independent artistic review. Do not label this material study an immersive experience.
