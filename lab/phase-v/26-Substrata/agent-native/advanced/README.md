# ANI-02–08 — Resonance Chamber experimental pipeline

Additive capability, no changes to canonical world/masters/runtime, no stable promotion. Use Node 22+ and explicit tool paths. See RESEARCH.md and RESULTS.md. This demonstrates tool cooperation on existing SUBSTRATA assets rather than replacing the flagship.

## Test plan (pre-execution)
1. Run node --test advanced.test.mjs: simulation size, finite state, deterministic cache and sound, dissipative collision, texture signatures.
2. Pin dependencies with package-lock, npm ci --ignore-scripts --no-audit --no-fund in isolated directory; inspect lock and official provenance before execution.
3. Run full recipe on canonical assets: actual SDK lookdev & simplification, official glTF validator (zero errors; warnings retained), check source geometry, reduction and bounds; actual native Chromium 36 distinct 960x540 frames and exact frame-0 repeat; compare original material and full geometry; actual FFmpeg encoding and FFprobe stream checks, measure loudness.
4. Verify manifest, existing world-evidence independently. Publish representative screenshots, derived assets, cache/audio/video and logs. Preserve failed runs. Intermediates can be regenerated. No timing or token claims without measurements.
5. Run pinned CLI-Anything source generator comparison in Python, inspect AST. Real Blender master inspection/export needs explicit Blender; no pass if absent. A native Blender and CLI-Anything render of an equivalent fixture is an independent outstanding test.

## Commands
From this directory:
- node pipeline.mjs list
- node pipeline.mjs describe ANI-05
- node --test advanced.test.mjs
- node pipeline.mjs run --out NEW_ABSOLUTE_DIR --deps DEPS_DIR --lib PORTABLE_LIB --browser ABSOLUTE_EXE --ffmpeg ABSOLUTE_EXE --ffprobe ABSOLUTE_EXE
- node pipeline.mjs verify RUN_DIR
- node dcc.mjs compare-generator --python ABSOLUTE_EXE --upstream PINNED_CLI_ANYTHING_CHECKOUT --out NEW_DIR
- node dcc.mjs native --asset turbine --blender ABSOLUTE_EXE --out NEW_DIR

No automatic download or installation in recipe. The dependencies directory contains the supplied lockfile. Use temporary toolchain paths; don't put binaries into Git. Require a fresh output directory per run. Failed stage is recorded with nonzero exit; repeat in a fresh directory. Browser is not an OS-level sandbox and uses software WebGL. Simulation is a fixed-step analytic collision field, not CFD, FEM, mesh collision, or a Blender physics bake. The glTF maps are deliberate planar lookdev, not photoreal scanned textures; bounds comparison is local, not Hausdorff distance. Renderer comparisons test pixels/triangles, not artistic approval. Video is exactly sampled, not real-time FPS. Audio is synthesized from contact times; no claim of physical sound simulation.